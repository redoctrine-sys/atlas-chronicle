#!/usr/bin/env python3
"""naskah_stage.py — cek mesin untuk naskah format stage (Atlas Chronicles / map-timeline).

Format yang dibaca (SKILL §10.2):
  ### Blok 7 — Inggris–Prancis I (1199–1203)
  - **PA05a** — teks VO persis [catatan kurung siku di ujung dibuang]
  - **[NAPAS]** / **[NAPAS — hening besar …]** / **[TIRAI]** / **[ADEGAN BESAR n/12 — …]**
Badan naskah berhenti di `## Lampiran` pertama.

Subperintah:
  cek       <naskah.md> [--lama versi-lama.md]        gerbang mesin: hitungan, napas, panjang, rujukan, lampiran
  paket     <baru.md> <lama.md>                        paket review DIFF: baris berubah + 2 baris tetangga
  sumber    <naskah.md> <kartu.md> [--hanya-baru lama.md]  tiap baris VO punya kartu fakta lolos
  tokoh     <naskah.md>                                kemunculan nama per blok + posisi terakhir
  lampiran  <naskah.md>                                cetak Lampiran A segar (jangan diketik tangan)
  sinkron   <naskah.md> <shot_plan.json>               kode/urutan/teks + subtitle; jalankan SEKALI sesudah kunci

Keluaran: GAGAL = wajib diperbaiki (exit 1); BACA = titik yang harus dibaca manusia/agen, bukan vonis.
Skrip tidak menilai fakta, ironi, atau rasa; ia hanya memastikan reviewer tidak menghabiskan putaran untuk
hal yang bisa dihitung. Hanya stdlib. Jalankan: python3 -I scripts/naskah_stage.py …
"""
import argparse
import importlib.util
import json
import re
import signal
import sys
from collections import Counter, OrderedDict
from pathlib import Path

sys.dont_write_bytecode = True

KATA = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*")
BARIS = re.compile(r"^\s*[-*]\s+\*\*([A-Z]{1,4}\d+[a-z]*(?:[-·]\d+[a-z]*)?)\*\*\s*(?:\[TAHUN:\s*([^\]]+)\]\s*)?[—–-]+\s*(.+)$")
TANDA = re.compile(r"^\s*[-*]\s+\*\*\[([^\]]+)\]\*\*(.*)$")
EKOR = re.compile(r"(?:\s*\[[^\]]*\])+\s*$")
TAHUN = re.compile(r"\b(1\d{3}|20\d{2}|[5-9]\d{2})\b")
REL = re.compile(r"\b(that (?:same )?(?:year|spring|summer|autumn|winter|month|night|august|november)|the same year|"
                 r"(?:the )?next year|one year later|\w+ years (?:later|earlier|before)|before (?:he|she|they) \w+|"
                 r"tahun itu|tahun yang sama|setahun kemudian)\b", re.I)
GANTI = re.compile(r"^(He|She|They|It|His|Her|Their|Its|That|This|Those|These|Ia|Dia|Mereka|Itu)\b")
MATI = re.compile(r"\b(?:was (?:killed|murdered|executed|poisoned)|were killed|(?:he|she|[A-Z]\w+) died|had (?:him|her) "
                  r"(?:killed|executed)|had \w+ (?:own )?[\w-]+ executed|threw him|is dead|was dead|tewas|dibunuh|wafat)\b")
TURUNAN = re.compile(r"wikipedia|wikiwand|epoch-institute|bordersoftime|atlasforatlas|fandom|dbpedia|alchetron|"
                     r"everybodywiki|kiddle|military-history\.fandom|britannica\.com/summary", re.I)
BULAN = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
         "December", "Sunday", "Some", "Christian", "The", "Third", "First", "North", "South", "East", "West"}
BESAR = re.compile(r"\b[A-Z][\w’'\-]*[a-zà-ÿ](?:[\w’'\-]*)")


