"""Validate immutable baseline parity, source regeneration, and GitHub Pages paths."""
from collections import Counter
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
docs = root / 'docs'
expected = {
    'index.html': 'ccfc44631eaa7b4b4a7b9e96ee2b9cc35bcc6c34508618ac39ed667de82f373a',
    'style.css': '71650eef9203bf842ae1e9a01526a18da4cfc22f04c1886b5b50c71af879c332',
    'app.js': '57cd480c6c0b14f4eae029bc2a9bce3dd88e411fd67577691dfc0b07dc22e57b',
    'items.json': '9ad46f8b4b6c3591516a5689626f8c917e9d6d9d86742fd1db7f2044f9eac898',
}
from baseline_integrity import canonical_runtime_bytes

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--published-dir', type=Path, help='Separately verify exact bytes in a downloaded published directory')
args = parser.parse_args()
for name, digest in expected.items():
    assert sha256(canonical_runtime_bytes(name, (docs/name).read_bytes())).hexdigest() == digest, name
print('PASS: Canonical LF runtime content matches the baseline hashes.')
if args.published_dir:
    for name, digest in expected.items():
        assert sha256((args.published_dir/name).read_bytes()).hexdigest() == digest, name
    print('PASS: Published runtime files match the baseline byte-for-byte.')
assert (docs/'.nojekyll').is_file()
data = json.loads((docs/'items.json').read_text(encoding='utf-8'))
byid = {i['id']:i for i in data}
assert len(data) == len(byid) == 156
assert Counter(i['category'] for i in data) == {'weapon':53,'vitality':54,'spirit':49}
assert Counter(i['active'] for i in data) == {True:44,False:112}
assert sum(len(s['stats']) for i in data for s in i['sections']) == 895
assert sum(len(i['components']) for i in data) == 63
for i in data:
    assert i['summary'] and i['image'].startswith('https://assets-bucket.deadlock-api.com/')
    assert i['cost'] == 800*2**(i['tier']-1)
    for component in i['components']:
        assert i['id'] in byid[component]['upgrades']
    for upgrade in i['upgrades']:
        assert i['id'] in byid[upgrade]['components']
print('PASS: 156 unique records, 895 stats, 63 reciprocal component edges, all summaries and icon URLs.')
# The relative URLs must work at a project path, not only at an origin root.
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    build = tmp/'build'
    for sub in ('data','scripts','docs'):
        shutil.copytree(root/sub,build/sub)
    subprocess.run([sys.executable, str(build/'scripts'/'build_data.py')],cwd=tmp,check=True)
    assert (build/'docs'/'items.json').read_bytes() == (docs/'items.json').read_bytes()
    print('PASS: Minimal snapshot regenerates identical item database from an arbitrary working directory.')
    shutil.copytree(docs,tmp/'deadlock-item-codex')
    httpd=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(tmp)))
    thread=threading.Thread(target=httpd.serve_forever,daemon=True); thread.start()
    try:
        base=f'http://127.0.0.1:{httpd.server_port}/deadlock-item-codex/'
        for name in ('','style.css','app.js','items.json'):
            with urlopen(base+name,timeout=5) as response:
                assert response.status == 200
                assert response.read() == (docs/(name or 'index.html')).read_bytes()
        print('PASS: Project-subdirectory HTTP smoke test; HTML, CSS, JavaScript and JSON all returned 200 with original bytes.')
    finally:
        httpd.shutdown(); httpd.server_close(); thread.join(2)
assert not any(p.name in {'.openai','.git','.env'} for p in root.rglob('*') if p != root/'.git' and root/'.git' not in p.parents)
assert 'href="style.css"' in (docs/'index.html').read_text(encoding='utf-8')
assert 'src="app.js"' in (docs/'index.html').read_text(encoding='utf-8')
assert "fetch('items.json')" in (docs/'app.js').read_text(encoding='utf-8')
print('PASS: Relative runtime paths; no OpenAI hosting metadata, nested git history, or .env in project files.')
print('All migration baseline checks passed.')
