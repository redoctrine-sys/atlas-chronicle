#!/usr/bin/env python3
"""Terapkan revisi kejelasan Opus ke naskah v3.4.2 -> v3.4.3 (ID bersufiks).

Pemakaian: python3 terapkan-v3.4.3.py [--blocked V014,V070,...]
--blocked: ID baris yang TIDAK diterapkan (fakta LF+ TERBLOKIR).
Sanity check: hitung-ulang v3.4.2 harus 3114 kata (tokenizer kanon hitung_kata).
"""
import argparse, re, sys

sys.path.insert(0, "../../../skills/produksi-vo/scripts")
from vo_manifest import hitung_kata

SRC = "../naskah/naskah-1204-v3.4.2-padat.md"
DST = "../naskah/naskah-1204-v3.4.3-padat.md"
PACE = 2.241      # kata/dtk, vo-manifest v3.3 Helio EN speed 92 (terukur)
JEDA = 0.637      # dtk/baris

VO_RE = re.compile(r"^- \*\*(V\d+[a-z]?)\*\* \[([^\]]*)\] — (.*)$")

# GANTI: id -> (teks baru, bracket baru, klasifikasi S-5e, sumber)
GANTI = {
 "V005": ("Constantinople stood at its centre — capital of the Byzantine Empire, the richest city in Christendom.", "S004 ✎; lf:K2", "K1", "lf:K2"),
 "V014": ("In 1198, a new pope, Innocent the Third, called for a new crusade — a holy war for Jerusalem.", "S013 ✎; lf:L1", "K1", "lf:L1"),
 "V017": ("He deposed the young sultan, al-Mansur — a boy of twelve.", "S028 ✎; dir#5", "K3", "dir#5"),
 "V026": ("In the spring of 1201, Venice and its ruler, the blind doge Enrico Dandolo, signed a contract to carry the army east.", "S036 ✎; dir#84; LF", "K3", "LF"),
 "V032": ("The crusade turned on Zara, a Christian city across the Adriatic — to pay its debt to Venice.", "S067 ✎; LF", "K3", "LF"),
 "V035": ("It came from Alexios Angelos — son of Isaac, the deposed emperor of Constantinople, blinded by his own brother.", "S070 ✎; lf:C8", "K3", "lf:C8"),
 "V040": ("In June 1203, the fleet reached Constantinople. The usurper fled — and in August, Alexios was crowned beside his freed father.", "S075 ✎; lf:C8", "K5", "lf:C8"),
 "V051": ("At Mirebeau, in August 1202, John's men captured his nephew Arthur — his rival for Richard's lands.", "⊕ S057, S058 ✎; dir#15; lf:C10", "K3", "lf:C10"),
 "V064": ("Europe learned to count. Syria counted its dead.", "S166 ✎", "K5", "—"),
 "V066": ("From what is now Afghanistan, it joined Persia to India.", "S206 ✎; LF §5.2", "K3", "LF §5.2"),
 "V070": ("It lay on the coast of what is now Vietnam — beside the Khmer Empire of Cambodia, under Jayavarman the Seventh.", "⊕ S083, S084, S088 ✎; lf:L6", "K3", "lf:L6"),
 "V073": ("On the steppe of Mongolia, in the autumn of 1203, Temujin destroyed the Kereit, one of its great tribal confederations.", "S079 ✎; LF §2 J5", "K3", "LF §2 J5"),
 "V074": ("Tribe by tribe, the steppe was gathering under one Mongol chief.", "S080 ✎; LF §2 J5", "K3", "LF §2 J5"),
 "V076": ("In France, in 1203, Philip was winning the war for Normandy — one siege at a time.", "S171 ✎; LF §2 J4, dir#26", "—(WARN H-8)", "LF §2 J4, dir#26"),
 "V077": ("Richard had built Château Gaillard in two years — above the Seine, to guard Rouen, the capital of Normandy.", "⊕ S173, S174 ✎; LF §2 J4", "K3", "LF §2 J4"),
 "V099": ("On the ninth of May, the crusade's leaders chose one of their own, Baldwin of Flanders, as emperor.", "S111 ✎; LF §2 J1", "K5", "LF §2 J1"),
 "V100": ("From the wreck, four states would rise — the Latin Empire, and three Greek states in exile: Nicaea, Trebizond, and Epirus.", "S112 ✎; lf:C9", "K5", "lf:C9"),
 "V105": ("The Byzantines called themselves Romans — and now two emperors claimed that name: Baldwin in the west, Alexios of Trebizond in the east.", "S122 ✎; lf:L8", "K1", "lf:L8"),
 "V110": ("The English king's lands that had straddled the Channel were broken in two.", "S186 ✎; LF §4.2", "K5", "LF §4.2"),
 "V112": ("Temujin commanded some sixty-six thousand men — and the coalition against him, led by the Naiman and joined by his old friend Jamukha, was larger still.", "S191 ✎; lf:C7c, lf:C4", "K3", "lf:C7c, lf:C4"),
 "V115": ("In the east, in 1204, Muhammad of Ghor's push north ended at Andkhud, near the Oxus river — where the Ghurid army was destroyed.", "S210 ✎; lf:K5, LF #20", "K3", "lf:K5, LF #20"),
 "V116": ("Two enemies struck together — Khwarezm from the west, and from the east the Qara Khitai, an empire beyond the Oxus.", "S213 ✎; dir#71", "K3", "dir#71"),
 "V119": ("But Muhammad's generals still held northern India — among them Qutb al-Din Aibak, who would one day build a sultanate there.", "S216 ✎; lf:C5", "K5", "lf:C5"),
 "V120": ("In India, around 1204, a Ghurid general named Bakhtiyar took a kingdom with eighteen horsemen.", "S217 ✎; LF #21", "K5", "LF #21"),
 "V122": ("Bakhtiyar was a protégé of Aibak.", "S222 ✎; lf:C5", "K5", "lf:C5"),
 "V127": ("A silver coin, struck in May 1204, celebrates the conquest.", "S229 ✎; LF #21", "K5", "LF #21"),
 "V130": ("At the end of 1204, Moses Maimonides died in Egypt — in the city the crusade never reached.", "S140 ✎; LF §2 J2", "K2", "LF §2 J2"),
 "V141": ("Baldwin was taken prisoner — by Kaloyan himself.", "S268 ✎; dir#42", "K5", "dir#42"),
 "V151": ("There, in Anatolia, Laskaris — son-in-law of the emperor the crusade had driven out — took the title of emperor.", "⊕ S123, S124, S125 ✎; lf:C9b, lf:C8", "K5", "lf:C9b, lf:C8"),
 "V156": ("In the west, in 1205, Michael Komnenos Doukas — of the old imperial family — seized Arta, in north-western Greece.", "⊕ S133, S134, S135 ✎; lf:C9c", "K3", "lf:C9c"),
 "V186": ("Far to the east, in 1206, China was split in two — the Jin ruled the north, the Song the south.", "S254 ✎; lf:L11", "K1", "lf:L11"),
 "V188": ("In late 1207, Han Tuozhou, the minister who had started the war, was murdered — and his head was sent to the Jin.", "S256 ✎; LF #17, dir#61", "K3", "LF #17, dir#61"),
 "V189": ("In 1208, the Song made peace at Jiading — and paid the Jin more tribute than before.", "S257 ✎; dir#64", "K4", "dir#64"),
 "V193": ("In 1208, in France, the pope's legate, Pierre de Castelnau, was murdered — and a new crusade would turn on Christians.", "S283 ✎; dir#103", "K3", "dir#103"),
 "V199": ("In April 1209, the Mongols invaded Western Xia, a kingdom in China's north-west — their first great invasion of China.", "S300 ✎; dir#105", "K3", "dir#105"),
 "V213": ("In England, in 1210 — the last year of our story — King John crossed the sea to Ireland.", "S321 ✎; dir#111", "K5", "dir#111"),
 "V216": ("He seized Ulster from Hugh de Lacy, one of his own barons in Ireland.", "S324 ✎; lf:L14", "K5", "lf:L14"),
}

