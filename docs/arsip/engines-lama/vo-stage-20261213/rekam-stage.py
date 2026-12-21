#!/usr/bin/env python3
"""Rakit naskah v3.7 stage + rekam VO Helio per stage (perintah Skipper 2026-12-13 17:14)."""
import hashlib, json, re, subprocess, wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE = Path.home() / "workspace" / "produksi-1204"
OUT = BASE / "vo-stage-20261213"
TTS = "/opt/hatch/bin/tts"; VOICE = "avocado_v2:MAI_03"; SPEED = 92

# ---------- parse v3.6 ----------
v36 = {}
for line in (BASE/"naskah/naskah-1204-v3.6-padat.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"- \*\*(V[0-9]+[a-z]?)\*\* \[[^\]]*\] — (.+)$", line)
    if m: v36[m.group(1)] = m.group(2).strip()

# ---------- parse Opus THE/POST ----------
opus = (BASE/"perbaikan-opus-thefall-postfall-20261213.md").read_text(encoding="utf-8")
the_lines, post_lines, mode = [], [], None
for line in opus.splitlines():
    if line.startswith("## 1. THE FALL"): mode = "the"; continue
    if line.startswith("## 2. POST FALL"): mode = "post"; continue
    if line.startswith("### Janji"): mode = None; continue
    m = re.match(r"- \*\*(V[0-9]+[a-z]?) \[[TB]\](?: KILASAN[^*]*)?\*\*\s*(?:⚠\s*)?(.+)$", line)
    if m and mode:
        (the_lines if mode=="the" else post_lines).append((m.group(1), m.group(2).strip()))
assert len(the_lines)==17, len(the_lines)
assert len(post_lines)==83, len(post_lines)  # 78 POST + 5 what-if
# tiga kalimat cadangan klaim ⚠
fix = {
 "V129a": "In Egypt, Saladin's brother, al-Adil, still held the throne. The army meant to break him had gone to Constantinople instead. That September, he made a truce with the Christians of the Holy Land.",
 "V226a": "Look ahead. In 1234, the Mongols destroyed the Jin. The Song would be next.",
 "V204a": "In 1210, their envoy told Genghis Khan to bow to a new emperor. The Mongol dynasty's own history says he spat toward the south, and rode away.",
}
post_lines = [(i, fix.get(i,t)) for i,t in post_lines]
kilasan_ids = {"V129a","V149b","V187a","V204a"}

PROLOG = [
 ("P01","Imagine living around the year 1200 — a world coming apart everywhere at once."),
 ("P02","Then the shocking news arrives: crusaders, an army of the cross, have stormed Constantinople, the greatest Christian city in the world."),
 ("P03","And that was only one fire among many."),
 ("P04","In the west, England's royal house was tearing itself apart. Its new king was John, younger brother of the late Richard the Lionheart — the brother he had once chosen over his own dying father. John inherited lands his family had held for over a century. Five years later, he lost Normandy — living up to the name his father gave him: John Lackland."),
 ("P05","On the steppe, a fatherless boy — once a prisoner in a wooden collar — was uniting the warring tribes into one army of horsemen, tens of thousands strong, and still unknown to the world beyond the grass. His name was Temujin."),
 ("P06","In China, Song — the richest empire on earth — had paid the Jin for peace for most of sixty years — then chose war. Two empires, staring at each other, while the real storm gathered behind them both."),
 ("P07","And in the Islamic world, the heirs of Saladin were fighting each other for his empire — while Christians did their work for them, at Constantinople."),
 ("P08","This is that world — twelve years of it, from England to China — and at its centre, one city about to fall. To see how, go back to 1198."),
]

