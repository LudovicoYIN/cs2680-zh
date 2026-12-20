"""Check the system, notebooks and measurements in the actual reader package."""
import json
from pathlib import Path
from statistics import median
import sys
import os

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
os.chdir(root)
lab = root / 'book/studio'
sys.path.insert(0, str(lab))
sys.dont_write_bytecode = True
from mechanics import run
from mini import experiment, Router, HTTPServer, Thread

for i in range(6, 13):
    run(i)
for name in sorted(lab.glob('*.ipynb')):
    notebook = json.loads(name.read_text('utf8'))
    scope = {}
    for cell in notebook['cells']:
        if cell['cell_type'] == 'code':
            exec(compile(''.join(cell['source']), str(name), 'exec'), scope)
assert len(list(lab.glob('*.ipynb'))) == 3
for row in json.loads((lab/'gpu.json').read_text())['rows']:
    for i,k in enumerate(['split_ms','fused_ms']):
        assert len(row[k]) == 31 and median(row[k]) == row['medians'][i]
with HTTPServer(('127.0.0.1', 0), Router) as server:
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        actual = experiment(server.server_port, 2)
    finally:
        server.shutdown()
        thread.join()
for data in [actual, json.loads((lab/'mini-run.json').read_text())]:
    for k in ['full', 'cached']:
        mode = data[k]
        assert [c['state'] for c in mode['cases']] == ['pass', 'pass', 'budget', 'failed']
        assert [c['passed'] for c in mode['cases']] == [5,5,5,2]
        assert mode['normal_success'] == 1 and mode['success'] == 0.5
        assert mode['calls'] == len(mode['raw_ms']) == 15*(mode['tasks']//4)
        assert mode['p50_ms'] == mode['raw_ms'][(mode['calls']-1)//2]
    assert data['batch'][0] == [['A','B']]*2 + [['B','C']]*2 + [['B']]
    assert [item[1] for item in data['draft']] == [3,3,3,1,0]
print('PASS integrated system, 3 notebooks, 7 mechanics labs, GPU data')
