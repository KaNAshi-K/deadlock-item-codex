"""Fail closed for unregistered or changed staged data artifacts and provenance."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

# Direct script and module invocations must resolve the same registry.
try:
    from .artifact_registry import ARTIFACTS
except ImportError:
    from artifact_registry import ARTIFACTS

ROOT=Path(__file__).resolve().parents[1]
DATA_SUFFIXES={'.json','.jsonl','.ndjson','.csv','.tsv','.txt','.xml','.yaml','.yml','.png','.jpg','.jpeg','.webp','.gif','.svg','.pdf','.parquet','.db','.sqlite','.sqlite3','.zip','.gz','.tar','.7z','.pkl','.pickle','.npy','.npz','.bin'}
TEXT_SUFFIXES={'.json','.jsonl','.ndjson','.csv','.tsv','.txt','.xml','.yaml','.yml','.svg'}
SOURCE_SUFFIXES={'.py','.md','.js','.cjs','.css','.html'}
SOURCE_NAMES={'.gitignore','.nojekyll'}
KINDS={'synthetic','project-editorial','project-configuration','existing-unqualified'}
# Separate baseline pins: changing an artifact or its declared provenance requires review.
APPROVED_PINS={'.github/workflows/hero-preview-linux.yml': ('421e6f04850615879bcf60e782b66eb35733bd3bf7d68dd34614d2bb30873c9d',
                                              'project-configuration',
                                              'reviewed workflow configuration'),
 'analytics-preview/demo.json': ('0a47211bf069291125f08982a9c4f1d85aa0f0235eea7170ebeb3da88d1ce004',
                                 'synthetic',
                                 'scripts/generate_analytics_demo.py'),
 'counter-advisor/guides.json': ('a8cab5cc44347f7869fc3b72776afb89c4dfe11f3ec51f5beba40c3b4270a411',
                                 'existing-unqualified',
                                 'existing repository artifact; permission is not established by this registry'),
 'data/raw.json': ('82694abe4fb881bff933a31107685e6c90af29936c46fded1726715fe5ddbde5',
                   'existing-unqualified',
                   'existing repository artifact; permission is not established by this registry'),
 'data/summaries.txt': ('04f1489acd83f1ec4ad8ff9e80b7fe828fd4e2158bd2030b3f1c211bde17e5f4',
                        'project-editorial',
                        'existing author-created summaries; rights review remains open'),
 'docs-dev/examples/synthetic-report.json': ('16b31313cfa9d3fb0c098bbc449be06a90f4b1dbade0f80732fc6d5dec3f1979',
                                             'synthetic',
                                             'project synthetic fixture; owner review required'),
 'docs-dev/examples/synthetic-report.txt': ('c4b40f79f15d1bb78cc9a70fe650eaf4352a6c1b2ca80c712063f4c94ff555d5',
                                            'synthetic',
                                            'project synthetic fixture; owner review required'),
 'docs-dev/examples/synthetic-snapshot.json': ('9b86aa0646328826eb68822287ac720bf168a601c507441d4a6d18760bab4c35',
                                               'synthetic',
                                               'synthetic snapshot with three real hero names and IDs; owner review '
                                               'required'),
 'docs-dev/qualification-evidence.json': ('060bf2aad3ae8cfa6345b1da283cbb80e8da304d7585f8c8ccf4e4c1062e1f92',
                                          'existing-unqualified',
                                          'existing repository artifact; permission is not established by this '
                                          'registry'),
 'docs-dev/screenshots/advanced-lab-desktop.png': ('41223bbd40cfc8a4f81f168e1884d6daf533a3d4db0eaca1ed97cda0fcda0189',
                                                   'existing-unqualified',
                                                   'existing repository artifact; permission is not established by '
                                                   'this registry'),
 'docs-dev/screenshots/advanced-lab-mobile.png': ('0f0a7c4c29986cf395f0069f43e0a6de3cd1d49fee4a1496c98ca673c82bc653',
                                                  'existing-unqualified',
                                                  'existing repository artifact; permission is not established by this '
                                                  'registry'),
 'docs-dev/screenshots/build-lab-desktop.png': ('0f76c5ad69c7486f708e5dd354a9ba1ea41baa05f1ce0590820fdbd8df3287ea',
                                                'existing-unqualified',
                                                'existing repository artifact; permission is not established by this '
                                                'registry'),
 'docs-dev/screenshots/build-lab-mobile.png': ('b0a74dc5c45b9d36a6313674e7bd2b31209cd090e2b7335d6bddcf64a9c8b0ec',
                                               'existing-unqualified',
                                               'existing repository artifact; permission is not established by this '
                                               'registry'),
 'docs-dev/screenshots/hero-desktop.png': ('7fb418f6c8bb015483b54c46e0dc674746a55b7d0afc11956ea280d980fe231c',
                                           'existing-unqualified',
                                           'existing repository artifact; permission is not established by this '
                                           'registry'),
 'docs-dev/screenshots/hero-mobile.png': ('bb66aee63737bae95f205338c0e9a4c6a691f39d23a5ae9c2320184b9eea93b1',
                                          'existing-unqualified',
                                          'existing repository artifact; permission is not established by this '
                                          'registry'),
 'docs-dev/screenshots/sharing-desktop.png': ('7105c886812b21d3549f303b227a3faf191b479cb01ac5e800a26b68434937c3',
                                              'existing-unqualified',
                                              'existing repository artifact; permission is not established by this '
                                              'registry'),
 'docs-dev/screenshots/sharing-mobile.png': ('f81223f50f6ec8a8fc8ccf2492dbb2ecf091a382dbfe2c4040f0b6dd6bf299a7',
                                             'existing-unqualified',
                                             'existing repository artifact; permission is not established by this '
                                             'registry'),
 'docs/items.json': ('9ad46f8b4b6c3591516a5689626f8c917e9d6d9d86742fd1db7f2044f9eac898',
                     'existing-unqualified',
                     'existing repository artifact; permission is not established by this registry'),
 'hero-preview/heroes.json': ('07c4d1a7e75fb665e2da730e4cc42549836f8984ca56db8588430d3786b0e449',
                              'synthetic',
                              'scripts/create_hero_preview.py'),
 'meta-preview/demo.json': ('d11b231827dee5302b8cfa024dc12156f76c32e0a2aa2cd797fc7d6f033f717f',
                            'synthetic',
                            'scripts/generate_meta_demo.py'),
 'tests/fixtures/hero_demo.json': ('b3d7c4badde5145171e962652a6069e37a4b9aac69a1ae36f1f6ccb7cd3ba5cc',
                                   'synthetic',
                                   'project synthetic fixture; owner review required'),
 'tests/fixtures/synthetic_engine.json': ('cf165f870f798476186c83c7b480ba69d3abe3c9756511fb1fce4e0c4a492824',
                                          'synthetic',
                                          'project synthetic fixture; owner review required')}


def looks_private(value):
    """Detect known shapes recursively, even when a container claims to be demo data."""
    if isinstance(value,list): return any(looks_private(x) for x in value)
    if not isinstance(value,dict): return False
    if value.get('demo') is False and isinstance(value.get('heroes'),list): return True
    if 'coverage_by_hero' in value and isinstance(value.get('heroes'),list): return True
    if 'player_selectable' in value and 'starting_stats' in value: return True
    if value.get('type')=='ability' and 'properties' in value and 'hero' in value: return True
    if {'hero_id','wins','losses','matches'} <= value.keys() and ('hero_build_id' in value or 'build_id' in value): return True
    if {'hero_scaling','abilities'} <= value.keys(): return True
    return any(looks_private(x) for x in value.values())


def validate_artifact(path, content, registry=ARTIFACTS, pins=APPROVED_PINS):
    entry=registry.get(path)
    if not isinstance(entry,dict) or set(entry)!={'sha256','kind','origin'}: return 'unregistered artifact or invalid provenance record'
    expected=entry['sha256'];kind=entry['kind'];origin=entry['origin']
    if kind not in KINDS or not isinstance(origin,str) or not origin.strip() or not isinstance(expected,str) or len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected): return 'invalid provenance record'
    if pins.get(path)!=(expected,kind,origin): return 'artifact lacks separate provenance pin'
    suffix=PurePosixPath(path).suffix.lower()
    canonical=content.replace(b'\r\n',b'\n') if suffix in TEXT_SUFFIXES else content
    if hashlib.sha256(canonical).hexdigest()!=expected: return 'content differs from reviewed provenance and digest'
    if suffix=='.json':
        try: value=json.loads(canonical.decode('utf-8-sig'))
        except (ValueError,UnicodeDecodeError): return 'invalid JSON'
    return None


def check(root=ROOT,registry=ARTIFACTS,pins=APPROVED_PINS):
    root=Path(root)
    proc=subprocess.run(['git','ls-files','--cached','-z'],cwd=root,capture_output=True)
    if proc.returncode: print('Could not inspect staged paths.',file=sys.stderr);return 1
    paths=proc.stdout.decode('utf-8',errors='surrogateescape').split('\0');bad=[]
    for path in filter(None,paths):
        parts=PurePosixPath(path).parts;lower=path.lower()
        if any(x.lower() in ('private-data','private-source') for x in parts) or '.private.' in lower or PurePosixPath(lower).name.startswith('.env'):
            bad.append(path+': private path');continue
        suffix=PurePosixPath(path).suffix.lower()
        if suffix not in DATA_SUFFIXES and suffix not in SOURCE_SUFFIXES and PurePosixPath(path).name not in SOURCE_NAMES:
            bad.append(path+': unregistered file type');continue
        blob=subprocess.run(['git','show',':'+path],cwd=root,capture_output=True)
        if blob.returncode:bad.append(path+': unreadable staged file');continue
        local=root/path
        if local.is_symlink() or not local.is_file():bad.append(path+': missing or symlinked working file');continue
        working=local.read_bytes()
        if suffix in DATA_SUFFIXES:
            reason=validate_artifact(path,blob.stdout,registry,pins)
            if reason:bad.append(path+': staged '+reason);continue
            reason=validate_artifact(path,working,registry,pins)
            if reason:bad.append(path+': working '+reason)
        else:
            for label,content in (('staged',blob.stdout),('working',working)):
                try:
                    if len(content)>4*1024*1024 or b'\0' in content: raise ValueError('invalid source file')
                    decoded=content.decode('utf-8-sig')
                except (ValueError,UnicodeDecodeError):
                    bad.append(path+': '+label+' invalid or oversized source');break
                try: value=json.loads(decoded)
                except ValueError: continue
                if looks_private(value):bad.append(path+': '+label+' private-shaped JSON disguised as source');break
    if bad:
        print('Artifact provenance check failed:\n'+'\n'.join(bad),file=sys.stderr);return 1
    print('PASS: staged and working artifacts match provenance policy; source files passed basic checks.')
    return 0

if __name__=='__main__':raise SystemExit(check())
