"""Create a minimal, reproducible standard-shop data snapshot from an API export."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path, help='Private full API export JSON')
parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'data' / 'raw.json')
args = parser.parse_args()
source = json.loads(args.source.read_text(encoding='utf-8'))
keys = ('type','shopable','item_tier','class_name','name','item_slot_type','cost','is_active_item','activation','shop_image_webp','shop_image','component_items')
property_keys = ('value','postfix','display_units','label','prefix','postvalue_label')
section_keys = ('elevated_properties','important_properties','properties')
result = []
for item in source:
    if item.get('type') != 'upgrade' or not item.get('shopable') or not 1 <= item.get('item_tier', 0) <= 4:
        continue
    row = {k:item[k] for k in keys if k in item}
    row['properties'] = {}
    for key, prop in item.get('properties',{}).items():
        row['properties'][key] = {k:prop[k] for k in property_keys if k in prop}
        if prop.get('scale_function'):
            row['properties'][key]['scale_function'] = True
    row['tooltip_sections'] = [
        {**({'section_type':sec['section_type']} if 'section_type' in sec else {}),
         'section_attributes':[{k:att[k] for k in section_keys if k in att}
                               for att in sec.get('section_attributes',[])]}
        for sec in item.get('tooltip_sections',[])
    ]
    result.append(row)
args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(',',':')), encoding='utf-8')
print(f'Prepared {len(result)} standard item records: {args.output.name}')
