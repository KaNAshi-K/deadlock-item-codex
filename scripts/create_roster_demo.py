"""Generate synthetic roster records without copying source names or gameplay data."""
import argparse
import json
from pathlib import Path
from scripts.data_engine.common import REPOSITORY


def make_demo(count):
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 1000:
        raise ValueError('count must be 1..1000')
    heroes=[]
    for i in range(1,count+1):
        hero={'id':900000+i,'name':f'Demo hero {i:02}','description':{'lore':None,'role':None,'playstyle':None},'images':{},'starting_stats':{'max_health':{'value':None,'display_stat_name':'Health'},'max_move_speed':{'value':None,'display_stat_name':'Move speed'}},'scaling_stats':{}}
        ability={'type':'ability','id':800000+i,'name':'Example ability','description':{'desc':'Placeholder description; gameplay data is not included.','t1_desc':'Example upgrade description. This is demo content.'},'properties':{'AbilityCooldown':{'value':None,'postfix':'s','scale_function':{'class_name':'demo_formula'}}},'upgrades':[{'property_upgrades':[]}]}
        heroes.append({'hero':hero,'abilities':[ability]})
    return {'provenance':{'source':'Synthetic demonstration data','retrieved_at_utc':'2026-01-01T00:00:00Z','source_version':None},'heroes':heroes}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--count',type=int,required=True);args=p.parse_args()
    output=REPOSITORY/'tests/fixtures/hero_demo.json'
    output.write_text(json.dumps(make_demo(args.count),separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
    print('Wrote synthetic fixtures:',args.count)


if __name__=='__main__':main()