def kata(t):
    return KATA.findall(t)


def kalimat(t):
    return [s for s in re.split(r"(?<=[.!?…])\s+", t.strip()) if kata(s)]


def baca(path):
    """Kembalikan daftar unsur berurutan: {j: vo|napas|hening|tirai|besar|layar, kode, teks, blok, nama, no}."""
    out, blok, nama = [], None, ""
    with open(path, encoding="utf-8") as f:
        isi = f.read().splitlines()
    for no, ln in enumerate(isi, 1):
        if re.match(r"^##\s+Lampiran", ln):
            break
        m = re.match(r"^##\s+PROLOG\b(.*)", ln, re.I)
        if m:
            blok, nama = "Prolog", m.group(1).strip(" —")
            continue
        m = re.match(r"^###\s+Blok\s+(\d+)\s*[—–-]*\s*(.*)", ln)
        if m:
            blok, nama = m.group(1), m.group(2).strip()
            continue
        u = {"blok": blok, "nama": nama, "no": no, "kode": None, "teks": ""}
        m = BARIS.match(ln)
        if m:
            u.update(j="vo", kode=m.group(1), tahun_layar=m.group(2), teks=EKOR.sub("", m.group(3)).strip())
            out.append(u)
            continue
        m = TANDA.match(ln)
        if m:
            t = m.group(1).upper()
            j = ("hening" if "HENING" in t else "napas") if t.startswith("NAPAS") else \
                "tirai" if t.startswith("TIRAI") else "besar" if t.startswith("ADEGAN BESAR") else \
                "layar" if t.startswith("LAYAR") else None
            if j:
                u.update(j=j, teks=m.group(1))
                out.append(u)
    return out, isi


def vo(u):
    return [x for x in u if x["j"] == "vo"]


def peta_vo(u):
    return OrderedDict((x["kode"], x) for x in vo(u))


def dtk(x, a):
    return len(kata(x["teks"])) / a.tempo + a.jeda_baris


def rentang(u, a):
    """Rentang VO berturut-turut tanpa napas/hening/tirai. Pergantian blok tanpa penanda TIDAK memutus."""
    hasil, cur = [], []
    for x in u:
        if x["j"] == "vo":
            cur.append(x)
        elif x["j"] in ("napas", "hening", "tirai", "layar") and cur:
            hasil.append(cur)
            cur = []
    if cur:
        hasil.append(cur)
    return [(sum(dtk(x, a) for x in r), r) for r in hasil]


def lampiran_a(isi):
    """kode per blok menurut tabel Lampiran A yang tertulis (blok -> urutan kode)."""
    out, di = {}, False
    for ln in isi:
        if ln.startswith("## "):
            di = ln.startswith("## Lampiran A")
        if di and ln.startswith("|"):
            c = [s.strip() for s in ln.strip().strip("|").split("|")]
            if len(c) >= 3 and c[1].isdigit():
                out[c[1]] = re.findall(r"(?<![\w.])[A-Z]{1,4}\d+[a-z]*(?:·\d+[a-z]*)?(?![\w.])", re.sub(r"\[[^\]]*\]", "", c[2]))
    return out


def lint_kata(v, bahasa):
    """Daftar kata yang sama dengan naskah_cek.py lint; ditandai untuk dibaca, bukan auto-gagal."""
    spec = importlib.util.spec_from_file_location("naskah_cek", Path(__file__).resolve().with_name("naskah_cek.py"))
    nc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nc)
    hasil = []
    for nama, pola in nc.LINT[bahasa].items():
        kena = [f"{x['kode']} “{m.group(0)}”" for x in v for p in pola
                for m in re.finditer(r"(?<!\w)(?:" + p + r")(?!\w)", x["teks"], re.I)]
        if kena:
            hasil.append(f"lint {nama}: {', '.join(kena)}")
    return hasil


