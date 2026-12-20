"""Build static demo profiles from synthetic fixtures or write private profiles externally."""
import argparse
import json
from pathlib import Path
from scripts.data_engine.common import REPOSITORY, canonical
from scripts.data_engine.hero_profile import profile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, default=REPOSITORY / 'tests/fixtures/hero_demo.json')
    p.add_argument('--output', type=Path, default=REPOSITORY / 'hero-preview/heroes.json')
    p.add_argument('--demo', action='store_true', help='Permit only the checked-in synthetic fixture to write into the repository')
    args = p.parse_args()
    src, dst = args.input.resolve(), args.output.resolve()
    synthetic = (REPOSITORY / 'tests/fixtures/hero_demo.json').resolve()
    if dst == REPOSITORY or REPOSITORY in dst.parents:
        if not args.demo or src != synthetic or dst != (REPOSITORY / 'hero-preview/heroes.json').resolve():
            p.error('Only the checked-in synthetic fixture may be written to the public preview')
    data = json.loads(src.read_text(encoding='utf-8-sig'))
    result = {'schema_version': 1, 'demo': src == synthetic, 'heroes': [profile(x['hero'], x['abilities'], data['provenance']) for x in data['heroes']]}
    ids = [x['id'] for x in result['heroes']]
    if len(ids) != len(set(ids)):
        p.error('Duplicate hero ID')
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(canonical(result))
    print('Wrote', len(ids), 'profiles; demo:', result['demo'])


if __name__ == '__main__':
    main()
