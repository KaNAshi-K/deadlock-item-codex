"""Build a local-only, deterministic functional beta with synthetic data."""
import argparse, hashlib, html, json
from pathlib import Path, PurePosixPath
from scripts.build_release_preview import _outside, _reviewed_source
from scripts.build_beta_info import FEATURES

MODULES = {'build-lab': ['build-lab/'+x for x in ('index.html','lab.css','engine.js','store.js','state.js','app.js','advanced.js','advanced-ui.js')], 'combat': ['combat-preview/'+x for x in ('index.html','combat.css','engine.js','app.js')], 'learn': ['learning-preview/'+x for x in ('index.html','learning.css','content.js','app.js')]}
BLOCKED={'items','heroes','rankings','advisor','meta','map'}

def _replace_checked(data, old, new, expected=None):
 count=data.count(old)
 if not count or (expected is not None and count!=expected):raise ValueError('Required beta transformation does not match source')
 return data.replace(old,new)

def render(enabled):
 enabled=set(enabled); unknown=enabled-set(FEATURES)-set(MODULES)-{'sharing'}
 if 'sharing' in enabled and 'build-lab' not in enabled: raise ValueError('Sharing requires Build Lab')
 if unknown: raise ValueError('Unknown or unqualified feature: '+', '.join(sorted(unknown)))
 files={}; paths={'build-lab':'build-lab/index.html','combat':'combat-preview/index.html','learn':'learning-preview/index.html'}
 for feature in sorted(enabled & set(MODULES)):
  for name in MODULES[feature]: files[name]=_reviewed_source(name)
 if enabled & {'build-lab','combat','learn'}:
  data=_reviewed_source('docs/style.css'); first,sep,rest=data.partition(b'\n')
  if not sep or not first.startswith(b"@import url('https://fonts.googleapis.com/"): raise ValueError('Unexpected CSS import')
  files['docs/style.css']=rest
 if enabled & {'build-lab','combat'}:
  for name in ('build-lab/engine.js','build-lab/store.js'): files[name]=_reviewed_source(name)
  files['build-lab/store.js']=_replace_checked(files['build-lab/store.js'],b'deadlock-codex-builds-v',b'deadlock-beta-demo-builds-v',2)
  items=[{'id':'demo_'+str(i),'name':'Demo item '+str(i),'category':c,'cost':100*i,'components':[],'upgrades':[],'sections':[],'summary':'Fictional example; not a game item.'} for i,c in enumerate(('weapon','vitality','spirit'),1)]
  files['docs/items.json']=(json.dumps(items,sort_keys=True,separators=(',',':'))+'\n').encode()
  files['hero-preview/heroes.json']=b'{"demo":true,"heroes":[]}\n'
 if 'build-lab' in enabled:
  path='build-lab/index.html';files[path]=_replace_checked(files[path],b'Prototype: item data is pinned to build 6913. Hero profiles are synthetic.',b'Demonstration only: all items and prices are fictional; no hero profiles are included.',1)
  if 'sharing' in enabled:
   for path in ('build-lab/portable.js','build-lab/portable-ui.js'): files[path]=_reviewed_source(path)
   path='build-lab/portable.js';files[path]=_replace_checked(files[path],b"'item-catalog'",b"'synthetic-beta-items'",3);files[path]=_replace_checked(files[path],b'6913',b'1',3)
  else:
   path='build-lab/index.html';data=files[path]; start=data.index(b'<section class="panel advanced"><details id="sharing">'); end=data.index(b'</details></section>',start)+len(b'</details></section>'); files[path]=data[:start]+data[end:];files[path]=files[path].replace(b'<script src="portable.js"></script>',b'').replace(b'<script src="portable-ui.js" defer></script>',b'')
 if 'learn' in enabled:
  # The existing articles reference unavailable features and unqualified data; use an original isolated subset.
  files['learning-preview/content.js']=b"(function(r){const articles=[{id:'safe',category:'Fundamentals',label:'Editorial guidance',title:'Check sources',body:'Confirm values in the current client and review the date and source of a guide.',target:'home',link:'Return to beta home'}];r.Learning={articles,search:(q,c)=>articles.filter(a=>(c==='All'||c===a.category)&&[a.title,a.body,a.category].some(x=>x.toLowerCase().includes(q.trim().toLowerCase())))};})(globalThis);\n"
  files['learning-preview/app.js']=files['learning-preview/app.js'].replace(b"'../integrated-preview/#'+x.target",b"'../index.html'").replace(b"link.onclick=e=>{if(window.parent!==window&&window.parent.location.origin===location.origin){e.preventDefault();window.parent.location.hash=x.target}};",b'')
 for feature in enabled & set(MODULES):
  path=paths[feature]; files[path]=files[path].replace(b'<main>',b'<main><p><a href="../index.html">Beta home</a></p>',1)
 nav=[]
 for key in sorted(enabled-{'sharing'}):
  if key in FEATURES: path,title,_=FEATURES[key]
  else: path=paths[key];title={'build-lab':'Build Lab','combat':'Hypothetical calculator','learn':'Learning Center'}[key]
  nav.append(f'<li><a href="{path}">{html.escape(title)}</a></li>')
  if key in FEATURES:
   _,_,body=FEATURES[key]
   if key=='attribution': body='Deadlock is a Valve game. This local preview uses fictional demonstration data and project-authored code; no third-party game assets or datasets are included.'
   files[path]=(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><main><h1>{html.escape(title)}</h1><p>{html.escape(body)}</p><a href="index.html">Beta home</a></main></html>\n').encode()
 files['index.html']=('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Local beta preview</title><main><h1>Local beta preview</h1><p>Not authorized for publication. Item data is fictional; calculations are hypothetical.</p><nav aria-label="Beta features"><ul>'+''.join(nav)+'</ul></nav></main></html>\n').encode()
 return files

def build(output,enabled):
 root=_outside(output)
 if root.exists() or not root.parent.is_dir():raise ValueError('Output must be a new directory with an existing parent')
 files=render(enabled);manifest={'format':'beta-local-v1','publication':'not-authorized','features':sorted(set(enabled)),'files':{n:hashlib.sha256(b).hexdigest() for n,b in sorted(files.items())}}
 root.mkdir()
 for name,data in files.items():
  target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 (root/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
 return manifest

def verify(output,enabled):
 root=_outside(output);expected=render(enabled);actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
 if any(p.is_symlink() for p in root.rglob('*')) or actual!=set(expected)|{'manifest.json'}:raise ValueError('Unexpected files')
 for name,data in expected.items():
  if (root/name).read_bytes()!=data:raise ValueError('Artifact differs: '+name)
 manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8')); wanted={'format':'beta-local-v1','publication':'not-authorized','features':sorted(set(enabled)),'files':{n:hashlib.sha256(b).hexdigest() for n,b in sorted(expected.items())}}
 if manifest!=wanted:raise ValueError('Manifest differs')
 return manifest

def verify_sealed(output,seal):
 root=_outside(output);m=root/'manifest.json'
 if not isinstance(seal,str) or len(seal)!=64 or any(c not in '0123456789abcdef' for c in seal):raise ValueError('Invalid seal')
 if not root.is_dir() or m.is_symlink() or not m.is_file() or m.stat().st_size>1048576:raise ValueError('Invalid manifest')
 raw=m.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=seal:raise ValueError('Seal mismatch')
 manifest=json.loads(raw); files=manifest.get('files')
 if set(manifest)!={'format','publication','features','files'} or manifest['format']!='beta-local-v1' or manifest['publication']!='not-authorized' or not isinstance(files,dict) or not files or len(files)>200:raise ValueError('Invalid manifest')
 for name in files:
  if not isinstance(name,str) or not name or ':' in name or '\\' in name or PurePosixPath(name).is_absolute() or str(PurePosixPath(name))!=name or '..' in PurePosixPath(name).parts or name=='manifest.json':raise ValueError('Unsafe path')
 paths=list(root.rglob('*'))
 if any(p.is_symlink() for p in paths) or {p.relative_to(root).as_posix() for p in paths if p.is_file()}!=set(files)|{'manifest.json'}:raise ValueError('Unexpected files')
 for name,digest in files.items():
  path=root/name
  if path.stat().st_size>2*1024*1024 or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Artifact differs: '+name)
 return manifest

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);p.add_argument('--enable',action='append',default=[]);group=p.add_mutually_exclusive_group();group.add_argument('--verify',action='store_true');group.add_argument('--verify-sealed');a=p.parse_args();result=verify_sealed(a.output,a.verify_sealed) if a.verify_sealed else (verify if a.verify else build)(a.output,a.enable);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
