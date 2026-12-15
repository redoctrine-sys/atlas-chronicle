#!/usr/bin/env python3
"""Bangun manifest label dinamis L16 rev. 2026-12-09 — ADAPTASI SEGMEN 01 (bukan pilot).

Disalin dari ~/workspace/batch-opus-song-v2/bangun_manifest_label.py (prosedur pilot)
dan diubah seperlunya untuk plan segmen-01:
- plan = produksi-1204/segmen-01/shot-plan-segmen-01.json (sha dicatat di manifest);
- teks-panel dibangun dari panel plan itu sendiri (bukan teks-panel.json pilot);
- asersi daftar: segmen hanya memuat SUBSET WAJIB_19 yang disebut di frame segmen
  (bukan seluruh 19) — daftar cek = polity tampil di segmen ini;
- keluaran di segmen-01/ (label-dinamais-segmen-01.json + label-dinamais-detail-segmen-01.json);
  berkas pilot di map-collage/img/ TIDAK disentuh.

Bangun manifest label dinamis L16 rev. 2026-12-09 (agen manifest label dinamis).

- Pasangan (shot, polity) wajib: dihitung dengan logika cek_label_polity.py
  itu sendiri (impor modulnya: ALIAS/cari_alias/kumpulkan_layar/slug2name/
  WAJIB_19/M1_POLITY), agar manifest dan cek tidak pernah divergen.
- Posisi: centroid poligon terlihat polity itu di snapshot 1204
  (cliopatria.geojson, nama persis, FromYear<=1204<=ToYear, tanpa "("),
  diproyeksikan ke px base 4K dengan proyeksi render (sidecar base4k.proj.json
  = rumus proj() render_peta_dunia_1204_v4.py, K14 satu sumber).
  Bila centroid jatuh di luar poligon (multipolygon pulau / kota di celah
  selat), pakai centroid bagian terbesar, lalu titik-dalam-terdekat.
- Empat polity M1 (Latin, Nicaean, Trebizond, Epirus) tidak punya poligon
  sendiri di snapshot 1204: jangkar = kota ibu kota / titik-dalam-terdekat
  di dalam poligon Byzantine Empire 1204 (L16: dilabel lewat overlay M1).
- Tabrakan (B1): kotak label vs 9 kotak label baked (label_boxes.json) dan
  vs label dinamis lain di shot yang sama; geser 8 arah sejauh 0,25x lalu
  0,5x tinggi huruf (MAKS 0,5x — revisi Opus 2026-12-09 Berat 1; dulu 1,5x/3,0x
  menggeser ±390/425 label keluar polity); sesudah TIAP geser pusat kotak WAJIB
  tetap di dalam poligon polity itu (point-in-polygon di ruang px base, yaitu
  geometri yang benar-benar digambar); bila tidak ada geser yang lolos
  -> leader_line=true (entri tetap ada, posisi tetap jangkar; mesin menggambar
  leader line ke tepi laut terdekat).
- FONT_PX 44 (Opus B2; dulu 38/42): em 13 px @720p, tinggi huruf ~14,2 px @1080p.
- Empat polity M1 (Latin/Nicaea/Trebizond/Epirus): label TETAP SEMBUNYI
  (`tampil: false`, Opus B4) sampai overlay M1 dirender dengan partisi —
  overlay-m1-v4.png saat ini hanya punya label "Byzantium partitioned", jadi
  tidak ada geometri partisi untuk PIP. Jangkar kota disimpan sebagai
  `x_ref/y_ref` (BUKAN posisi final), tanpa geser/leader.
- Manifest menyimpan sha256 shot_plan.json (Opus Berat 1.3); cek_label_polity
  GAGAL bila hash beda (manifest basi sesudah plan dibangun ulang).

Keluaran:
  1. label_dinamis.json        — format persis yang dibaca cek_label_polity.py:
     JSON list nama kanonik (19) -> MC_LABEL_DINAMIS.
  2. label_dinamis_detail.json — entri per (shot, polity) untuk engine.
Tidak mengubah shot_plan.json / cek / builder / render script / skill.
"""
import hashlib, json, math, os, sys

