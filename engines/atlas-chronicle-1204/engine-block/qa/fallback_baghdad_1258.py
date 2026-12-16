"""Fallback test: the engine must draw a region it has NO episode data for (Baghdad 1258), from the global sources only (Cliopatria, Natural Earth, Terrarium),
with no realm_rules / realm_palette / city_priority / shield charge table in the config. Expected: GATES PASS, every realm gets a palette/hash colour, no crash.
Usage: python qa/fallback_baghdad_1258.py <assets_tree_of_block1> <work_dir>   then run the printed command."""
import json, os, shutil, sys
tree, work = sys.argv[1], sys.argv[2]; here = os.path.dirname(os.path.abspath(__file__))
dst = os.path.join(work, 'assets'); shutil.copytree(tree, dst, dirs_exist_ok=True)
pl = json.load(open(os.path.join(dst, 'shot_plan.json'), encoding='utf8')); b1 = [b for b in pl['blok'] if b['blok_nomor'] == 1][0]
s3 = dict([s for s in b1['shots'] if s['kode'] == 'B1-03'][0]); s3['kode'] = 'B99-01'; s3['tahun_layar'] = '1258'
nb = dict(b1); nb.update(blok_nomor=99, blok='BAGHDAD-TEST', shots=[s3], jumlah_shot=1); pl['blok'] = [nb]
json.dump(pl, open(os.path.join(dst, 'shot_plan.json'), 'w', encoding='utf8'), ensure_ascii=False)
json.dump({'blok': 99, 'shots': [{'kode': 'B99-01', 'cam': [44.4, 33.3, 14], 'act': ['Abbasid Caliphate'], 'panel': 'still', 'caption': 'Baghdad, February 1258', 'pins': [['BAGHDAD', 44.4, 33.3, [120, 90, 40], 'r']]}]},
          open(os.path.join(dst, 'data-shot', 'blok99.json'), 'w', encoding='utf8'), ensure_ascii=False)
c = json.load(open(os.path.join(here, '..', 'configs', 'blok01.json'), encoding='utf8'))
c['block'].update(number=99, expected_shots=1, snapshot_year=1258); c['inputs']['data_shot'] = 'data-shot/blok99.json'
for k in ('realm_rules', 'realm_palette', 'realm_palette_note', 'city_priority'): c['style'].pop(k, None)
c['style'].get('shield', {}).pop('charge_by_polity', None)
cfg = os.path.join(work, 'config_baghdad.json'); json.dump(c, open(cfg, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('PYTHONUTF8=1 PYTHONHASHSEED=0 python block_engine.py %s --assets %s --gate --no-video --times 1 --out %s --cache <cache>' % (cfg, dst, os.path.join(work, 'out')))
