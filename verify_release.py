"""Verify frozen science, reproduction and every browser case without rewriting."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
for name,digest in json.loads((ROOT/'FREEZE.json').read_text())['files'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
proof=json.loads((ROOT/'results/reproduction-proof.json').read_text());assert proof['files_equal']==33 and proof['first_fresh_byte_identical']
for name,digest in proof['files'].items():
    body=(ROOT/'results/first'/name).read_bytes();assert hashlib.sha256(body).hexdigest()==digest,name;assert body==(ROOT/'results/fresh'/name).read_bytes(),name
cache=json.loads((ROOT/'results/calibration-cache-accounting.json').read_text())['rows']
for case in json.loads((ROOT/'cohort.json').read_text())['cases']:
    expected={'input':case,'result':json.loads((ROOT/'results/first'/(case['id']+'.json')).read_text()),'cache':[r for r in cache if r['case']==case['id']]}
    assert expected==json.loads((ROOT/'website/data'/(case['id']+'.json')).read_text())
    for row in expected['cache']:
        size=row['sample_size'];contexts={(mask,state&mask) for state in case['calibration_samples'][:size] for mask in range(63)}
        assert row['distinct_conditioning_contexts']==len(contexts) and row['nominal_vector_evaluations']==size*63
for folder in ['first','fresh']:subprocess.run([sys.executable,str(ROOT/'check.py'),str(ROOT/'results'/folder)],check=True)
actual={str(p.relative_to(ROOT/'website')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'website').rglob('*') if p.is_file()}
assert actual==json.loads((ROOT/'publication-manifest.json').read_text())['files']
print('Frozen inputs,33 reproduced scientific files,32 complete browser cases and cache counts verified.')