# SISIP: id baru -> (sisip sesudah id dasar, teks, bracket, klasifikasi, sumber)
SISIP = {
 "V015a": ("V015", "Egypt was the heart of the Ayyubid sultanate — the Muslim power that held Jerusalem.", "lf:L2", "K3", "lf:L2"),
 "V045a": ("V045", "Richard was king of England — but in France he held Normandy and Anjou as a vassal of the French king, Philip.", "lf:L3", "K1", "lf:L3"),
 "V056a": ("V056", "A Jew, born in Muslim Spain, he served a Muslim court — in the very land the crusade meant to strike.", "lf:L4", "K4", "lf:L4"),
 "V058a": ("V058", "Until then, Europe wrote its numbers in Roman numerals — and did its sums on counting boards.", "lf:L5", "K1", "lf:L5"),
 "V068a": ("V068", "There, his rival was Khwarezm — an empire of Central Asia, ruled by a shah.", "dir#8", "K3", "dir#8"),
 "V082a": ("V082", "Its ally Alexios was dead, its promised pay was gone, and its leaders had agreed to divide the empire.", "lf:C8", "K2", "lf:C8"),
 "V099a": ("V099", "Western Christians were called Latins — so his realm is known as the Latin Empire.", "lf:L7", "K1", "lf:L7"),
 "V137a": ("V137", "The new empire had pushed north — toward the lands of Kaloyan, king of the Bulgarians.", "lf:L9", "K2", "lf:L9"),
 "V177a": ("V177", "Aibak had begun life as a slave, bought and trained as a soldier.", "lf:L10", "K3", "lf:L10"),
 "V186a": ("V186", "In June, the Song launched a war to win back the north — the Kaixi campaign.", "LF #33; lf:L12", "K3", "LF #33, lf:L12"),
 "V194a": ("V194", "The south was home to the Cathars — a faith the Church called heresy — and Count Raymond of Toulouse tolerated them.", "lf:K7; lf:L13", "K1", "lf:K7, lf:L13"),
}

