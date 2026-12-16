"""Build engine-block/data/polity_override_duchy_fr.json: duchy-level polities for France ~1200 (Block 1 only), as `style.polity_override` entries.
Method (documented in docs 25.21): the duchy/county outlines are the MODERN DEPARTMENTS (Natural Earth admin_1, public domain) that cover the historical
fief, checked by eye against Shepherd, Historical Atlas (1911) p.69 'France, 1154-1184' (UT Austin PCL scan) and Droysen (1886). Not a pixel trace of the scan:
the scan carries only 3 colour classes (royal domain / English / other fiefs), fief borders are fine dotted lines, so there are no colour blocks to vectorise.
Expected error: up to ~20-30 km on fief borders that do not follow department borders.
Usage: python make_duchy_override.py <ne_10m_admin_1_states_provinces.geojson> <out.json>"""
import json, sys, unicodedata
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union
nz = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn').casefold().replace("'", ' ').replace('-', ' ')
src, out = sys.argv[1], sys.argv[2]
fc = json.load(open(src, encoding='utf8'))
dep = {nz(f['properties']['name']): shape(f['geometry']) for f in fc['features'] if f['properties']['admin'] == 'France'}
GROUPS = {   # name: (member, departments)
    'Duchy of Normandy': ('Angevin', ['Manche', 'Calvados', 'Orne', 'Eure', 'Seine-Maritime']),
    'Duchy of Brittany': ('Angevin', ['Finistere', "Cotes-d'Armor", 'Morbihan', 'Ille-et-Vilaine', 'Loire-Atlantique']),
    'Counties of Anjou, Maine and Touraine': ('Angevin', ['Maine-et-Loire', 'Mayenne', 'Sarthe', 'Indre-et-Loire']),
    'County of Poitou': ('Angevin', ['Vienne', 'Deux-Sevres', 'Vendee', 'Charente-Maritime', 'Charente']),
    'Duchy of Aquitaine': ('Angevin', ['Gironde', 'Landes', 'Lot-et-Garonne', 'Dordogne']),
    'Duchy of Burgundy': ('(Kingdom of France)', ["Cote-d'Or", 'Saone-et-Loire']),
}
res = []
for name, (member, ds) in GROUPS.items():
    gs = []
    for d in ds:
        k = nz(d)
        if k not in dep: raise SystemExit('department not found: ' + d)
        gs.append(dep[k])
    g = unary_union(gs).simplify(0.01)
    res.append({'name': name, 'op': 'replace', 'member': member, 'geometry': mapping(g), 'from': 1195, 'to': 1205, 'source': 'Natural Earth admin_1 departments; cross-check Shepherd 1911 p.69, Droysen 1886'})
# Cliopatria's Angevin Empire polygon is blobby/square in France: keep only the island part, the French part is now the duchies above
res.append({'name': 'Angevin Empire', 'op': 'intersect', 'geometry': mapping(box(-12, 49.9, 3, 61)), 'from': 1195, 'to': 1205})
json.dump(res, open(out, 'w'), separators=(',', ':'))
print('wrote', out, len(res), 'entries')