def cmd_cek(a):
    u, isi = baca(a.berkas[0])
    v, gagal, lihat = vo(u), [], []
    if not v:
        print("GAGAL  0 baris VO terbaca — format bukan format stage (SKILL §10.2)")
        return 1
    n_kata = sum(len(kata(x["teks"])) for x in v)
    c = Counter(x["j"] for x in u)
    hen = c["hening"]
    nap = c["napas"] + hen
    jeda = c["napas"] * 2.5 + hen * 4 + c["tirai"] * 4
    blk = []
    for x in u:
        if x["blok"] not in blk:
            blk.append(x["blok"])
    bicara = n_kata / a.tempo + len(v) * a.jeda_baris
    total = bicara + jeda
    print(f"baris VO {len(v)} · kata {n_kata} · blok {len([b for b in blk if b and b.isdigit()])} · napas {nap} (hening besar {hen}) "
          f"· tirai {c['tirai']} · adegan besar {c['besar']}")
    print(f"durasi naskah ±{total/60:.1f} mnt · pace ±{n_kata/(total/60):.0f} kata/mnt (tempo {a.tempo}, antarbaris {a.jeda_baris} dtk; "
          f"gerak peta belum dihitung) · untuk 120/110 kata/mnt film {n_kata/120:.1f}/{n_kata/110:.1f} mnt")
    # per blok
    print("\nblok | baris | kata | dtk | napas | rentang terpanjang tanpa napas")
    rt = rentang(u, a)
    for b in blk:
        bv = [x for x in v if x["blok"] == b]
        if not bv:
            continue
        rb = max((d for d, r in rt if any(x["blok"] == b for x in r)), default=0)
        print(f"{b} | {len(bv)} | {sum(len(kata(x['teks'])) for x in bv)} | {sum(dtk(x, a) for x in bv):.0f} | "
              f"{sum(1 for x in u if x['blok'] == b and x['j'] in ('napas', 'hening'))} | {rb:.0f}")
    # GAGAL keras
    for k, n in Counter(x["kode"] for x in v).items():
        if n > 1:
            gagal.append(f"{k}: kode dipakai {n} kali")
    for d, r in rt:
        if d > a.rentang_maks:
            gagal.append(f"{r[0]['kode']}–{r[-1]['kode']} (blok {r[0]['blok']}): {d:.0f} dtk / {len(r)} baris tanpa napas (> {a.rentang_maks:.0f})")
    for i, x in enumerate(u):
        if x["j"] == "layar" and any(y["j"] == "vo" for y in u[i + 1:]):
            gagal.append(f"baris VO sesudah layar gelap (L{x['no']}) — penutup keras dilanggar")
    for x in v:
        for s in kalimat(x["teks"]):
            if len(kata(s)) > 30:
                gagal.append(f"{x['kode']}: kalimat {len(kata(s))} kata (> 30)")
    la = lampiran_a(isi)
    for b, kode in la.items():
        badan = [x["kode"] for x in v if x["blok"] == b]
        if set(kode) != set(badan):
            gagal.append(f"Lampiran A blok {b} basi: hilang {sorted(set(badan)-set(kode))} · lebih {sorted(set(kode)-set(badan))} → jalankan `lampiran`")
        elif kode != badan:
            lihat.append(f"Lampiran A blok {b}: urutan kode beda dari badan → jalankan `lampiran`")
    if hen != a.hening:
        lihat.append(f"hening besar {hen}, konsep {a.hening}")
    # BACA
    lama = peta_vo(baca(a.lama)[0]) if a.lama else None
    baru = {x["kode"] for x in v if lama is None or x["kode"] not in lama or lama[x["kode"]]["teks"] != x["teks"]}
    pjg = [f"{x['kode']} {len(kata(x['teks']))}" for x in v if len(kata(x["teks"])) > 25 and x["kode"] in baru]
    if pjg:
        lihat.append(f"{len(pjg)} baris > 25 kata — pecah atau beri alasan: {', '.join(pjg)}")
    lihat += lint_kata([x for x in v if x["kode"] in baru], a.bahasa)
    for p, q in zip(v, v[1:]):
        tp, tq = TAHUN.findall(p["teks"]), TAHUN.findall(q["teks"])
        if (p["kode"] in baru or q["kode"] in baru) and set(tp) & set(tq) and p["blok"] == q["blok"]:
            lihat.append(f"{p['kode']}→{q['kode']}: tahun {sorted(set(tp) & set(tq))[0]} diucapkan dua kali berurutan")
    akhir = None
    for i, x in enumerate(v):
        dekat = lama is None or any(y["kode"] in baru for y in v[max(0, i - 1):i + 1])
        m = REL.search(x["teks"])
        if m and dekat and i:
            lihat.append(f"{x['kode']}: “{m.group(0)}” → tahun terakhir terucap {akhir or '—'} (cocok?)")
        if lama is not None and dekat and i and GANTI.match(x["teks"]) and not (m and m.start() < 5):
            lihat.append(f"{x['kode']}: dibuka “{GANTI.match(x['teks']).group(0)}” sesudah {v[i-1]['kode']} “…{' '.join(v[i-1]['teks'].split()[-7:])}” — menunjuk siapa?")
        t = TAHUN.findall(x["teks"])
        akhir = t[-1] if t else akhir
    for b in blk:
        mt = [x for x in v if x["blok"] == b and MATI.search(x["teks"])]
        if len(mt) > 1 and any(x["kode"] in baru for x in mt):
            lihat.append(f"blok {b}: {len(mt)} baris kematian {[x['kode'] for x in mt]} — orang yang sama dua kali / bocor sebelum adegannya?")
        tt = [x["kode"] for x in v if x["blok"] == b and re.search(r":\s+(?:the )?[A-Z]\w+(?: \w+){0,3}\.$", x["teks"])]
        if len(tt) > 1:
            lihat.append(f"blok {b}: pola “: Nama.” {len(tt)}x {tt} (maks 1)")
    if lama is not None:
        tambah = [k for k in peta_vo(u) if k not in lama]
        ul = baca(a.lama)[0]
        dn = nap - sum(1 for x in ul if x["j"] in ("napas", "hening"))
        perlu = max(0, len(tambah) - len([k for k in lama if k not in peta_vo(u)])) // 5
        print(f"\nbanding lama: +{len(tambah)} baris · −{len([k for k in lama if k not in peta_vo(u)])} · ubah "
              f"{len(baru) - len(tambah)} · napas {dn:+d}")
        if dn < perlu:
            gagal.append(f"napas bertambah {dn}, sisipan {len(tambah)} baris → wajib ≥ {perlu} (§5.4 butir 6)")
    print(f"\n== GAGAL {len(gagal)} ==")
    for g in gagal:
        print("GAGAL  " + g)
    print(f"== BACA {len(lihat)} ==")
    for g in lihat:
        print("BACA   " + g)
    return 1 if gagal else 0


