"""One case at one site. Keep the allocation and the scorer in separate custody."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import secrets

ARMS = ('slime', 'manufacturer', 'independent')
FILES = (*ARMS, 'case', 'scoring', 'analysis', 'learner_view', 'side_view', 'start')
COLUMNS = ('ticket','reset','first_move','endpoint','elapsed_ms','wrong_moves',
           'assisted','reason')
CODE = re.compile('[a-z0-9][a-z0-9_-]{0,63}')
VERSION = 'first-attempt-90-v1'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2)+'\n').encode()


def save(path, data):
    with path.open('xb') as f:
        f.write(data)
    return digest(data)


def issue(source, destination, site, case, n, draw_hash):
    raw = (source/'draw.json').read_bytes()
    check(digest(raw)==draw_hash, 'Draw differs from recorded draw receipt')
    draw = json.loads(raw)
    check(CODE.fullmatch(site) and CODE.fullmatch(case) and case in draw['selected'],
          'Use a coded site and a selected case')
    check(draw['cohort'] in ('development','primary','replication'), 'Unknown cohort')
    check(n>0 and n%3==0, 'Use a positive multiple of three')
    materials = {}
    for name in FILES:
        path = source/name
        check(path.is_file() and path.stat().st_size>0, 'Missing or empty '+name)
        with path.open('rb') as f:
            h = hashlib.sha256()
            for chunk in iter(lambda: f.read(1024*1024), b''):
                h.update(chunk)
            materials[name] = h.hexdigest()
    check(materials['learner_view']!=materials['side_view'], 'Identical clips')
    arms = list(ARMS)*(n//3)
    secrets.SystemRandom().shuffle(arms)
    assignments = [{'ticket':secrets.token_hex(16),'arm':a} for a in arms]
    tickets = sorted(a['ticket'] for a in assignments)
    check(len(set(tickets))==n, 'Repeated ticket')
    key = encode(dict(nonce=secrets.token_hex(32), assignments=assignments, files=materials))
    plan = dict(version=VERSION, cohort=draw['cohort'], site=site, case=case,
                draw_sha256=draw_hash, tickets=tickets, key_sha256=digest(key))
    destination.mkdir(mode=0o700)
    for folder in ('keeper','scorer'):
        (destination/folder).mkdir(mode=0o700)
    save(destination/'keeper'/'key.json', key)
    sheet = io.StringIO(newline='')
    writer = csv.DictWriter(sheet,fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows({'ticket':t} for t in tickets)
    save(destination/'scorer'/'visits.csv',sheet.getvalue().encode())
    return save(destination/'scorer'/'plan.json',encode(plan))


def classify(r):
    end = r['endpoint']
    check(end in ('success','timeout','abandoned','stop','failed','interrupted',
                  'missing','unused'), 'Unknown endpoint')
    if end in ('unused','missing'):
        check(all(not r[k] for k in ('reset','first_move','elapsed_ms','wrong_moves','assisted')),
              'Unexpected observation for absent visit')
        check(CODE.fullmatch(r['reason']), 'Code the absence')
        return end
    check(r['reset']=='yes', 'Invalid starting state. Resolve before scoring')
    check(CODE.fullmatch(r['first_move']), 'Code the first move')
    check(r['assisted'] in ('yes','no'), 'Record assistance')
    for field in ('elapsed_ms','wrong_moves'):
        check(re.fullmatch('[0-9]+',r[field]), 'Expected nonnegative integer for '+field)
    ms = int(r['elapsed_ms'])
    check(ms<=90000 and (end!='timeout' or ms==90000), 'Invalid time for endpoint')
    check((not r['reason'] and end in ('timeout','success')) or CODE.fullmatch(r['reason']),
          'Supply a reason code')
    if end=='interrupted':
        return 'unresolved'
    return 'pass' if end=='success' and r['assisted']=='no' else 'fail'


def score(folder, plan_hash):
    raw = (folder/'plan.json').read_bytes()
    check(digest(raw)==plan_hash, 'Plan changed')
    plan = json.loads(raw)
    check(plan['version']==VERSION, 'Wrong protocol')
    sheet = (folder/'visits.csv').read_bytes()
    reader = csv.DictReader(io.StringIO(sheet.decode('utf-8-sig'),newline=''))
    check(tuple(reader.fieldnames or ())==COLUMNS, 'Changed sheet header')
    scores = {}
    for row in reader:
        check(None not in row and None not in row.values(), 'Incorrect column count')
        t = row['ticket']
        check(t not in scores, 'Repeated ticket')
        try:
            scores[t] = dict(row, result=classify(row))
        except ValueError as err:
            raise ValueError(t+' '+str(err)) from err
    check(sorted(scores)==plan['tickets'], 'Scorer roster mismatch')
    return encode(dict(plan=plan, sheet_sha256=digest(sheet), outcomes=scores))


def reveal(folder, plan_hash, score_hash, key_file, output):
    locked = (folder/'locked.json').read_bytes()
    check(digest(locked)==score_hash and locked==score(folder, plan_hash),
          'Outcomes differ from the witnessed score lock')
    record = json.loads(locked)
    raw = key_file.read_bytes()
    check(digest(raw)==record['plan']['key_sha256'], 'Key differs from commitment')
    order = json.loads(raw)['assignments']
    outcomes = record['outcomes']
    check(sorted(x['ticket'] for x in order)==sorted(outcomes), 'Key roster mismatch')
    check(all(sum(x['arm']==a for x in order)*3==len(order) for a in ARMS),
          'Unbalanced planned allocation')
    unused = False
    for x in order:
        row = outcomes[x['ticket']]
        if row['result']=='unused':
            unused = True
        else:
            check(not unused, 'Skipped allocation. Preserve records for outside review')
        row['arm'] = x['arm']
    record.update(score_sha256=score_hash, plan_sha256=plan_hash,
                  status='private descriptive rows only')
    return save(output,encode(record))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command',required=True)
    for cmd,fields in [('issue','source destination site case n draw_hash'),
                       ('lock','folder plan_hash'),
                       ('reveal','folder plan_hash score_hash key_file output')]:
        parser = sub.add_parser(cmd)
        for field in fields.split():
            parser.add_argument(field,type=int if field=='n' else Path if field in
                                ('source','destination','folder','key_file','output') else str)
    args = vars(p.parse_args())
    command = args.pop('command')
    try:
        if command=='lock':
            print(save(args['folder']/'locked.json',score(**args)))
        else:
            print((issue if command=='issue' else reveal)(**args))
    except (OSError,ValueError,TypeError,KeyError) as err:
        p.exit(1,str(err)+'\n')