PRE = [
 ("PENGUMUM","Before the fall, the old world still held its breath."),
 ("PF01","We begin with an irony: Constantinople, the greatest Christian city in the world, sacked by crusaders — steered by an old, blind doge."),
 ("PF02","How did it come to this? Go back to 1198, when a new pope, Innocent the Third, called for a crusade — a holy war for Jerusalem."),
 ("PF03","The enemy was the Ayyubid sultanate — the Muslim power that had taken Jerusalem. Its heart was Egypt. Strike Egypt, and Jerusalem could be won back."),
 ("PF04","A year later, in November 1199, at a tournament at Écry, in France, two great lords took the cross: Thibaut of Champagne, grandson of a king of France, and his cousin Louis of Blois. The crusade's army began to gather around them."),
 ("K1199","But one famous crusader was missing. Richard the Lionheart — the king who had fought Saladin for Jerusalem — had died that spring, of a crossbow wound. His crown passed to his younger brother: John."),
 ("PF05","While the crusade gathered, its target was tearing itself apart. Saladin was dead, his sons and his brother were fighting over the pieces of his empire — and in Egypt, in 1200, the brother won: al-Adil took the throne, deposing the young sultan, al-Mansur, a boy of twelve."),
 ("PF06","The Ayyubid sultanate was in chaos. But the crusade coming for it was no better: an army with no ships, and no money to pay for them."),
 ("PF07","In the spring of 1201, Venice and its ruler, the blind doge Enrico Dandolo, signed a contract to carry the army east."),
 ("PF08","The fleet would carry 33,500 men — and 4,500 horses. The price was 85,000 silver marks, fixed, however many came."),
 ("PF09","Weeks later, Thibaut was dead. Boniface of Montferrat, an Italian marquis, was chosen to lead in his place. Venice spent a year building the ships."),
 ("K1201","In 1201, the year Venice began to build, another city burned for four days: Hangzhou, the capital of Song. This was the empire that paid the Jin for peace. No enemy had come — and still, thousands of homes were ash."),
 ("PF09b","In the summer of 1202, the ships were ready — but only twelve thousand crusaders reached Venice. They scraped together little more than half the price — and the rest became a debt."),
 ("PF10","So Venice offered a deal: help us take Zara, and the debt can wait until the crusade's conquests can pay it. Zara was a Christian city that had rebelled against Venice. The crusade's leaders accepted."),
 ("PF11","Then Dandolo took the cross himself. Venice would no longer just carry the army — it would join it. The pope forbade the attack. Some crusaders refused and went home. The rest sailed — and in November 1202, Zara fell."),
 ("K1202","That same year, far to the east, a whole people was broken. The Tatars of the steppe were blamed for poisoning a chief, and leaving his young son fatherless. In 1202, that son crushed them: Temujin."),
 ("PF12","In January 1203, an offer reached the crusade at Zara."),
 ("PF13","It came from Alexios Angelos — son of Isaac, the deposed emperor of Constantinople, blinded by his own brother."),
 ("PF14","He offered two hundred thousand silver marks — nearly six times the debt to Venice."),
 ("PF15","He offered ten thousand soldiers — and the submission of the Orthodox Church to the pope."),
 ("PF16","In return, the crusade would put him on his father's throne."),
 ("PF17","The leaders agreed. Constantinople first — and Egypt after."),
 # tengah S2
 ("V045","While the fleet wintered at Zara, the two greatest kings of the west were at war. John held Normandy and Anjou as a vassal of the French king, Philip — and Philip wanted them for himself."),
 ("V046","John had given him the excuse. He had married Isabella of Angoulême — a girl already promised to one of his own lords. The lord's family appealed to Philip. In 1202, Philip summoned John. John refused — and Philip declared his lands in France forfeit."),
 ("V051",v36["V051"]),("V052",v36["V052"]),
 ("V053","While kings fought over France, the crusade's target lay untouched: Egypt. There, a Jewish refugee served as a physician at a Muslim court. His name was Moses Maimonides."),
 ("V054",v36["V054"]),("V055",v36["V055"]),("V056",v36["V056"]),
 ("V057",v36["V057"]),
 ("V058a","Most of Europe still wrote its numbers in Roman numerals — and did its sums on counting boards."),
 ("V058",v36["V058"]),("V059",v36["V059"]),
 ("V060","In it, he posed a puzzle about breeding rabbits. Its numbers — 1, 2, 3, 5, 8, 13 — now carry a name he was given centuries later: Fibonacci."),
 # tengah S3
 ("V065","While Europe gained new numbers, two brothers ruled an empire from Persia to India. In March 1203, the elder died at Herat — and their empire began to break: the Ghurids."),
 ("V068","The younger, Muhammad, ruled alone — and turned on his rival: Khwarezm, an empire of Central Asia, ruled by a shah."),
 ("V040","In June 1203, the fleet reached Constantinople. In July, it attacked. The blind doge stood at the bow of his galley, and ordered his men to put him ashore. That night, the usurper fled — and in August, Alexios was crowned beside his freed father."),
 ("V041","Now the promise came due. Alexios took the treasures of the churches — and still raised only about half."),
 ("V069",v36["V069"]),("V070",v36["V070"]),("V071",v36["V071"]),("V072",v36["V072"]),
 # tengah S4-pre
 ("V073",v36["V073"]),
 ("V074","Their khan, Toghrul, had once protected him. Temujin had called him father. The steppe had many khans, and Temujin was removing them, one by one."),
 ("V076",v36["V076"]),("V077",v36["V077"]),("V078",v36["V078"]),
 ("V079",v36["V079"]),("V080",v36["V080"]),
]

