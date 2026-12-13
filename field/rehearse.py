"""Run a one-case practice session without enrolling anyone."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from visit import ARMS, FILES, COLUMNS

here = Path(__file__).resolve().parent
draw = here.parent/'selection'/'draw.py'
visit = here/'visit.py'


def run(*args, reject=''):
    r = subprocess.run([sys.executable,*map(str,args)],capture_output=True,text=True)
    if reject:
        assert r.returncode==1 and reject in r.stderr, r
    else:
        assert r.returncode==0, r.stderr
    return r.stdout.strip()


def practice(tmp):
    source, work, scorer = tmp/'source', tmp/'site', tmp/'blind'
    source.mkdir()
    inventory = source/'inventory.csv'
    inventory.write_text((draw.parent/'inventory-template.csv').read_text().strip()+
                         '\nc01,box,fictional box,open,eligible,practice only,practice-record\n')
    frame = source/'frame.json'
    commit = run(draw,'freeze',inventory,frame,'--frame-id','demo','--cohort','development',
                 '--scope','one fictional item','--count',1)
    receipt = source/'draw.json'
    run(draw,'draw',frame,commit,'ab'*32,receipt)
    draw_hash = hashlib.sha256(receipt.read_bytes()).hexdigest()
    for name in FILES:
        (source/name).write_text('FICTIONAL placeholder '+name)
    run(visit,'issue',source,work,'site01','c02',9,draw_hash,reject='selected case')
    run(visit,'issue',source,work,'site01','c01',9,'00'*32,reject='Draw differs')
    plan = run(visit,'issue',source,work,'site01','c01',9,draw_hash)
    key = work/'keeper'/'key.json'
    secret = key.read_bytes()
    order = json.loads(secret)['assignments']
    assert sorted(x['arm'] for x in order)==sorted(ARMS*3)
    shutil.copytree(work/'scorer',scorer)
    key.unlink()  # temporary fictional key retained in memory until lock
    assert {p.name for p in scorer.iterdir()}=={'plan.json','visits.csv'}
    roster = json.loads((scorer/'plan.json').read_text())
    assert set(roster)=={'version','cohort','site','case','draw_sha256','tickets','key_sha256'}
    assert roster['tickets']==sorted(x['ticket'] for x in order)
    sheet = scorer/'visits.csv'
    # Visit order is assigned by the keeper. No arm labels enter the scorer.
    codes = [('success',90000,'no',''), ('success',8000,'yes','help'),
             ('timeout',90000,'no',''), ('abandoned',2000,'no','quit'),
             ('interrupted',1000,'no','camera'), ('stop',2000,'no','rule'),
             ('failed',3000,'no','wrong'), ('missing','','','lost'),
             ('unused','','','closed')]
    rows = [[a['ticket'],'yes' if ms else '','turn' if ms else '',end,ms,
             0 if ms else '',helped,reason] for a,(end,ms,helped,reason) in zip(order,codes)]
    def fill(items):
        with sheet.open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(COLUMNS)
            writer.writerows(sorted(items))
    def lock(reject):
        run(visit,'lock',scorer,plan,reject=reject)
    fill(rows[:-1])
    lock('roster mismatch')
    fill(rows+[rows[0]])
    lock('Repeated ticket')
    rows[0][4] = 90001
    fill(rows)
    lock('Invalid time')
    rows[0][4] = 90000
    fill(rows)
    # A blinded scorer cannot detect a skipped assignment until the key is joined.
    skipped = tmp/'skipped'
    rows[0][0],rows[-1][0] = rows[-1][0],rows[0][0]
    fill(rows)
    shutil.copytree(scorer,skipped)
    skipped_hash = run(visit,'lock',skipped,plan)
    rows[0][0],rows[-1][0] = rows[-1][0],rows[0][0]
    fill(rows)
    locked = run(visit,'lock',scorer,plan)
    output = tmp/'results.json'
    def open_key(reject=''):
        return run(visit,'reveal',scorer,plan,locked,key,output,reject=reject)
    key.write_bytes(secret+b' ')
    open_key('Key differs')
    key.write_bytes(secret)
    run(visit,'reveal',skipped,plan,skipped_hash,key,output,reject='Skipped allocation')
    run(visit,'reveal',scorer,plan,'00'*32,key,output,reject='Outcomes differ')
    original = sheet.read_bytes()
    sheet.write_bytes(original+b'\n')
    open_key('Outcomes differ')
    sheet.write_bytes(original)
    open_key()
    result = json.loads(output.read_text())
    assert result['plan']['cohort']=='development'
    values = [result['outcomes'][a['ticket']] for a in order]
    assert [r['arm'] for r in values]==[a['arm'] for a in order]
    assert [r['result'] for r in values]==['pass','fail','fail','fail','unresolved',
                                            'fail','fail','missing','unused']
    print('Fictional c01 | 9 planned | 1 pass, 5 fail, 1 unresolved, 1 missing, 1 unused')
    print('Blind lock, arm join and rejection tests passed. No participants.')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        practice(Path(tmp))