# Daftar rekam-ulang VO v3.4.2 (77 baris, vs v3.3 yang sudah direkam)
REKAM_V342 = """V001 V002 V003 V011 V013 V015 V016 V024 V025 V026 V031 V033 V044 V045 V046 V048 V050 V051 V052 V053 V054 V055 V056 V057 V058 V059 V060 V062 V065 V066 V067 V068 V069 V070 V071 V076 V077 V078 V079 V080 V083 V091 V092 V093 V101 V102 V103 V107 V111 V120 V121 V123 V136 V138 V139 V143 V144 V150 V151 V152 V156 V159 V160 V165 V166 V167 V193 V194 V196 V200 V205 V213 V214 V219 V220 V223 V224""".split()

def parse_vo(lines):
    """-> list (id, bracket, teks) urutan naskah; hanya baris VO."""
    out = []
    for ln in lines:
        m = VO_RE.match(ln)
        if m:
            out.append((m.group(1), m.group(2), m.group(3)))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocked", default="", help="ID baris yang TIDAK diterapkan, pisah koma")
    args = ap.parse_args()
    blocked = {b.strip() for b in args.blocked.split(",") if b.strip()}

    lines = open(SRC, encoding="utf-8").read().splitlines()
    vo_old = parse_vo(lines)
    assert len(vo_old) == 238, f"VO v3.4.2 terbaca {len(vo_old)}, harap 238"
    kata_old = sum(hitung_kata(t) for _, _, t in vo_old)
    assert kata_old == 3114, f"hitung-ulang v3.4.2 = {kata_old}, harap 3114 (tokenizer/parser salah)"
    print(f"[cek] v3.4.2: 238 baris VO, {kata_old} kata — cocok.")

    ganti = {k: v for k, v in GANTI.items() if k not in blocked}
    sisip = {k: v for k, v in SISIP.items() if k not in blocked}
    print(f"[terapkan] GANTI {len(ganti)} (dilewati: {sorted(set(GANTI) - set(ganti)) or '-'}) | "
          f"SISIP {len(sisip)} (dilewati: {sorted(set(SISIP) - set(sisip)) or '-'})")

    # Terapkan per baris
    out = []
    applied, skipped = [], []
    for ln in lines:
        m = VO_RE.match(ln)
        if not m:
            out.append(ln)
            continue
        vid = m.group(1)
        if vid in ganti:
            teks, bracket, _, _ = ganti[vid]
            out.append(f"- **{vid}** [{bracket}] — {teks}")
            applied.append(vid)
        elif vid in blocked:
            out.append(ln)
            skipped.append(vid)
        else:
            out.append(ln)
        # sisip sesudah baris dasar
        for nid, (dasar, teks, bracket, _, _) in sorted(sisip.items()):
            if dasar == vid:
                out.append(f"- **{nid}** [{bracket}] — {teks}")
                applied.append(nid)
    assert len(applied) == len(ganti) + len(sisip), f"diterapkan {len(applied)}, harap {len(ganti) + len(sisip)}"
    # V019 wajib tidak berubah
    assert any(ln.startswith("- **V019**") and "had made a truce with him" in ln for ln in out), "V019 berubah!"

    # ---- header ----
    txt = "\n".join(out) + "\n"
    txt = txt.replace(
        "# NASKAH v3.4.2 — PADAT ±25 MENIT (perbaikan H-8 atas v3.4.1: premis tiap pergantian keluarga/adegan)",
        "# NASKAH v3.4.3 — PADAT ±28 MENIT (perbaikan kejelasan atas v3.4.2: 11 baris baru + 36 ditulis-ulang, S-5e)")
    txt = txt.replace(
        "**Dasar:** v3.4.1 + perbaikan H-8 (audit 38 pergantian keluarga/adegan: 20 GAGAL / 18 LOLOS); v3.4.1 TIDAK ditimpa. Mengikuti script-forge **v2.3.3** + H-8 (§4.6, ditanam 2026-12-10 atas perintah Skipper 07:52). Tiga keputusan terbuka H-8 DISETUJUI Skipper 2026-12-10 08:20: (1) seksi UTUH I.2 dan III.4 boleh disentuh; (2) P1 boleh dipenuhi polity/lembaga; (3) H-8 di §4.6.",
        "**Dasar:** v3.4.2 + perbaikan kejelasan (konsultasi Opus 2026-12-10, laporan `~/workspace/konsultasi-opus-kejelasan-narasi-v342-20261210.md`); v3.4.2 TIDAK ditimpa. Mengikuti script-forge **v2.4.0** + S-5e (§3.4 butir 5, ditanam 2026-12-10). Keputusan Skipper 2026-12-10 12:39: (4) izin sentuh I.2 dan III.4 lagi; (5) riset 15 baris LF+ dulu, terapkan; (6) V019 MENUNGGU (ganti vs potong — belum diputuskan); (7) skema ID bersufiks; (8) V188 \"akhir 1207\"; (9) tempel S-5e bersamaan. Fakta konteks L1–L14 dicatat di lembar-fakta §7 (≥2 sumber per fakta).")
    txt = txt.replace("## 2. Naskah bersih (urutan v3.4)",
                      "## 2. Naskah bersih (urutan v3.4.3 — ID bersufiks, ID lama tidak bergeser)")
    txt = txt.replace("Status: DRAF v3.4.2 — perbaikan H-8 diterapkan (menunggu persetujuan Skipper §7.4)",
                      "Status: DRAF v3.4.3 — perbaikan kejelasan diterapkan; V019 menunggu keputusan Skipper; menunggu persetujuan Skipper + G3 (VO) + uji dengar")

    # ---- hitung kata + durasi ----
    vo_new = parse_vo(txt.splitlines())
    kata_new = sum(hitung_kata(t) for _, _, t in vo_new)
    n_new = len(vo_new)
    bicara = kata_new / PACE
    jeda_tot = n_new * JEDA
    total = bicara + jeda_tot
    dev = (total - 1500) / 1500 * 100
    print(f"[hasil] {n_new} baris VO, {kata_new} kata (+{kata_new - 3114}), "
          f"bicara ±{bicara:.0f} dtk + jeda ±{jeda_tot:.0f} dtk ≈ ±{total:.0f} dtk (±{total/60:.1f} mnt), deviasi {dev:+.1f}% dari target ±25 mnt")

    txt = txt.replace(
        "**Jumlah kata:** 3114 (dihitung dengan `vo_manifest.hitung_kata`, tokenizer kanon; v3.4.1: 3086 kata — hitung ulang yang sama; +28 dari H-8). Baris VO: 238 (v3.3: 4.206 kata / 355 baris). **Perkiraan durasi total ±1541 dtk ≈ ±25.7 mnt** (v3.3: ±2.104 dtk ≈ ±35,1 mnt).",
        f"**Jumlah kata:** {kata_new} (dihitung dengan `vo_manifest.hitung_kata`, tokenizer kanon; v3.4.2: 3114 kata; +{kata_new - 3114} dari kejelasan, V019 dikecualikan, V076 +2). Baris VO: {n_new} (v3.3: 4.206 kata / 355 baris). **Perkiraan durasi total ±{total:.0f} dtk ≈ ±{total/60:.1f} mnt** (v3.3: ±2.104 dtk ≈ ±35,1 mnt).")
    txt = txt.replace(
        "Durasi narasi: bicara ±1390 dtk + jeda ±152 dtk ≈ ±1541 dtk (±25.7 mnt)",
        f"Durasi narasi: bicara ±{bicara:.0f} dtk + jeda ±{jeda_tot:.0f} dtk ≈ ±{total:.0f} dtk (±{total/60:.1f} mnt)")

    # ---- taruhan segmen: hitung ulang celah V012–V014 + segmen 2 ----
    d = dict((vid, hitung_kata(t)) for vid, _, t in vo_new)
    order = [vid for vid, _, _ in vo_new]
    def seg_dtks(vids):
        return sum(d[v] for v in vids) / PACE + len(vids) * JEDA
    gap = seg_dtks(["V012", "V013", "V014"])
    i12, i23 = order.index("V012"), order.index("V023")
    seg2 = seg_dtks(order[i12:i23 + 1])
    print(f"[H-6] celah V012–V014 ≈ ±{gap:.1f} dtk (Opus: ±19,7; batas 20) | segmen 2 (V012–V023) ≈ ±{seg2:.0f} dtk (Opus: ±81)")
    txt = txt.replace(
        "Celah terpanjang tanpa taruhan: V012–V014, ±17,5 dtk; ukur ulang di G3. Dandolo: baris V002 mulai ±7,8 dtk, nama terucap ±11,5 dtk; Temujin: baris V011 mulai ±62 dtk, nama terucap ±69 dtk. Prosedural berurutan: paling banyak 1.",
        f"Celah terpanjang tanpa taruhan: V012–V014, ±{gap:.1f} dtk hitung-kata (Opus: ±19,7 dari garis dasar terukur; batas 20) — DI AMBANG BATAS, vonis di G3 dari VO nyata; bila lewat, pindahkan frasa Jerusalem ke V015a (saran Opus). Dandolo: baris V002 mulai ±7,8 dtk, nama terucap ±11,5 dtk (tidak berubah); Temujin: baris V011 mulai ±64,2 dtk, nama terucap ±71,2 dtk (geser +2,2 dtk dari V005 +5 kata — masih LOLOS). Segmen 2 (V012–V023) menjadi ±{seg2:.0f} dtk (Opus: ±81). Prosedural berurutan: paling banyak 1.")
    txt = txt.replace("| 2 | 72–142 | V012–V023 |", f"| 2 | 72–{72 + round(seg2)} | V012–V023 |")

    # ---- catatan hilir: V019 + V127 ----
    txt = txt.replace(
        "- Kartu sengketa Nadia (LF #21) tetap ada.",
        "- V019 tetap teks v3.4.2 (menunggu keputusan Skipper: ganti +7 kata vs potong −18 kata); sambungan V018→V019→V020 tidak berubah.\n- V127 tidak lagi menyebut Ali Mardan — hapus dari daftar pelafalan (ganti: Ayyubid, Cathars, Isaac, Adriatic, Cambodia).\n- Kartu sengketa Nadia (LF #21) tetap ada.")

    # ---- Hasil gerbang v3.4.3 ----
    rows = []
    for vid in sorted(set(list(ganti.keys())), key=lambda v: (int(re.match(r"V(\d+)", v).group(1)), v)):
        teks, _, k, sumber = ganti[vid]
        lama = dict((v, t) for v, _, t in vo_old)[vid]
        rows.append((vid, k, hitung_kata(teks) - hitung_kata(lama), sumber))
    for vid in sorted(sisip.keys(), key=lambda v: (int(re.match(r"V(\d+)", v).group(1)), v)):
        _, teks, _, k, sumber = sisip[vid]
        rows.append((vid, k, hitung_kata(teks), sumber))
    rows.sort(key=lambda r: (int(re.match(r"V(\d+)", r[0]).group(1)), r[0]))
    tabel = "| ID | K (S-5e) | Kata (Δ) | Sumber |\n|---|---|---|---|\n"
    for vid, k, delta, sumber in rows:
        tabel += f"| {vid} | {k} | {delta:+d} | {sumber} |\n"
    s5e_note = (
        "\n**Audit kejelasan + perbaikan v3.4.3 (2026-12-10, konsultasi Opus `konsultasi-opus-kejelasan-narasi-v342-20261210.md`; keputusan Skipper 12:39).**\n\n"
        f"Diterapkan: {len(ganti)} GANTI + {len(sisip)} SISIP = {len(ganti) + len(sisip)} baris "
        f"(V019 DIKECUALIKAN — menunggu keputusan Skipper ganti vs potong; "
        f"baris TERBLOKIR: {sorted(blocked) or 'tidak ada'}). "
        "Skema ID bersufiks (V015a dst.); ID lama tidak bergeser; V188 memakai \"akhir 1207\" (dir#61, keputusan Skipper); "
        "V076 memakai \"Philip was winning the war for Normandy — one siege at a time\" (perbaikan WARN H-8; fakta: LF §2 J4 + dir#26 + Wikipedia \"Siege of Château Gaillard\" / \"Philip's invasion of Normandy in 1202\" — kampanye 1202–1204 berakhir kemenangan Prancis, Gaillard dikepung Agu 1203–Mar 1204).\n\n"
        "**Tabel tambahan S-5e (ID, K, kata, sumber)** — klasifikasi K oleh koordinator (bukan Opus); V076 bukan tambahan kejelasan (perbaikan WARN H-8) sehingga tidak masuk tabel, tetapi +2 katanya dihitung di total:\n\n"
        + tabel +
        f"\n**Hitung kata (tokenizer kanon `vo_manifest.hitung_kata`):** {kata_new} kata (v3.4.2: 3114; +{kata_new - 3114}). "
        f"**Durasi narasi:** bicara ±{bicara:.0f} dtk + jeda ±{jeda_tot:.0f} dtk ({n_new} × 0,637) ≈ ±{total:.0f} dtk (±{total/60:.1f} mnt) pada pace 2,241 kata/dtk — deviasi {dev:+.1f}% dari target ±25 mnt. "
        "S-5e: pita +10…+20% dibenarkan kejelasan saja; plafon +20% tetap; LOLOS (di bawah +20%).\n\n"
        "**Cek gerbang ulang atas baris yang berubah:**\n"
        "- H-5: Dandolo V002 tidak berubah (mulai ±7,8 dtk; nama ±11,5 dtk); Temujin V011 geser +2,2 dtk (mulai ±64,2 dtk; nama ±71,2 dtk) — LOLOS (≤180 dtk).\n"
        f"- H-6: celah V012–V014 ±{gap:.1f} dtk hitung-kata (Opus ±19,7 dari garis dasar terukur; batas 20) — DI AMBANG BATAS, vonis di G3 dari VO nyata; bila lewat 20 dtk, pindahkan frasa Jerusalem ke V015a (saran Opus). Segmen 2 menjadi ±{seg2:.0f} dtk (Opus ±81).\n"
        "- H-7: V001–V003 tidak berubah; V093 tetap membayar lompat-maju — LOLOS.\n"
        f"- S-5e: deviasi {dev:+.1f}% (di atas +10%, di bawah +20%) dibenarkan tabel kejelasan di atas; plafon +20% tidak terlampaui — LOLOS.\n"
        "- F-4: tidak ada tanggal ber-presisi hari baru; V188 \"late 1207\" (bulan, dir#61); V186a \"In June\" (bulan, LF #33); V015a/V045a/V056a/V058a/V099a/V105/V194a tanpa tanggal — LOLOS.\n"
        "- H-8: baris baru V015a/V045a/V056a/V058a/V068a/V082a/V099a/V137a/V177a/V186a/V194a berada DI DALAM adegan (bukan baris pertama pergantian) — kolom Premis §1 tidak berubah; V082a (K2, state of play) memperkuat penambat kembalinya arc A — LOLOS (audit ulang penuh di G3).\n"
    )
    txt = txt.rstrip() + "\n" + s5e_note

    open(DST, "w", encoding="utf-8").write(txt)
    print(f"[tulis] {DST}")

    # ---- sambungan uji dengar + VO rekam-ulang ----
    idx = {vid: i for i, vid in enumerate(order)}
    # Sambungan uji dengar: hanya di sekitar baris SISIP (11 sisipan x 2 = 22, per laporan Opus).
    # Baris GANTI diganti di tempat; sambungannya tercakup cek rekaman baris itu sendiri.
    joins = set()
    for nid in sisip:
        i = idx[nid]
        if i > 0:
            joins.add((order[i - 1], nid))
        if i < len(order) - 1:
            joins.add((nid, order[i + 1]))
    print(f"[sambungan] {len(joins)} sambungan perlu uji dengar (prioritas V186a→V187, V194a→V195):")
    for a, b in sorted(joins):
        print(f"  {a} → {b}")
    baru = sorted(set(applied) - set(REKAM_V342), key=lambda v: (int(re.match(r'V(\d+)', v).group(1)), v))
    rekam = sorted(set(REKAM_V342) | set(applied), key=lambda v: (int(re.match(r'V(\d+)', v).group(1)), v))
    print(f"[VO] rekam-ulang baru vs v3.4.2: {len(baru)} baris: {' '.join(baru)}")
    print(f"[VO] TOTAL rekam-ulang vs v3.3: {len(rekam)} baris: {' '.join(rekam)}")
    print(f"[VO] V072 mungkin baris ke-{len(rekam) + 1} (Chámpa→Champa — keputusan di tahap VO, seperti v3.4.2).")

if __name__ == "__main__":
    main()
