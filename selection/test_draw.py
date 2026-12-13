"""One fictional draw. All records disappear when this test exits."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    def run(*args, reject=False):
        result = subprocess.run([sys.executable, here / 'draw.py', *args],
                                cwd=root, capture_output=True, text=True)
        if result.returncode != int(reject):
            raise RuntimeError((args, result.stderr))
        return result.stdout.strip()

    header = (here / 'inventory-template.csv').read_text().strip()
    rows = ['one,a,box,open,eligible,verified,record1',
            'two,b,clip,release,eligible,verified,record2',
            'three,a,box,open,excluded,duplicate,record3']
    def write(lines):
        (root / 'inventory.csv').write_text('\n'.join([header]+lines)+'\n')

    freeze = ('freeze','inventory.csv','frame.json','--frame-id','test',
              '--cohort','primary','--scope','fictional rehearsal','--count','1')
    write(rows[:2]+[rows[-1].replace('excluded','provisional')])
    run(*freeze, reject=True)
    write(rows[:2]+[rows[-1].replace('excluded','eligible')])
    run(*freeze, reject=True)
    write(rows)
    digest = run(*freeze)
    assert digest == hashlib.sha256((root/'frame.json').read_bytes()).hexdigest()
    run(*freeze, reject=True)
    seed = 'aa'*32
    run('draw','frame.json','00'*32,seed,'bad.json',reject=True)
    draw = ('draw','frame.json',digest,seed)
    run(*draw,'first.json')
    run(*draw,'first.json',reject=True)
    run(*draw,'second.json')
    assert (root/'first.json').read_bytes()==(root/'second.json').read_bytes()
    result = json.loads((root/'first.json').read_bytes())
    assert len(result['selected']) == 1
    assert sorted(result['selected']+result['reserve_order']) == ['one','two']
    print('Fictional draw, reserve, replay and rejection checks passed.')