sys.path.insert(0, "../../../skills/map-collage-events/scripts")
import cek_label_polity as C

WS = "../../.."
PROD = os.path.join(WS, "produksi-1204")
MC = os.path.join(WS, "map-collage")
SEG = os.path.join(PROD, "segmen-01")
OUT_DIR = SEG
OUT_CEK = os.path.join(OUT_DIR, "label-dinamais-segmen-01.json")
OUT_DETAIL = os.path.join(OUT_DIR, "label-dinamais-detail-segmen-01.json")

# --- proyeksi render (sidecar K14; = proj()/2) ---
sidecar = json.load(open(os.path.join(MC, "img", "base4k.proj.json")))
RX, RY = sidecar["RX"], sidecar["RY"]
def proj_base(lon, lat):
    a = min(abs(lat), 90.0)
    i = min(int(a // 5), 17)
    f = (a - i * 5) / 5.0
    rx = RX[i] * (1 - f) + RX[i + 1] * f
    ry = RY[i] * (1 - f) + RY[i + 1] * f
    s = sidecar["SCALE_base"]
    x = sidecar["cx"] + 0.8487 * math.radians(lon) * rx * s
    y = sidecar["cy"] - 1.3523 * ry * s * (1 if lat >= 0 else -1)
    return round(x, 1), round(y, 1)

# --- geometri Cliopatria 1204 ---
geo = json.load(open(os.path.join(PROD, "peta", "cliopatria.geojson")))
YEAR = 1204
def feats(name):
    return [f for f in geo["features"] if f["properties"]["Name"] == name
            and not name.startswith("(")
            and f["properties"]["FromYear"] <= YEAR <= f["properties"]["ToYear"]]
def polys_of(name):
    out = []
    for f in feats(name):
        g = f["geometry"]
        if g["type"] == "Polygon":
            out.append(g["coordinates"])
        elif g["type"] == "MultiPolygon":
            out.extend(g["coordinates"])
    return out  # list of polygons; polygon = list of rings; ring = [(lon,lat)...]
def ring_area_centroid(ring):
    a = 0.0; cx = 0.0; cy = 0.0
    for i in range(len(ring) - 1):
        x0, y0 = ring[i]; x1, y1 = ring[i + 1]
        cr = x0 * y1 - x1 * y0
        a += cr; cx += (x0 + x1) * cr; cy += (y0 + y1) * cr
    a *= 0.5
    if abs(a) < 1e-12:
        return None
    return (cx / (6 * a), cy / (6 * a), abs(a))
def pip(lon, lat, polys):
    inside = False
    for poly in polys:
        for ring in poly:
            n = len(ring); j = n - 1
            for i in range(n):
                xi, yi = ring[i]; xj, yj = ring[j]
                if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
                    inside = not inside
                j = i
    return inside
def anchor_lonlat(name):
    """Centroid poligon; fallback centroid bagian terbesar; fallback titik
    dalam terdekat (grid 0.05 deg). Kembalikan (lon, lat, metode, di_dalam)."""
    polys = polys_of(name)
    assert polys, f"tidak ada poligon 1204 untuk {name}"
    tot = 0.0; sx = 0.0; sy = 0.0; parts = []
    for poly in polys:
        c = ring_area_centroid(poly[0])
        if c:
            parts.append((c[2], c[0], c[1]))
            tot += c[2]; sx += c[0] * c[2]; sy += c[1] * c[2]
    cx, cy = sx / tot, sy / tot
    if pip(cx, cy, polys):
        return cx, cy, "centroid", True
    parts.sort(reverse=True)
    bx, by = parts[0][1], parts[0][2]
    if pip(bx, by, polys):
        return bx, by, "centroid-bagian-terbesar", True
    # grid search: titik dalam terdekat dari centroid (langkah 0.05 deg)
    best = None
    step = 0.05
    for r in range(1, 41):
        for dx in range(-r, r + 1):
            for dy in (-r, r):
                for lon, lat in ((cx + dx * step, cy + dy * step),
                                 (cx + dx * step, cy - dy * step)):
                    if pip(lon, lat, polys):
                        d = math.hypot(lon - cx, lat - cy)
                        if best is None or d < best[0]:
                            best = (d, lon, lat)
        if best:
            return best[1], best[2], "titik-dalam-terdekat-centroid", True
    raise RuntimeError(f"tidak ada titik dalam untuk {name}")

# Kota ibu kota lebih jujur daripada centroid untuk polity pesisir kecil yang
# poligonnya multipulau / laguna (centroid Pisa jatuh di Sardinia; centroid
# Venesia jatuh di laut). Bila kota di dalam poligon -> pakai kota; bila
# tidak (celah laguna/selat pada resolusi Cliopatria) -> titik-dalam terdekat.
CITY_ANCHOR = {
    "Republic of Pisa": (10.40, 43.72, "Pisa"),
    "Republic of Venice": (12.34, 45.44, "Venice"),
}
def anchor_kota(kanonik, nama_geo):
    clon, clat, kota = CITY_ANCHOR[kanonik]
    polys = polys_of(nama_geo)
    if pip(clon, clat, polys):
        return clon, clat, f"kota-{kota}", True
    best = None
    step = 0.02
    for r in range(1, 61):
        for dx in range(-r, r + 1):
            for dy in (-r, r):
                for lon, lat in ((clon + dx * step, clat + dy * step),
                                 (clon + dx * step, clat - dy * step)):
                    if pip(lon, lat, polys):
                        d = math.hypot(lon - clon, lat - clat)
                        if best is None or d < best[0]:
                            best = (d, lon, lat)
        if best:
            return best[1], best[2], f"titik-dalam-terdekat-{kota}", True
    raise RuntimeError(f"tidak ada titik dalam kota untuk {kanonik}")

# --- kanonik -> slug shot-plan + nama tampil ---
META = {
    "Almohad Caliphate":      ("almohad-caliphate", "Almohad"),
    "County of Champagne":    ("county-of-champagne", "Champagne"),
    "County of Toulouse":     ("county-of-toulouse", "Toulouse"),
    "Ghurid Dynasty":         ("ghurid-dynasty", "Ghurid"),
    "Holy Roman Empire":      ("holy-roman-empire", "Holy Roman Empire"),
    "Khmer Empire":           ("khmer-empire", "Khmer"),
    "Kingdom of France":      ("kingdom-of-france", "France"),
    "Kingdom of Hungary":     ("kingdom-of-hungary", "Hungary"),
    "Kingdom of Jerusalem":   ("kingdom-of-jerusalem", "Kingdom of Jerusalem"),  # K4=B: nama lengkap wajib
    "Papal States":           ("papal-states", "Papal States"),
    "Republic of Pisa":       ("republic-of-pisa", "Pisa"),
    "Republic of Venice":     ("republic-of-venice", "Venice"),
    "Second Bulgarian Empire": ("second-bulgarian-empire", "Bulgaria"),
    "Western Xia":            ("western-xia", "Western Xia"),
    "Latin Empire":           ("latin-empire", "Latin Empire"),
    "Nicaean Empire":         ("nicaean-empire", "Nicaea"),
    "Empire of Trebizond":    ("empire-of-trebizond", "Trebizond"),
    "Despotate of Epirus":    ("despotate-of-epirus", "Epirus"),
    "Kingdom of Scotland":    ("kingdom-of-alba", "Scotland"),
}
# polity M1: (nama Cliopatria induk, lon/lat kota) — jangkar dicari di dalam
# poligon induk terdekat dari kota itu.
M1_ANCHOR = {
    "Latin Empire":        ("Byzantine Empire", 28.98, 41.01, "Constantinople"),
    "Nicaean Empire":      ("Byzantine Empire", 29.72, 40.43, "Nicaea"),
    "Empire of Trebizond": ("Byzantine Empire", 39.72, 41.00, "Trebizond"),
    "Despotate of Epirus": ("Byzantine Empire", 20.98, 39.15, "Arta"),
}
def anchor_m1(kanonik):
    induk, clon, clat, kota = M1_ANCHOR[kanonik]
    polys = polys_of(induk)
    if pip(clon, clat, polys):
        return clon, clat, f"kota-{kota}", True
    best = None
    step = 0.05
    for r in range(1, 41):
        for dx in range(-r, r + 1):
            for dy in (-r, r):
                for lon, lat in ((clon + dx * step, clat + dy * step),
                                 (clon + dx * step, clat - dy * step)):
                    if pip(lon, lat, polys):
                        d = math.hypot(lon - clon, lat - clat)
                        if best is None or d < best[0]:
                            best = (d, lon, lat)
        if best:
            return best[1], best[2], f"titik-dalam-terdekat-{kota}", True
    raise RuntimeError(f"tidak ada titik dalam M1 untuk {kanonik}")

# --- hitung jangkar semua 19 ---
jangkar = {}
for kanonik in sorted(META):
    if kanonik in M1_ANCHOR:
        lon, lat, metode, di_dalam = anchor_m1(kanonik)
        jangkar[kanonik] = {"lon": round(lon, 3), "lat": round(lat, 3),
                            "metode": metode, "di_dalam_poligon_induk": di_dalam,
                            "poligon": "Byzantine Empire (M1, tanpa poligon sendiri 1204)"}
    else:
        nama_geo = kanonik if kanonik != "Kingdom of Scotland" else "Kingdom of Alba"
        if kanonik in CITY_ANCHOR:
            lon, lat, metode, di_dalam = anchor_kota(kanonik, nama_geo)
        else:
            lon, lat, metode, di_dalam = anchor_lonlat(nama_geo)
        jangkar[kanonik] = {"lon": round(lon, 3), "lat": round(lat, 3),
                            "metode": metode, "di_dalam_poligon": di_dalam,
                            "poligon": nama_geo}
    x, y = proj_base(jangkar[kanonik]["lon"], jangkar[kanonik]["lat"])
    jangkar[kanonik]["x"], jangkar[kanonik]["y"] = x, y
    print(f"{kanonik:28s} lon/lat=({jangkar[kanonik]['lon']},{jangkar[kanonik]['lat']}) "
          f"px=({x},{y}) metode={metode} dalam={di_dalam}")

# --- pasangan (shot, polity) wajib — logika cek itu sendiri ---
PLAN_PATH = os.path.join(SEG, "shot-plan-segmen-01.json")
sp = json.load(open(PLAN_PATH))
shots = sp["shots"]
tp = {}
for _sh in shots:
    _ev = (_sh.get("event") or {}).get("id")
    _pn = (_sh.get("event") or {}).get("panel") or {}
    if _ev and _pn:
        tp[_ev] = {"judul": _pn.get("judul", ""), "teks": _pn.get("teks", "")}
req = {}  # (shot, kanonik) -> sorted sumber
for sh in shots:
    sid = sh.get("id", "?")
    mt = sh.get("mt") or {}
    disebut = {}
    for slug in mt.get("polity_aktif") or []:
        disebut.setdefault(C.slug2name(slug), set()).add((sid, "polity_aktif"))
    for sumber, teks in C.kumpulkan_layar(sh):
        if teks:
            C.cari_alias(teks, sumber, sid, disebut)
    ev = (sh.get("event") or {}).get("id") or mt.get("event")
    if ev and ev in tp:
        entri = tp[ev]
        for k in ("judul", "teks"):
            if isinstance(entri.get(k), str):
                C.cari_alias(entri[k], f"teks-panel {ev}.{k}", sid, disebut)
    if mt.get("m1_m2") == "M1":
        for p in C.M1_POLITY:
            disebut.setdefault(p, set()).add((sid, "overlay M1"))
    for n in C.WAJIB_19:
        if n in disebut:
            req[(sid, n)] = sorted({s for _, s in disebut[n]})
print(f"pasangan wajib: {len(req)} di {len({s for s, _ in req})} shot")

# --- poligon di ruang px base (geometri yang benar-benar digambar) ---
def px_polys(name):
    """Poligon 1204 polity `name` diproyeksikan ke px base (list poligon -> ring -> (x,y))."""
    out = []
    for poly in polys_of(name):
        out.append([[proj_base(lon, lat) for lon, lat in ring] for ring in poly])
    return out
def pip_px(x, y, pp):
    inside = False
    for poly in pp:
        for ring in poly:
            n = len(ring); j = n - 1
            for i in range(n):
                xi, yi = ring[i]; xj, yj = ring[j]
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                    inside = not inside
                j = i
    return inside
_PP = {}
def poligon_px(kanonik):
    nama_geo = kanonik if kanonik != "Kingdom of Scotland" else "Kingdom of Alba"
    if nama_geo not in _PP:
        _PP[nama_geo] = px_polys(nama_geo)
    return _PP[nama_geo]

# --- tabrakan B1 ---
baked = json.load(open(os.path.join(MC, "img", "label_boxes.json")))  # [x0,y0,x1,y1] base px
FONT_PX = 44          # Opus B2: em 13 px @720p, huruf ~14,2 px @1080p (L16 >=13 px)
CHAR_W = 22.9         # ~0.52 * FONT_PX per karakter (Alegreya italic)
GESER_DIST = (0.25 * FONT_PX, 0.5 * FONT_PX)  # MAKS 0,5x tinggi huruf (Opus Berat 1.2)
def box(x, y, label):
    w = len(label) * CHAR_W
    return [x - w / 2, y - FONT_PX / 2, x + w / 2, y + FONT_PX / 2]
def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
entries = []
n_geser = 0; n_leader = 0; n_centroid = 0
per_shot = {}
for (sid, kanonik) in sorted(req):
    per_shot.setdefault(sid, []).append(kanonik)
n_m1 = 0; n_luar = 0
for sid in sorted(per_shot):
    placed = []  # kotak dinamis yang sudah ditempatkan di shot ini
    for kanonik in sorted(per_shot[sid], key=lambda k: (jangkar[k]["x"], jangkar[k]["y"])):
        slug, label = META[kanonik]
        j = jangkar[kanonik]
        x, y = j["x"], j["y"]
        if kanonik in M1_ANCHOR:
            # Opus B4: label M1 TETAP SEMBUNYI; tanpa geser/leader/tabrakan.
            n_m1 += 1
            entries.append({
                "shot": sid, "polity": kanonik, "slug": slug, "label": label,
                "tampil": False,
                "tertunda": "B4: label M1 menunggu overlay M1 berpartisi (overlay-m1-v4.png "
                            "hanya berlabel 'Byzantium partitioned'); posisi final dari geometri overlay",
                "lon": j["lon"], "lat": j["lat"], "x": None, "y": None,
                "x_ref": j["x"], "y_ref": j["y"],
                "sumber": req[(sid, kanonik)], "posisi_metode": j["metode"],
                "digeser_px": None, "leader_line": False,
                "pusat_di_poligon": None,
            })
            continue
        pp = poligon_px(kanonik)
        assert pip_px(x, y, pp), f"jangkar {kanonik} di luar poligon px: {x},{y}"
        b = box(x, y, label)
        tabrakan = [bb for bb in baked if overlap(b, bb)] + [pb for pb in placed if overlap(b, pb)]
        geser = None; leader = False
        if tabrakan:
            for dist in GESER_DIST:
                found = None
                for dx, dy in DIRS:
                    n_ = math.hypot(dx, dy)          # vektor satuan: langkah Euclid = dist (diagonal tidak lebih jauh)
                    dx, dy = dx / n_, dy / n_
                    nx, ny = x + dx * dist, y + dy * dist
                    # Berat 1.1: pusat HARUS tetap di dalam poligon sendiri.
                    if not pip_px(nx, ny, pp):
                        continue
                    nb = box(nx, ny, label)
                    if not any(overlap(nb, bb) for bb in baked) and not any(overlap(nb, pb) for pb in placed):
                        found = (nx, ny, dx, dy, dist)
                        break
                if found:
                    x, y = found[0], found[1]
                    geser = {"dx_px": round(found[2] * found[4], 1), "dy_px": round(found[3] * found[4], 1)}
                    b = box(x, y, label)
                    break
            if geser is None:
                leader = True
        placed.append(b)
        if leader:
            n_leader += 1
        elif geser:
            n_geser += 1
        else:
            n_centroid += 1
        di_dalam = pip_px(round(x, 1), round(y, 1), pp)
        if not di_dalam:
            n_luar += 1
        entries.append({
            "shot": sid, "polity": kanonik, "slug": slug, "label": label,
            "tampil": True,
            "lon": j["lon"], "lat": j["lat"], "x": round(x, 1), "y": round(y, 1),
            "x_centroid": j["x"], "y_centroid": j["y"],
            "sumber": req[(sid, kanonik)],
            "posisi_metode": j["metode"],
            "digeser_px": geser, "leader_line": leader,
            "pusat_di_poligon": di_dalam,
        })
assert n_luar == 0, f"{n_luar} entri berpusat di luar poligon"
print(f"entri: {len(entries)} (centroid {n_centroid}, digeser {n_geser}, leader_line {n_leader}, M1 tersembunyi {n_m1}; pusat di luar poligon {n_luar})")

# --- tulis keluaran ---
# Daftar global = polity yang punya >=1 label TAMPIL. Empat polity M1 tersembunyi (B4)
# sengaja TIDAK masuk: mereka tertunda, bukan berlabel.
cek_list = sorted({e["polity"] for e in entries if e["tampil"]})
assert set(cek_list) <= set(C.WAJIB_19 - C.M1_POLITY), f"daftar cek memuat polity di luar WAJIB_19 minus M1: {set(cek_list) - set(C.WAJIB_19 - C.M1_POLITY)}"
assert {e["polity"] for e in entries} <= set(C.WAJIB_19), f"entri memuat polity di luar WAJIB_19: { {e["polity"] for e in entries} - set(C.WAJIB_19)}"
assert len(entries) == len(req)
assert not any(e["polity"] in C.BEBAS_7 for e in entries)
assert all(e["tampil"] or e["polity"] in M1_ANCHOR for e in entries)
baked_names = {"Angevin Empire", "Byzantine Empire", "Ayyubid Sultanate", "Khwarezmid Empire",
               "Sena Dynasty", "Great Jin", "Chámpa", "Southern Song"}
assert not any(e["polity"] in baked_names for e in entries)
SHOT_PLAN_SHA256 = hashlib.sha256(open(PLAN_PATH, "rb").read()).hexdigest()
detail = {
    "format": "label_dinamis_detail v2 segmen-01 (L16 rev. 2026-12-09, revisi Opus Berat 1/B2/B4; adaptasi prosedur pilot untuk plan segmen-01)",
    "shot_plan_sha256": SHOT_PLAN_SHA256,
    "geser_maks_x_tinggi_huruf": 0.5,
    "cek_format": "label_dinamis.json = JSON list nama kanonik (format yang dibaca cek_label_polity.py); "
                  "daftar itu = sorted(set(polity entri detail ini)) — diturunkan dari komputasi yang sama, 0 divergen.",
    "proyeksi": "proj() render_peta_dunia_1204_v4.py via sidecar map-collage/img/base4k.proj.json (K14); koordinat px base 4K (3840x2160)",
    "font_px_base": FONT_PX, "char_w_px_base": CHAR_W,
    "label_baked": sorted(baked_names),
    "jangkar": jangkar,
    "entri": entries,
}
json.dump(cek_list, open(OUT_CEK, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(detail, open(OUT_DETAIL, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("tulis:", OUT_CEK, "|", OUT_DETAIL)