def cmd_paket(a):
    nb, nl = a.berkas
    U, L = baca(nb)[0], baca(nl)[0]
    b, l = peta_vo(U), peta_vo(L)
    kb, kl = list(b), list(l)
    tanda = {}
    for k in kb:
        if k not in l:
            tanda[k] = "BARU"
        elif b[k]["teks"] != l[k]["teks"]:
            tanda[k] = "UBAH"
    # pindah: kode sama, teks sama, tetapi pendahulu (di antara kode yang ada di kedua versi) berbeda
    ada = set(kb) & set(kl)
    sb, sl = [k for k in kb if k in ada], [k for k in kl if k in ada]
    if sb != sl:
        import difflib
        tetap = set()
        for m in difflib.SequenceMatcher(None, sl, sb, autojunk=False).get_matching_blocks():
            tetap |= set(sl[m.a:m.a + m.size])
        for k in sb:
            if k not in tetap:
                tanda[k] = (tanda.get(k, "") + "+PINDAH").lstrip("+")
    hilang = [k for k in kl if k not in b]
    urut = [x for x in U if x["j"] in ("vo", "napas", "hening", "tirai", "besar", "layar")]
    idx = {x["kode"]: i for i, x in enumerate(b.values())}
    sentuh = {idx[k] for k in tanda}
    for k in hilang:                       # tetangga dari baris yang dibuang ikut dibaca
        i = kl.index(k)
        for j in range(i - 1, -1, -1):
            if kl[j] in b:
                sentuh.add(idx[kl[j]])
                break
    tampil = set()
    for i in sentuh:
        tampil |= set(range(max(0, i - 2), min(len(kb), i + 3)))
    print(f"# Paket review diff\n\nBaru: `{nb}` · Lama: `{nl}`\n")
    s = Counter(t for t in tanda.values())
    print(f"Berubah: {dict(s)} · dibuang: {hilang or '—'} · dibaca: {len(tampil)} dari {len(kb)} baris\n")
    print("Lingkup reviewer: HANYA baris bertanda dan sambungannya. Baris tanpa tanda = konteks, sudah lolos.\n")
    blok, celah, i = None, False, -1
    for x in urut:
        if x["j"] == "vo":
            i += 1
            if i not in tampil:
                celah = True
                continue
            if x["blok"] != blok:
                blok = x["blok"]
                print(f"\n### Blok {blok} — {x['nama']}\n" if blok != "Prolog" else "\n### Prolog\n")
            elif celah:
                print("- …")
            celah = False
            t = tanda.get(x["kode"])
            print(f"- {'**' + t + '** ' if t else ''}`{x['kode']}` {x['teks']}")
            if t and "UBAH" in t:
                print(f"  - lama: {l[x['kode']]['teks']}")
        elif i in tampil and not celah:
            print(f"- [{x['teks']}]")
    if hilang:
        print("\n### Dibuang\n")
        for k in hilang:
            print(f"- `{k}` (blok {l[k]['blok']}) {l[k]['teks']}")
    return 0