THE = [("PENGUMUM","Now the fall itself — and far beyond these walls, the world was already changing.")] + the_lines
POST = [("PENGUMUM","After the fall, victory itself began to exact its price.")] + post_lines

STAGES = [("00-prolog","PROLOG",PROLOG),("01-pre-fall","PRE FALL",PRE),
          ("02-the-fall","THE FALL",THE),("03-post-fall","POST FALL",POST)]

def jenis(i):
    if i=="PENGUMUM": return "pengumum"
    if i.startswith("K1") or i in kilasan_ids: return "kilasan"
    return "baris"

# ---------- tulis naskah v3.7 ----------
md = ["# NASKAH v3.7 — rakitan per stage pilot 1204 (2026-12-13)",
 "",
 "Rakitan untuk rekam VO per stage atas perintah Skipper 2026-12-13 17:14",
 "(\"Buat voice masing masing stage. Prolog, pre hingga post\"). Belum vonis",
 "mata/telinga final atas seluruh v3.7.",
 "",
 "Sumber per stage:",
 "- PROLOG: prolog-final-20261213.md FINAL v3 (baris 4 versi 16:38), terkunci.",
 "- PRE FALL: PF01–PF17 + kilasan K1199/K1201/K1202 terkunci (FINAL v2);",
 "  PF09 dipecah PF09+PF09b mengapit K1201 sesuai sisipan FINAL v2;",
 "  bagian tengah urutan baru S2–S4 review-opus-total-script-20261213.md",
 "  (V045–V080, V081/V082/V082a dibuang, V056a dibuang) dengan baris",
 "  pengganti review itu; baris lain teks v3.6 apa adanya.",
 "- THE FALL + POST FALL (+what-if): perbaikan-opus-thefall-postfall-20261213.md",
 "  apa adanya, kecuali tiga klaim ⚠ memakai kalimat cadangan Opus:",
 "  V129a tanpa \"for six years\"; V226a \"Look ahead. In 1234, the Mongols",
 "  destroyed the Jin. The Song would be next.\"; V204a tanpa kalimat pertama.",
 "- PENGUMUM di awal stage PRE/THE/POST (teks pengumum fase berlaku;",
 "  THE versi penegas dunia).",
 "- Koreksi kata cek-fakta-baris-opus-20261213.md sudah tercermin",
 "  (rampasan 50 ribu mark, V092, V099, V043 tanpa \"running out of food\").",
 "",
 f"Total {sum(len(s[2]) for s in STAGES)} baris: " +
 ", ".join(f"{s[1]} {len(s[2])}" for s in STAGES) + ".",
 ""]
for slug, nama, lines in STAGES:
    md += [f"## {nama} ({len(lines)} baris)", ""]
    for i,t in lines:
        tag = {"pengumum":" [PENGUMUM]","kilasan":" [KILASAN]","baris":""}[jenis(i)]
        md.append(f"- **{i}**{tag} — {t}")
    md.append("")
(BASE/"naskah/naskah-1204-v3.7-stage.md").write_text("\n".join(md), encoding="utf-8")
print("naskah v3.7 tertulis:", {s[1]:len(s[2]) for s in STAGES})

# ---------- rekam ----------
def tts_one(text, out_raw):
    cmd=[TTS,"speak","--text-stdin","--voice",VOICE,"--language","en",
         "--format","wav","--speed",str(SPEED),"--output",str(out_raw)]
    try:
        r=subprocess.run(cmd,input=text.encode(),capture_output=True,timeout=180)
    except subprocess.TimeoutExpired:
        return False
    if r.returncode!=0: return False
    try: return json.loads(r.stdout.decode("utf-8","replace")).get("ok") is True
    except Exception: return out_raw.exists() and out_raw.stat().st_size>1000

def peak_dbfs(path):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",str(path),"-af","volumedetect",
                      "-f","null","-"],capture_output=True,text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return float(line.split("max_volume:")[1].split(" dB")[0])
    return None

def sha256(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda:f.read(1<<20),b""): h.update(c)
    return h.hexdigest()

