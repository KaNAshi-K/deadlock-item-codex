"""Build a local-only, allowlisted and verifiable static platform preview."""
SOURCES = ['analytics-preview/analytics.css',
 'analytics-preview/analytics.js',
 'analytics-preview/demo.json',
 'analytics-preview/index.html',
 'build-lab/advanced-ui.js',
 'build-lab/advanced.js',
 'build-lab/app.js',
 'build-lab/engine.js',
 'build-lab/index.html',
 'build-lab/lab.css',
 'build-lab/portable-ui.js',
 'build-lab/portable.js',
 'build-lab/state.js',
 'build-lab/store.js',
 'combat-preview/app.js',
 'combat-preview/combat.css',
 'combat-preview/engine.js',
 'combat-preview/index.html',
 'counter-advisor/advisor.css',
 'counter-advisor/app.js',
 'counter-advisor/engine.js',
 'counter-advisor/guides.json',
 'counter-advisor/index.html',
 'docs/app.js',
 'docs/index.html',
 'docs/items.json',
 'docs/style.css',
 'hero-preview/hero.css',
 'hero-preview/hero.js',
 'hero-preview/heroes.json',
 'hero-preview/index.html',
 'integrated-preview/index.html',
 'integrated-preview/shell.css',
 'integrated-preview/shell.js',
 'learning-preview/app.js',
 'learning-preview/content.js',
 'learning-preview/index.html',
 'learning-preview/learning.css',
 'map-preview/app.js',
 'map-preview/index.html',
 'map-preview/map.css',
 'map-preview/model.js',
 'meta-preview/app.js',
 'meta-preview/demo.json',
 'meta-preview/index.html',
 'meta-preview/meta.css']

import argparse
import hashlib
import json
from pathlib import Path,PurePosixPath
import subprocess
from .check_private_data import check

ROOT=Path(__file__).resolve().parents[1]
MANIFEST='manifest.json'
MAX_FILE=720*1024
MAX_TOTAL=2*1024*1024
PLACEHOLDER=b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="4" y="4" width="56" height="56" rx="8" fill="#253b35" stroke="#caddb4"/><path d="M16 32h32M32 16v32" stroke="#caddb4" stroke-width="4"/></svg>\n'
ENTRY=b'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Local Codex preview</title><p>Local review only. Existing item data remains under rights review; hero and analytics data are synthetic.</p><a href="integrated-preview/">Open integrated preview</a></html>\n'
GENERATED={'index.html':ENTRY,'.nojekyll':b'','assets/item-placeholder.svg':PLACEHOLDER}


def _hash(data): return hashlib.sha256(data).hexdigest()


def _outside(path):
    path=Path(path)
    if path.is_symlink(): raise ValueError('Symlink output forbidden')
    path=path.resolve()
    if path==ROOT or ROOT in path.parents or path in ROOT.parents: raise ValueError('Output must be outside the repository')
    return path


def _source(path):
    p=ROOT/path
    if p.is_symlink() or not p.is_file() or ROOT not in p.resolve().parents: raise ValueError('Missing or unsafe source: '+path)
    raw=p.read_bytes()
    return raw.replace(b'\r\n',b'\n')


def _reviewed_source(path):
    data=_source(path)
    try: staged=subprocess.check_output(['git','show',':'+path],cwd=ROOT,stderr=subprocess.DEVNULL).replace(b'\r\n',b'\n')
    except subprocess.CalledProcessError: raise ValueError('Runtime source is not staged: '+path) from None
    if data!=staged: raise ValueError('Runtime source differs from staged version: '+path)
    return data