def cmd_sumber(a):
    v = peta_vo(baca(a.berkas[0])[0])
    if a.hanya_baru:
        l = peta_vo(baca(a.hanya_baru)[0])
        v = OrderedDict((k, x) for k, x in v.items() if k not in l or l[k]["teks"] != x["teks"])
    kartu, kol = {}, None
    with open(a.berkas[1], encoding="utf-8") as f:
        for ln in f:
            if not ln.startswith("|"):
                kol = None
                continue
            c = [s.strip() for s in ln.strip().strip("|").split("|")]
            if c[0].lower() == "kode":
                kol = [s.lower() for s in c]
                continue
            if kol is None or set(c[0]) <= set("-: "):
                continue
            r = dict(zip(kol, c))
            for k in re.split(r"[,\s]+", r["kode"].strip("`* ")):
                kartu.setdefault(k, []).append(r)
    gagal = []
    for k, x in v.items():
        if k not in kartu:
            gagal.append(f"{k}: tidak punya kartu — “{x['teks'][:60]}”")
            continue
        for r in kartu[k]:
            st = r.get("status", "").upper()
            if st.startswith("NONFAKTA"):
                continue
            if not st.startswith("LOLOS"):
                gagal.append(f"{k}: status “{r.get('status', '')}” — belum boleh masuk naskah")
                continue
            s1, s2 = r.get("sumber 1", ""), r.get("sumber 2", "")
            satu = "SATU SUMBER" in st
            for nm, s in (("sumber 1", s1), ("sumber 2", s2)):
                if nm == "sumber 2" and satu:
                    continue
                if not s or s in "—-":
                    gagal.append(f"{k}: {nm} kosong")
                elif not re.search(r"https?://|\bh(?:lm|al)?\.\s*\d|\bp{1,2}\.\s*\d|\blf:|direktori#|bab\s*\d", s, re.I):
                    gagal.append(f"{k}: {nm} tanpa URL/halaman (“{s[:40]}”)")
                elif TURUNAN.search(s):
                    gagal.append(f"{k}: {nm} situs ringkasan/turunan Wikipedia — bukan sumber (“{s[:50]}”)")
            if s1 and s1 == s2:
                gagal.append(f"{k}: sumber 1 = sumber 2 (satu rantai)")
            if not r.get("siapa → tindakan → objek → urutan", r.get("klaim", "")):
                gagal.append(f"{k}: kolom siapa → tindakan → objek → urutan kosong")
    print(f"baris dicek {len(v)} · berkartu {sum(1 for k in v if k in kartu)} · GAGAL {len(gagal)}")
    for g in gagal:
        print("GAGAL  " + g)
    print("# Skrip hanya memeriksa kelengkapan kartu. Benar-tidaknya klaim tetap dicek dengan membuka sumbernya (F-5).")
    return 1 if gagal else 0