def rekam(job):
    slug, stage, idx, (bid, teks) = job
    folder = OUT/slug; folder.mkdir(parents=True, exist_ok=True)
    final = folder/f"{bid}.wav"; raw = folder/f".tmp-{bid}.wav"
    for attempt in (1,2):
        if raw.exists(): raw.unlink()
        if tts_one(teks, raw):
            mx = peak_dbfs(raw)
            if mx is not None:
                gain = round(-1.0-mx,2)
                r=subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",
                    "-i",str(raw),"-af",f"volume={gain}dB","-ar","24000","-ac","1",
                    "-sample_fmt","s16",str(final)],capture_output=True,text=True)
                if r.returncode==0:
                    if raw.exists(): raw.unlink()
                    with wave.open(str(final),"rb") as w:
                        assert w.getframerate()==24000 and w.getnchannels()==1 and w.getsampwidth()==2
                        dur=w.getnframes()/w.getframerate()
                    return {"id":bid,"stage":stage,"jenis":jenis(bid),"teks":teks,
                            "berkas":f"{slug}/{bid}.wav","durasi_dtk":round(dur,3),
                            "kata":len(teks.split()),"percobaan":attempt,
                            "gain_db":gain,"sha256":sha256(final),"status":"ok","_idx":idx}
    if raw.exists(): raw.unlink()
    return {"id":bid,"stage":stage,"jenis":jenis(bid),"teks":teks,"berkas":None,
            "durasi_dtk":None,"kata":len(teks.split()),"percobaan":2,
            "status":"GAGAL","_idx":idx}

jobs=[]; idx=0
for slug,nama,lines in STAGES:
    for bid,teks in lines:
        jobs.append((slug,nama,idx,(bid,teks))); idx+=1

hasil=[]
with ThreadPoolExecutor(max_workers=3) as ex:
    futs={ex.submit(rekam,j):j for j in jobs}
    for n,f in enumerate(as_completed(futs),1):
        rec=f.result(); hasil.append(rec)
        if n%20==0 or rec["status"]!="ok":
            print(f"{n}/{len(jobs)} {rec['stage']} {rec['id']} {rec['status']}",flush=True)
hasil.sort(key=lambda r:r["_idx"])
for r in hasil: r.pop("_idx")

# ---------- gabungan per stage + mp3 ----------
agregat={}
for slug,nama,lines in STAGES:
    recs=[r for r in hasil if r["stage"]==nama]
    ok=[r for r in recs if r["status"]=="ok"]
    # jeda: 0,6 antar baris; 1,0 sebelum/sesudah kilasan & pengumum
    jeda=[]
    for a,b in zip(recs,recs[1:]):
        jeda.append(1.0 if "kilasan" in (a["jenis"],b["jenis"]) or
                    "pengumum" in (a["jenis"],b["jenis"]) else 0.6)
    gab_wav=OUT/f"{slug}.wav"; gab_mp3=OUT/f"{slug}.mp3"
    if len(ok)==len(recs):
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y"]
        for r in recs: cmd+=["-i",str(OUT/r["berkas"])]
        for j in jeda: cmd+=["-f","lavfi","-t",str(j),"-i","anullsrc=r=24000:cl=mono"]
        n=len(recs); parts=[]
        for i in range(n):
            parts.append(f"[{i}:a]")
            if i<n-1: parts.append(f"[{n+i}:a]")
        fc="".join(parts)+f"concat=n={2*n-1}:v=0:a=1[out]"
        cmd+=["-filter_complex",fc,"-map","[out]","-ar","24000","-ac","1",
              "-sample_fmt","s16",str(gab_wav)]
        r=subprocess.run(cmd,capture_output=True,text=True)
        assert r.returncode==0, r.stderr[-800:]
        r=subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",
            str(gab_wav),"-codec:a","libmp3lame","-b:a","96k",str(gab_mp3)],
            capture_output=True,text=True)
        assert r.returncode==0, r.stderr[-800:]
        with wave.open(str(gab_wav),"rb") as w:
            dur_gab=round(w.getnframes()/w.getframerate(),3)
    else:
        dur_gab=None
    agregat[nama]={"slug":slug,"jumlah_baris":len(recs),"sukses":len(ok),
        "gagal":[r["id"] for r in recs if r["status"]!="ok"],
        "kata":sum(r["kata"] for r in recs),
        "durasi_bicara_dtk":round(sum(r["durasi_dtk"] or 0 for r in recs),3),
        "jeda_total_dtk":round(sum(jeda),3),
        "durasi_gabungan_dtk":dur_gab,
        "berkas_gabungan_wav":f"{slug}.wav","berkas_gabungan_mp3":f"{slug}.mp3"}
    print(nama, agregat[nama], flush=True)

manifest={"tanggal":"2026-12-13","perintah_skipper":"Buat voice masing masing stage. Prolog, pre hingga post (17:14 WIB)",
 "suara":"Helio avocado_v2:MAI_03","speed":SPEED,"bahasa":"en",
 "format":"WAV 24 kHz mono 16-bit, peak -1,0 dBFS",
 "naskah":"naskah/naskah-1204-v3.7-stage.md",
 "agregat_per_stage":agregat,"baris":hasil}
(OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=1),encoding="utf-8")
print("manifest tertulis. Gagal:",[r["id"] for r in hasil if r["status"]!="ok"])