def _transform(path,data):
    if path=='docs/style.css':
        first,sep,rest=data.partition(b'\n')
        if not sep or not first.startswith(b'@import url(\'https://fonts.googleapis.com/'): raise ValueError('Unexpected font import')
        return rest
    if path=='docs/index.html':
        old=b'cross-checked against build 6913 and the current shop count';new=b'pinned to build 6913; current accuracy is unverified'
        if old not in data: raise ValueError('Unexpected item provenance text')
        return data.replace(old,new)
    if path=='docs/items.json':
        items=json.loads(data)
        for item in items:item['image']='../assets/item-placeholder.svg'
        return (json.dumps(items,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    if path=='analytics-preview/demo.json':
        demo=json.loads(data)
        if demo.get('demo') is not True:raise ValueError('Analytics must be synthetic')
        fields=('build_id','wins','losses','matches','observed_win_rate','adjusted_score')
        for hero in demo['heroes']:
            for cohort in hero['cohorts'].values():
                for key in ('popularity','observed_win_rate','adjusted'):
                    cohort[key]=[{k:row[k] for k in fields} for row in cohort[key]]
        return (json.dumps(demo,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    return data


def build(output):
    dest=_outside(output)
    if dest.exists() or dest.is_symlink(): raise ValueError('Output must not already exist')
    if not dest.parent.is_dir():raise ValueError('Output parent must exist')
    if check(ROOT):raise ValueError('Repository provenance checks failed')
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0'))
    if not set(SOURCES)<=tracked:raise ValueError('Allowlisted source is not tracked')
    files={path:_transform(path,_reviewed_source(path)) for path in SOURCES};files.update(GENERATED)
    if any(len(x)>MAX_FILE for x in files.values()) or sum(map(len,files.values()))>MAX_TOTAL:raise ValueError('Preview performance budget exceeded')
    for key in ('hero-preview/heroes.json','analytics-preview/demo.json','meta-preview/demo.json'):
        if json.loads(files[key]).get('demo') is not True:raise ValueError('Synthetic marker missing: '+key)
    manifest={'format':'deadlock-local-preview-v1','publication':'not-authorized','item_catalog':'existing-unqualified-build-6913','max_file_bytes':MAX_FILE,'max_total_bytes':MAX_TOTAL,'files':{path:{'bytes':len(data),'sha256':_hash(data)} for path,data in sorted(files.items())}}
    dest.mkdir()
    for name,data in files.items():
        target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    (dest/MANIFEST).write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
    return manifest


def verify_sealed(output,seal):
    root=_outside(output)
    if not root.is_dir() or not isinstance(seal,str) or len(seal)!=64 or any(c not in '0123456789abcdef' for c in seal):raise ValueError('Invalid preview directory or seal')
    mp=root/MANIFEST
    if mp.is_symlink() or not mp.is_file() or mp.stat().st_size>1024*1024:raise ValueError('Invalid preview manifest')
    manifest_bytes=mp.read_bytes()
    if _hash(manifest_bytes)!=seal:raise ValueError('Manifest seal mismatch')
    manifest=json.loads(manifest_bytes)
    if set(manifest)!={'format','publication','item_catalog','max_file_bytes','max_total_bytes','files'} or manifest.get('format')!='deadlock-local-preview-v1' or manifest.get('publication')!='not-authorized' or manifest.get('item_catalog')!='existing-unqualified-build-6913' or manifest.get('max_file_bytes')!=MAX_FILE or manifest.get('max_total_bytes')!=MAX_TOTAL or not isinstance(manifest.get('files'),dict):raise ValueError('Invalid preview manifest')
    allowed=set(manifest['files'])
    if not allowed or len(allowed)>1000 or MANIFEST in allowed:raise ValueError('Invalid artifact list')
    for name in allowed:
        if not isinstance(name,str) or not name or '\\' in name or ':' in name:raise ValueError('Invalid artifact path')
        part=PurePosixPath(name)
        if part.is_absolute() or str(part)!=name or any(x in ('.','..') for x in part.parts):raise ValueError('Invalid artifact path')
    actual=set()
    for path in root.rglob('*'):
        if path.is_symlink():raise ValueError('Symlink forbidden')
        if path.is_file():actual.add(path.relative_to(root).as_posix())
    if actual!=allowed|{MANIFEST}:raise ValueError('Unexpected or missing preview files')
    total=0;largest=0
    for name in sorted(allowed):
        path=root/name
        if path.stat().st_size>MAX_FILE:raise ValueError('Preview performance budget exceeded')
        data=path.read_bytes();entry=manifest['files'][name];total+=len(data);largest=max(largest,len(data))
        if entry!={'bytes':len(data),'sha256':_hash(data)}:raise ValueError('Preview integrity failure: '+name)
    if total>MAX_TOTAL:raise ValueError('Preview performance budget exceeded')
    return {'files':len(allowed),'bytes':total,'max_file_bytes':largest,'manifest_sha256':seal}


def verify(output):
    root=_outside(output);manifest_path=root/MANIFEST
    if manifest_path.is_symlink() or not manifest_path.is_file() or manifest_path.stat().st_size>1024*1024:raise ValueError('Invalid preview manifest')
    manifest_bytes=manifest_path.read_bytes();result=verify_sealed(root,_hash(manifest_bytes));manifest=json.loads(manifest_bytes)
    allowed=set(SOURCES)|set(GENERATED)
    if set(manifest['files'])!=allowed:raise ValueError('Invalid preview manifest')
    expected={name:_transform(name,_reviewed_source(name)) for name in SOURCES};expected.update(GENERATED)
    for name in sorted(allowed):
        if (root/name).read_bytes()!=expected[name]:raise ValueError('Preview differs from staged sources: '+name)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);group=p.add_mutually_exclusive_group();group.add_argument('--verify',action='store_true');group.add_argument('--verify-sealed',metavar='MANIFEST_SHA256');args=p.parse_args()
    result=verify_sealed(args.output,args.verify_sealed) if args.verify_sealed else verify(args.output) if args.verify else build(args.output)
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