def cmd_tokoh(a):
    v = vo(baca(a.berkas[0])[0])
    nama = OrderedDict()
    umum = Counter(w.lower() for x in v for w in kata(x["teks"]) if w.islower())
    for x in v:
        for s in kalimat(x["teks"]):
            for m in BESAR.finditer(s):
                w = re.sub(r"['’]s$", "", m.group(0))
                if len(w) < 3 or w in BULAN or umum[w.lower()] or (m.start() == 0 and w.lower() in umum):
                    continue
                nama.setdefault(w, []).append(x)
    print("nama | blok | muncul pertama → terakhir | kalimat terakhir sebelum kembali")
    for w, xs in nama.items():
        bl = list(OrderedDict.fromkeys(x["blok"] for x in xs))
        if len(bl) < 2:
            continue
        kembali = next((xs[i - 1] for i in range(1, len(xs)) if xs[i]["blok"] != xs[i - 1]["blok"]), xs[0])
        print(f"{w} | {', '.join(bl)} | {xs[0]['kode']} → {xs[-1]['kode']} | {kembali['kode']}: {kembali['teks'][-90:]}")
    print("# Cek mata: dua orang bernama sama? tokoh kembali dengan pihak/keadaan berbeda tanpa disebut? (§5.4 butir 5)")
    return 0


def cmd_lampiran(a):
    u, _ = baca(a.berkas[0])
    v = vo(u)
    nap = sum(1 for x in u if x["j"] in ("napas", "hening"))
    k = sum(len(kata(x["teks"])) for x in v)
    print(f"**Hitungan (dibuat `naskah_stage.py lampiran`): {len(v)} baris VO, {k} kata, {nap} penanda [NAPAS]; "
          f"{k/120:.1f}–{k/110:.1f} menit pada 120–110 kata/menit.**\n\n| Babak | Blok | Isi (kode baris, urut tampil) |\n|---|---|---|")
    g = OrderedDict()
    for x in v:
        g.setdefault((x["blok"], x["nama"]), []).append(x["kode"])
    for (b, n), ks in g.items():
        print(f"| {n} | {b} | {', '.join(ks)} |")
    return 0


def cmd_sinkron(a):
    v = vo(baca(a.berkas[0])[0])
    with open(a.berkas[1], encoding="utf-8") as f:
        d = json.load(f)
    R, gagal = d["baris"], []
    A, B = [x["kode"] for x in v], [r["kode"] for r in R]
    if A != B:
        gagal.append(f"kode/urutan beda: hanya naskah {[k for k in A if k not in B]} · hanya shot plan {[k for k in B if k not in A]}"
                     + (" · urutan beda" if set(A) == set(B) else ""))
    t = {x["kode"]: x["teks"] for x in v}
    rapat = lambda s: re.sub(r"\s+", " ", s).strip()
    tirai = Counter()
    panel = {p.get("panel_id") for p in d.get("panel_registry", [])}
    for r in R:
        k, mt = r["kode"], r.get("mt") or {}
        if k in t and rapat(r["teks"]) != rapat(t[k]):
            gagal.append(f"{k}: teks shot plan ≠ naskah")
        s = r.get("subtitle") or mt.get("subtitle") or {}
        cue = s.get("cue") or []
        if s.get("tampil", True):
            if not cue:
                gagal.append(f"{k}: tidak ada cue subtitle")
            elif rapat(" ".join(c.get("teks", "") for c in cue)) != rapat(r["teks"]):
                gagal.append(f"{k}: gabungan cue ≠ teks — “{rapat(' '.join(c.get('teks', '') for c in cue))[:60]}”")
            akhir = None
            for c in cue:
                bs = c.get("baris")
                if bs is not None:
                    if rapat(" ".join(bs)) != rapat(c.get("teks", "")):
                        gagal.append(f"{k}: gabungan baris ≠ cue (kata terpotong)")
                    if len(bs) > 2 or any(len(z) > 42 for z in bs):
                        gagal.append(f"{k}: cue > 2 baris atau > 42 karakter")
                mulai = next((c[q] for q in ("mulai_relatif_dtk", "mulai_dtk", "mulai") if q in c), None)
                if akhir is not None and mulai is not None and mulai < akhir - 1e-3:
                    gagal.append(f"{k}: cue bertumpuk ({mulai} < {akhir})")
                akhir = mulai + c["durasi_dtk"] if mulai is not None and "durasi_dtk" in c else c.get("selesai_dtk", akhir)
        for j in r.get("rincian_jeda") or []:
            if "tirai" in str(j.get("jenis", "")).lower():
                tirai[r.get("babak")] += 1
        pa = mt.get("panel_aktif")
        for p in pa if isinstance(pa, list) else [pa]:
            p = p.get("panel_id") if isinstance(p, dict) else p
            if isinstance(p, str) and re.fullmatch(r"PN\d+[a-z]?", p) and panel and p not in panel:
                gagal.append(f"{k}: panel_aktif {p} tidak ada di registry")
    for b, n in tirai.items():
        if n > 1:
            gagal.append(f"tirai {n} kali di {b} — jeda/tirai tersalin saat baris dipecah?")
    print(f"naskah {len(A)} baris · shot plan {len(B)} baris · GAGAL {len(gagal)}")
    for g in gagal:
        print("GAGAL  " + g)
    return 1 if gagal else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("perintah", choices=["cek", "paket", "sumber", "tokoh", "lampiran", "sinkron"])
    p.add_argument("berkas", nargs="+")
    p.add_argument("--lama", help="versi pembanding untuk `cek`")
    p.add_argument("--hanya-baru", help="`sumber`: periksa hanya baris baru/berubah terhadap versi ini")
    p.add_argument("--tempo", type=float, default=2.341, help="kata/dtk terukur suara (Helio speed 92, VO v3.19.2)")
    p.add_argument("--jeda-baris", type=float, default=0.6)
    p.add_argument("--rentang-maks", type=float, default=140, help="dtk VO tanpa napas (v3.19.7 lolos ≤132; v3.19.4 gagal ≥147)")
    p.add_argument("--bahasa", choices=["id", "en"], default="en", help="daftar kata lint")
    p.add_argument("--hening", type=int, default=5)
    a = p.parse_args()
    if a.perintah in ("paket", "sumber", "sinkron") and len(a.berkas) != 2:
        p.error(f"{a.perintah} butuh dua berkas")
    return {"cek": cmd_cek, "paket": cmd_paket, "sumber": cmd_sumber, "tokoh": cmd_tokoh,
            "lampiran": cmd_lampiran, "sinkron": cmd_sinkron}[a.perintah](a)


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
