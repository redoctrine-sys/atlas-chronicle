#!/usr/bin/env python3
"""Shot plan per baris pilot 1204 v3.19.2 dari manifest VO terukur + shot-plan-v3192-20261213.md.
Blok 7/8/10 rinci penuh (offset terkunci relatif awal blok); blok lain lengkap, offset fleksibel.
Jeda sesudah: 0,3-0,5 dalam pikiran, 0,9-1,3 sesudah pukulan (bukan 0,6 seragam);
antarblok/hening/senyap/tirai adalah sisipan terpisah dengan rincian_jeda."""
import json, re, hashlib, shutil
from pathlib import Path
BASE = Path.home() / "workspace/produksi-1204"
man = json.loads((BASE/"vo-v3192/manifest.json").read_text())
rows = man["baris"]

REG = {  # region, frame_km, kanvas_km
 "DUNIA": (None, None), "R1": ((1500,730),(2100,1181)), "R2": ((1500,730),(2100,1181)),
 "R3": ((2800,1363),(3920,2205)), "R4": ((2200,1071),(3080,1733)),
 "R5": ((3800,1850),(5320,2993)), "R6": ((4500,2191),(6300,3544)), "R7": ((600,292),(900,506))}
BLOK_REGION = {0:"DUNIA",1:"R3",2:"R6",3:"R3",4:"R4",5:"R5",6:"R3",7:"R1",8:"R7",9:"R4",10:"R1",
 11:"R7",12:"R3",13:"R5",14:"R6",15:"R6",16:"R2",17:"R6",18:"R5",19:"R2",20:"R1",21:"R1"}
BLOK_FRAME = {1:"R3 frame utara",3:"R3 frame utara",6:"R3 frame utara",12:"R3 frame selatan (pan dalam kanvas)"}
WARNA = {0:["latin"],1:["latin","ayyubid-redup"],2:["mongol","tatar-abu-coklat"],3:["latin","bizantium-redup"],
 4:["georgia","rum"],5:["ghurid","rajput"],6:["latin","bizantium"],7:["france","angevin"],
 8:["latin","bizantium"],9:["georgia","trebizond-redup"],10:["france","angevin"],
 11:["latin","bulgaria"],12:["ayyubid"],13:["ghurid","khwarezm"],14:["mongol","naiman-abu"],
 15:["song","jin"],16:["montfort","cathar-oker"],17:["mongol","jin"],18:["khwarezm"],
 19:["almohad","aragon"],20:["france","angevin"],21:["angevin-redup"]}
MUSIK = {"PROLOG":"tipis, satu nada ditahan","BABAK I":"tegang-tipis","BABAK II":"paling berat",
 "BABAK III":"berdenyut maju","BABAK IV":"makin kosong"}
# transisi masuk blok: (jenis, durasi kamera, vo_masuk_dtk, denyut_tujuan, kartu_kembali)
TRANS = {1:("jauh-dunia-ke-regional",2.4,1.2,True,None),2:("jauh",4.0,2.4,True,None),
 3:("jauh",4.0,2.4,True,"Crusade · Zara, winter 1202"),4:("tetangga",2.4,1.2,False,None),
 5:("jauh",4.0,2.4,True,None),6:("jauh",4.0,2.4,True,"Crusade · Zara → Constantinople, 1203"),
 7:("jauh",4.0,2.4,False,None),8:("tirai+inset R3→R7",1.6,1.2,False,"Crusade (di dalam tirai II)"),
 9:("jauh",4.0,2.4,False,"Georgia · last seen 1203"),10:("jauh",4.0,2.4,False,"England–France · Château Gaillard, winter 1203"),
 11:("jauh",4.0,2.4,True,None),12:("pan-selatan-dalam-kanvas-R3",1.6,1.2,False,"Egypt · the crusade's first target"),
 13:("jauh",4.0,2.4,False,"The Ghurids · last seen 1203"),14:("tetangga",2.4,1.2,True,"The steppe · last seen 1203"),
 15:("tirai+pan-dalam-kanvas-R6",1.6,1.2,True,None),16:("jauh",4.0,2.4,True,None),
 17:("jauh",4.0,2.4,False,"The steppe · kurultai, 1206"),18:("tetangga",2.4,1.2,True,"Khwarezm · Andkhud, 1204"),
 19:("tirai+pan-R2",1.6,1.2,False,None),20:("tetangga",2.4,1.2,False,"England–France · Normandy lost, 1204"),
 21:("jauh",4.0,2.4,False,None)}
# panel: (baris_mulai, baris_selesai, still, caption_nama, caption_tanggal, durasi_target_plan, ukuran, adegan_besar)
PANEL = [
 ("P05","P05","baru-03","The steppe","1200",8,"600x450",None),("P06","P06","baru-04","Tamar","1200",10,"600x450",None),
 ("P08","P09","baru-11","Constantinople","1200",10,"600x450",None),
 ("PF06","PF06","lama-s15","Venice","1201",8,"600x450",None),("PF07","PF08","baru-02","The contract","1201",10,"600x450",None),
 ("OB1","OB1","baru-01","Zara","1202",12,"area-peta",1),
 ("K1202·2","K1202·2","baru-03","Temujin","1202",8,"600x450",None),
 ("PF13","PF13","lama-s20","Alexios Angelos","1203",8,"600x450",None),
 ("T2","T2","baru-04","Tamar","c. 1203",10,"600x450",None),("T3","T3","baru-05","Basiani","c. 1203",8,"600x450",None),
 ("I2","I2","baru-07","Prithviraj Chauhan","1191",8,"600x450",None),("I2·2","I2·2","baru-06","Tarain","1192",8,"600x450",None),
 ("V040·2","V040·2","baru-08","Enrico Dandolo","July 1203",10,"600x450",None),("V040·3","V040·3","lama-s22","Alexios IV","1203",8,"600x450",None),
 ("K1199","K1199·2","lama-s24","John","1199",8,"600x450",None),("F2·2","F2·2","lama-fr1","France","1200",8,"600x450",None),
 ("V079","V080·3","baru-09","Château Gaillard","winter 1203",14,"area-peta",2),
 ("V093","V094","baru-11","Constantinople","12 Apr 1204",12,"area-peta",3),("V095","V095","baru-10","Mourtzouphlos","Apr 1204",8,"600x450",None),
 ("OB2","OB2·3","baru-12","Niketas Choniates","1204",14,"area-peta",4),("V099","V099","lama-s53","Baldwin of Flanders","May 1204",8,"600x450",None),
 ("T5","T6","baru-13","Trebizond","1204",10,"600x450",None),("T7","T7","baru-04-redup","Tamar","c. 1213",6,"600x450",None),
 ("V106","V106","lama-s39","Château Gaillard","Mar 1204",8,"600x450",None),("E1","E1","baru-14","Eleanor of Aquitaine","Apr 1204",8,"600x450",None),
 ("E2","E2·2","baru-15","John","1205",8,"600x450",None),
 ("V141","V141","baru-17","Baldwin","1205",10,"area-peta",5),("V187a·2","V187a·2","lama-boniface-v37v2","Boniface","Sep 1207",8,"600x450",None),
 ("KA4","KA4","baru-16","Kaloyan","Oct 1207",10,"600x450",None),
 ("V129a","V129a","lama-s08","al-Adil","1204",8,"600x450",None),
 ("V176","I3","lama-s92","Qutb al-Din Aibak","1206",8,"600x450",None),("I3·3","OB3","baru-18","Delhi","1206",14,"area-peta",6),
 ("V161","V162","baru-19","Jamukha","1205",12,"area-peta",7),("V168","V170","baru-20","Genghis Khan","1206",12,"area-peta",8),
 ("C2","C2","baru-21","Han Tuozhou","1206",10,"600x450",None),("C2a","C2a","lama-s3-v38","The Huai","1206",8,"600x450",None),
 ("V206","OB5","baru-22","Béziers","July 1209",14,"area-peta",9),("V210","V210","lama-legatus-v37v2","Arnaud Amaury","1209",8,"600x450",None),
 ("V204a","V204a","lama-utusan-jin-v37v2","Jin envoy","1210",8,"600x450",None),("ZH2","ZH2","baru-23","Zhongdu","1215",10,"600x450",None),
 ("KW9","KW9","baru-24","Otrar","1218",8,"600x450",None),
 ("A2","A2","baru-25","Las Navas de Tolosa","July 1212",10,"600x450",None),("A4","A4","baru-26","Peter of Aragon","Sep 1213",12,"area-peta",10),
 ("E3·2","E3·3","baru-28","England","1208",12,"area-peta",11),("E5","E5","baru-15-crop","John","1213",8,"600x450",None),
 ("F4·3","F4·3","baru-27","Bouvines","July 1214",10,"600x450",None),("E6·2","E6·2","baru-29","Magna Carta","June 1215",14,"area-peta",12),
 ("AY3","AY3","baru-30","al-Kamil","1219",8,"600x450",None)]
STILL_BARU = {1:"warga Zara (adegan besar 1)",2:"kontrak Venesia/armada galai",3:"Tatar dibuat ulang (ger, panji ekor kuda)",
 4:"Tamar di takhta dari belakang",5:"Basiani",6:"Tarain",7:"Prithviraj dari belakang/jauh",8:"Dandolo di haluan dari belakang",
 9:"useless mouths (still kunci gaya)",10:"Mourtzouphlos lari malam dari belakang",11:"serangan tembok Konstantinopel",
 12:"pengungsi Choniates",13:"Trebizond dari laut",14:"Eleanor wafat dari belakang/jauh",15:"John memungut pajak",
 16:"Kaloyan depan Thessalonica dari belakang",17:"Baldwin ditawan",18:"masjid Delhi kolom kuil",19:"Jamukha",
 20:"kurultai",21:"Han Tuozhou dari belakang",22:"Béziers",23:"Zhongdu dilihat utusan",24:"karavan Otrar",
 25:"Las Navas",26:"Peter gugur Muret",27:"Bouvines",28:"jenazah dibawa ke parit (Inggris)",29:"Magna Carta Runnymede",
 30:"al-Kamil menawarkan Yerusalem"}
# sisipan sesudah baris: (jenis, durasi, keterangan)
SISIPAN = {
 "P09":[("napas",2.5,"peta gelap melebar")],
 "P12":[("tirai",5.0,"TIRAI I 1198–1203 · DEBTS AND CRACKED THRONES, rel penuh")],
 "PF11·2":[("peta-senyap-1",12.0,"armada Venesia→Zara, Zara beralih warna, salib pin menyala")],
 "V073":[("peta-senyap-3",12.0,"Kereit pecah rambat 2 langkah")],
 "I2b·2":[("peta-senyap-4",12.0,"pin Delhi→Kannauj→Varanasi berurutan, rambatan bercerita")],
 "V065·2":[("peta-senyap-2",12.0,"armada Zara→Konstantinopel memutari Yunani (sebelum V040; transisi R5→R3 mendahului)")],
 "V080·3":[("hening-besar-1",4.0,"tanpa musik/VO sesudah useless mouths"),
            ("tirai",5.0,"TIRAI II 1204–1206 · THE MAP BREAKS, rel penuh")],
 "Y1":[("hening-besar-2",4.0,"tanpa musik/VO sebelum adegan besar 4")],
 "V100":[("peta-senyap-6",12.0,"Bizantium pecah: mundur inset R7→R3, Nicaea/Trebizond/Epirus/Latin")],
 "E1·2":[("senyap-singkat-falaise-caen",3.0,"rambat langkah 2 Falaise/Caen (Mei 1204) sebelum V107; bukan momen senyap 12 dtk")],
 "KA3":[("peta-senyap-7",12.0,"Thrace Latin→Bulgaria 3 langkah di R7")],
 "V117":[("peta-senyap-8",12.0,"Khurasan sebagian →Khwarezm, Ghor retak, India ganti label Aibak")],
 "V166":[("peta-senyap-9",12.0,"Tatar+Kereit+Naiman →arang-emas Mongol 3 langkah")],
 "NB3":[("hening-besar-3",4.0,"tanpa musik/VO sesudah kurultai"),
        ("tirai",5.0,"TIRAI III 1207–1211 · WARS COME HOME, rel penuh")],
 "OB5":[("hening-besar-4",4.0,"tanpa musik/VO sesudah Béziers, sebelum V208")],
 "OB5·2":[("peta-senyap-12",12.0,"kota selatan menyerah oker→biru Montfort 4 langkah")],
 "X3":[("peta-senyap-10",12.0,"Xia→Zhongdu (dua tahap panah, jeda vassal V204)")],
 "KW1·2":[("peta-senyap-11",12.0,"Khwarezm membesar: Herat/Ghazni + Talas/Transoxiana")],
 "KW9":[("tirai",5.0,"TIRAI IV 1212–1215 · LAW ANSWERS KINGS, rel penuh; tahun mundur 1218→1212 berputar")],
 "A4":[("hening-besar-5",4.0,"tanpa musik/VO sesudah Peter gugur, sebelum A5")],
 "E6·2":[("napas-panjang",3.0,"seolah film selesai")],
 "AY3·2":[("hening-penutup",2.0,"hanya pin Yerusalem menyala"),
          ("layar-judul",4.0,"THE WORLD WHEN CONSTANTINOPLE FELL, 1198–1215"),
          ("layar-akhir",17.5,"peta+musik+NEXT: BAGHDAD, 1258+kredit ringkas (15–20 dtk, taksiran tengah)")]}
KARTU_NAMA = {"PF02":("Innocent III","segel kepausan"),"PF07":("Enrico Dandolo","haluan galai"),
 "K1202·2":("Temujin","busur"),"G1·2":("Muhammad of Ghor","helm perang"),
 "K1199·2":("John","kantong pajak"),"F1·2":("Philip of France","menara kastel"),
 "V129a":("al-Adil","gerbang benteng Kairo"),"KW0·2":("Muhammad of Khwarezm","mahkota")}
BUKU_UTANG = {"PF08":"85,000 MARKS","PF09b·2":"MORE THAN HALF PAID. THE REST OWED.","PF14":"OFFERED: 200,000",
 "V041":"ABOUT HALF RAISED","V097a":"VENICE: PAID (sobekan robek/hilang)"}
LONCENG = {"PF02":"penuh","V196":"penuh","IN2":"penuh","F2·2":"terpotong","E3·2":"terpotong"}
KUTIPAN = {"V210":("Kill them all. God will know his own.","attributed, written later"),
 "MC3":("shameful, unjust, void forever","surat kepausan")}
# pukulan: jeda 0,9-1,3 (nama/jatuh/mati/vonis/penutup pikiran)
PUKULAN = set("""P09 P12 PF11·2 NB1 K1202·2 V074 PF17 T2 T3a I1·3 I2·3 V065·2 V041 NB2 V080·3
V042·2 V094 V096 Y1 OB2·3 V098 BY1 T7·2 V108 OB4 V141 V144 KA3 KA4 AY1 AY2 V117 V151 V174
V176 OB3 V113 V162 V170 NB3 C1a·2 V187 V188 C3·2 V197 V207 OB5 V211 IN1 X1 V204 ZH1 ZH2 KW9
AL2 A4 A5 E3·3 E5·3 E6·1 E6·2 MC1 MC3 IN2 AY3·2 F3·3""".split())

# rute/pin/rambat per baris: dict id -> {rute:[],pin:[],rambat:[],catatan:}
def R(dari,ke,jenis,px=None,wp=None,warna=None,cat=""):
    return {"dari":dari,"ke":ke,"jenis":jenis,"px_jalur":px,"waypoint":wp,"warna_pihak":warna,
            "ambang_180":(px is not None and px>=180),"catatan":cat}
def PIN(nama,keadaan,cat=""): return {"nama":nama,"keadaan":keadaan,"catatan":cat}
def RAM(langkah,wilayah,dari,ke,kota,dur,sumber,mask=None):
    return {"langkah":langkah,"wilayah":wilayah,"mask":mask,"dari_warna":dari,"ke_warna":ke,
            "mulai_dari_kota":kota,"durasi_dtk":dur,"sumber_urutan":sumber,"muka_skematis":True}
EV = {
 "P12":{"pin":[PIN("Jerusalem","menyala-pertama","ditahan; ◆ denyut Roma sebelum blok 1")]},
 "PF02":{"pin":[PIN("Jerusalem","menyala-lalu-redup"),PIN("Rome","menyala","kartu Innocent+lonceng")]},
 "PF03":{"pin":[PIN("Egypt","label+border saja","sebutan sambil lalu; al-Adil tanpa kartu/panel")]},
 "PF04":{"rute":[R("Écry","Venice","utusan-putus",411,warna="latin")]},
 "PF05·2":{"rambat":[RAM(1,"Ayyubid Egypt/Syria","ayyubid","ayyubid-dua-nada","—",1.5,"retakan, bukan penaklukan")]},
 "PF11·2":{"rute":[R("Venice","Zara","titik-bergerak",123,warna="latin",cat="<180px: tanpa panah")],
           "rambat":[RAM(1,"Zara","netral-kertas","latin","Zara",1.5,"Nov 1202")]},
 "NB1":{"pin":[PIN("Jerusalem","menyala-2dtk")]},
 "K1202·2":{"rute":[R("Temujin","Tatars","pin-denyut",137,warna="mongol",cat="+cakram pasukan pendek; panah dilarang")],
            "rambat":[RAM(1,"Tatar lands","tatar-abu-coklat","mongol","—",1.5,"1202")]},
 "V073":{"rute":[R("Temujin","Kereit","pin-denyut",102,warna="mongol",cat="+cakram pendek; senyap 3 sesudahnya")]},
 "V074":{"pin":[PIN("Toghrul","padam")]},
 "PF12":{"rute":[R("Alexios (envoy)","Zara","utusan-putus",503,warna="bizantium")]},
 "PF17":{"rute":[R("Zara","Constantinople","utusan-putus",None,wp=["Zara","Corfu","Methoni","Euboea","Dardanelles","Constantinople"],warna="latin",cat="garis rencana berhenti di tengah laut; waypoint laut blok 6")]},
 "T3":{"rute":[R("Rum","Basiani","darat-penuh",233,warna="rum",cat="lalu ditarik mundur: serangan gagal")]},
 "T3a":{"pin":[PIN("Ani","menyala","sudah diambil sebelum Basiani"),PIN("Kars","menyala-samar","would follow; bukan panah")],
        "rambat":[RAM(1,"Georgia→Ani","rum-redup","georgia","Ani",1.5,"s.d. 1203")]},
 "I2":{"rute":[R("Ghor/Ghazni","Tarain","darat-penuh",304,warna="ghurid",cat="tiga ketuk Tarain 1191: Ghurid pecah, panah mundur")]},
 "I2·2":{"catatan":"tiga ketuk Tarain 1192 menang, peta sama"},
 "I2b":{"pin":[PIN("Chandawar","menyala"),PIN("Kannauj","menyala"),PIN("Varanasi","menyala")]},
 "I2b·2":{"rambat":[RAM(1,"Delhi","rajput","ghurid","Delhi",2.0,"1192"),RAM(2,"Kannauj","rajput","ghurid","Kannauj",2.0,"1194"),
                     RAM(3,"Varanasi","rajput","ghurid","Varanasi",2.0,"sesudah Kannauj")]},
 "V065·2":{"rute":[R("Zara","Constantinople","laut-putus",808,wp=["Zara","Corfu","Methoni","Euboea","Dardanelles","Constantinople"],warna="latin",cat="senyap 2: titik armada mengikuti poliline, kamera mengikuti ujung")]},
 "V040":{"pin":[PIN("Blachernae","denyut","<180px tanpa panah"),PIN("Constantinople","membesar")]},
 "V041":{"pin":[PIN("Galata camp","titik-latin","bukan wilayah")]},
 "T5":{"rute":[R("Georgia","Trebizond","darat-penuh",349,warna="georgia",cat="sepanjang pantai")],
       "rambat":[RAM(1,"Trebizond","bizantium","trebizond-ungu","Trebizond",1.5,"1204")]},
 "T7·2":{"pin":[PIN("Trebizond","menyala-ditahan","tahun berputar 1213→1461→kembali 1204")]},
 "KA1·2":{"pin":[PIN("Bulgaria","menyala","Kaloyan di utara")]},
 "V137a":{"rute":[R("Constantinople","Adrianople","darat-penuh",459,warna="latin")]},
 "V138":{"catatan":"tiga ketuk Adrianople 5 dtk schematic: Latin mendekat→bertemu→pecah"},
 "KA3":{"rambat":[RAM(1,"Thrace","latin","bulgaria","Adrianople",2.0,"1205"),RAM(2,"Thrace","latin","bulgaria","—",2.0,"tabel langkah bersumber wajib"),
                   RAM(3,"Thrace","latin","bulgaria","—",2.0,"Nicaea menguat di seberang Selat")]},
 "V187a":{"pin":[PIN("Boniface","denyut")]},
 "KA4":{"rute":[R("Kaloyan","Thessalonica","pin-denyut",160,warna="bulgaria",cat="R7→R3; cakram berhenti sebelum kota saat Kaloyan wafat; tanpa panah")]},
 "V129a·2":{"rute":[R("Egypt","Acre","utusan-putus",229,warna="ayyubid",cat="gencatan Sep 1204; garis berhenti")],
            "pin":[PIN("Jerusalem","menyala-samar","di ujung garis, tidak dicapai")]},
 "V115":{"rute":[R("Ghurids","Andkhud","darat-penuh",None,warna="ghurid",cat="px terukur builder wajib ≥180 atau turun pin")]},
 "V116":{"catatan":"tiga ketuk Andkhud 6 dtk schematic: Khwarezm barat + Qara Khitai timur, Ghurid pecah"},
 "V117":{"rambat":[RAM(1,"Khurasan (most)","ghurid","khwarezm","Andkhud",2.0,"1204; Herat tetap umber s.d. blok 18")]},
 "V174·2":{"rute":[R("India","Damyak","titik-bergerak",None,warna="ghurid")],"pin":[PIN("Damyak","padam","15 Mar 1206")]},
 "V111":{"rute":[R("Temujin","Naiman/Chakirmaut","pin-denyut",None,warna="mongol",cat="di bawah ambang; cakram pendek")]},
 "V113":{"pin":[PIN("Kuchlug","lari-barat","titik putus-putus ke Qara Khitai, ditahan di tepi barat")]},
 "V160":{"rute":[R("Jamukha","Temujin","titik-bergerak",None,warna="mongol")]},
 "V166":{"rambat":[RAM(1,"Tatars","abu-coklat","mongol","—",2.0,"nama disebut"),RAM(2,"Kereit","abu-coklat","mongol","—",2.0,"nama disebut"),
                    RAM(3,"Naiman","abu-coklat","mongol","—",2.0,"nama disebut")]},
 "C1·3":{"rute":[R("Hangzhou (Song)","Zhongdu (Jin)","utusan-putus",313,warna="song",cat="upeti")]},
 "V186·2":{"rute":[R("Song","Jin border","pin-denyut",171,warna="song",cat="cakram berhenti di lumpur, ditarik mundur")]},
 "C2a":{"pin":[PIN("Sichuan/Wu Xi","beralih-oker-jin","satu pin, bukan wash")]},
 "V188·2":{"rute":[R("Song court","Jin (north)","titik-bergerak",None,warna="song",cat="tanpa gambar kepala")]},
 "V193":{"pin":[PIN("Rhône","padam","legatus dibunuh")]},
 "A1":{"rute":[R("Paris (Montfort)","Toulouse","darat-penuh",504,warna="montfort",cat="kamera mengikuti ujung")]},
 "V206":{"pin":[PIN("Béziers","denyut","pendekatan <211km")]},
 "OB5·2":{"rambat":[RAM(1,"Béziers","cathar-oker","montfort","Béziers",2.0,"July 1209"),RAM(2,"Narbonne","cathar-oker","montfort","Narbonne",2.0,"menyerah"),
                     RAM(3,"southern towns","cathar-oker","montfort","—",2.0,"hanya kota bersumber menyerah"),
                     RAM(4,"the south","cathar-oker","montfort","—",2.0,"wash serentak terakhir")]},
 "IN1":{"pin":[PIN("Jerusalem","menyala-3dtk")]},
 "V199":{"rute":[R("Onon","Western Xia","darat-penuh",398,warna="mongol",cat="tahap 1 senyap 10")]},
 "V200":{"pin":[PIN("Zhongxingfu","denyut","garis sungai meluap ke kamp sendiri")]},
 "V204":{"rambat":[RAM(1,"Western Xia","tangut-abu","mongol-vassal-transparan","Zhongxingfu",2.0,"1210 vassal")],
         "rute":[R("Western Xia","Onon","utusan-putus",398,warna="tangut",cat="upeti balik")]},
 "X3":{"rute":[R("Xia/steppe","Zhongdu","darat-penuh",313,warna="mongol",cat="tahap 2; senyap 10 sesudah baris ini")]},
 "ZH1":{"pin":[PIN("Zhongdu","jatuh"),PIN("Kaifeng","menyala","kaisar lari")],
        "rambat":[RAM(1,"Jin north","jin","mongol","Zhongdu",2.0,"1215; Jin selatan tetap oker")]},
 "KW1a":{"rambat":[RAM(1,"Herat","ghurid-sisa","khwarezm","Herat",2.0,"sesudah 1206"),RAM(2,"Ghur","ghurid-sisa","khwarezm","Ghur",2.0,"tabel langkah"),
                    RAM(3,"Ghazni","ghurid-sisa","khwarezm","Ghazni",2.0,"in time")]},
 "KW1·2":{"rute":[R("Khwarezm","Talas/Transoxiana","darat-penuh",None,warna="khwarezm",cat=">534km; px builder; senyap 11 sesudahnya")],
          "rambat":[RAM(1,"Transoxiana","qara-khitai-abu","khwarezm","Talas",2.0,"1210"),RAM(2,"Transoxiana","qara-khitai-abu","khwarezm","—",2.0,"tabel langkah")]},
 "KW1c":{"pin":[PIN("Samarkand","beralih-dua-kali","memberontak 1212 lalu direbut")]},
 "KW2":{"pin":[PIN("Kuchlug","menyala-lagi","di timur, lari barat berhenti")]},
 "KW2·2":{"pin":[PIN("Kuchlug","padam","Mongol datang 1218")],
          "rute":[R("Mongols (east)","Khwarezm border","titik-bergerak",None,warna="mongol",cat="berhenti di perbatasan; belum menyerang")]},
 "KW9":{"rute":[R("caravan","Otrar","titik-bergerak",None,warna="mongol",cat="berhenti, pin padam")],"pin":[PIN("Otrar","padam")]},
 "A2":{"catatan":"tiga cakram Kristen bertemu Almohad, Almohad pecah 4 dtk (bukan tiga ketuk)"},
 "AL2":{"rambat":[RAM(1,"Almohad Spain","almohad","almohad-menipis","Las Navas",2.0,"wash menipis"),RAM(2,"Almohad Spain","almohad-menipis","almohad-retak","—",2.0,"bukan beralih ke Kristen")]},
 "A3":{"rute":[R("Aragon (Peter)","Muret","darat-penuh",256,warna="aragon",cat="melintasi Pirenia; berhenti di Muret A4")]},
 "A5":{"rambat":[RAM(1,"southern France","cathar-oker","montfort-samar","Muret",1.5,"lanjutan blok 16")]},
 "E3":{"pin":[PIN("England churches","padam-berurutan")]},
 "E5·2":{"rambat":[RAM(1,"England","angevin","angevin-transparan","London",1.5,"diserahkan ke paus; segel Innocent kecil di London")]},
 "F4·2":{"catatan":"tiga ketuk Bouvines disiapkan: tekanan utara + selatan"},
 "F4·3":{"catatan":"tiga ketuk Bouvines 6 dtk schematic: kedua tekanan gagal, cakram pecah/mundur",
         "rute":[R("Bouvines","Paris","titik-bergerak",None,warna="france",cat="tawanan putus-putus")]},
 "E6":{"rute":[R("John (south)","La Roche-aux-Moines","darat-penuh",342,warna="angevin",cat="lalu ditarik mundur")]},
 "E6·1":{"catatan":"mask Normandia tetap biru ditahan, tidak dianimasikan ulang (still French)"},
 "MC3":{"rute":[R("Rome","London","titik-bergerak",None,warna="latin",cat="surat kepausan; kartu kutipan, subtitle sembunyi")]},
 "MC4":{"rute":[R("Louis of France","England","titik-bergerak",None,warna="france",cat="rencana berhenti di Channel")]},
 "IN2":{"pin":[PIN("Rome","menyala","lonceng penuh terakhir")]},
 "AY3":{"pin":[PIN("Jerusalem","menyala-penuh","tawaran al-Kamil")],
        "rute":[R("Egypt","crusader camp","titik-bergerak",None,warna="ayyubid")]},
 "AY3·2":{"pin":[PIN("Jerusalem","menyala-ditahan","hening penutup; tetap menyala")]},
}
# --- blok 7/8/10 rinci penuh: id -> (label_kota, label_wilayah, kamera, catatan_visual, sfx) ---
RINCI = {
 # BLOK 7 R1
 "K1199":(["Richard's lands"],["ENGLAND","NORMANDY"],"masuk jauh R1, tahan Inggris–Normandia; tahun mundur 1203→1199 berputar 0,8dtk selesai sebelum '1199'",
   "mask Normandia merah Angevin utuh, Prancis biru di timur; panel s24 masuk slap (panel pertama blok)","whoosh-zoom+slap-panel"),
 "K1199·2":(["England"],["ENGLAND"],"pan kecil ke Inggris","kartu nama John kantong pajak 3dtk; panel s24 masih tampil; label satu nama John di caption saja","kertas-kartu"),
 "F1·2":(["Paris"],["FRANCE"],"pan Channel ke Paris","kartu nama Philip menara kastel 3dtk; biru royal pertama kuat","kertas-kartu"),
 "F1·3":(["Paris","Orléans"],["FRANCE","ANGEVIN"],"mundur secukupnya: patch Paris vs wilayah John","dua warna kuat pertama: biru vs merah anggur, label tidak bersentuhan; Brittany arsir vasal/sengketa","wash-sapu-pelan"),
 "F2":(["Paris"],["FRANCE"],"tahan Prancis","pin gereja Paris meredup; tanpa panel","—"),
 "F2·2":(["France"],["FRANCE"],"tahan; panel fr1 kiri, Prancis kanan","panel fr1 (Prancis saja) caption France·1200; lonceng terpotong; pin gereja padam berurutan","lonceng-terpotong+slap-panel"),
 "V045·2":(["Normandy","Anjou"],["NORMANDY","ANJOU"],"pan ke mask Normandia+Anjou solid","John vasal: garis vasal samar Paris→Normandia; Anjou solid label ANJOU","—"),
 "V046":(["Angoulême"],["ANGEVIN"],"pan selatan ke Angoulême label+pin saja","pin Angoulême menyala; tanpa panah","pin-titik"),
 "V046·2":(["Paris"],["FRANCE"],"kembali Paris","pin utusan/summons Paris denyut; mask Normandia retak garis di tepi (forfeit), warna belum berubah","kertas"),
 "V051":(["Mirebeau","Rouen"],["ANGEVIN"],"ikuti rute Mirebeau→Rouen","panah darat penuh 299px Mirebeau→Rouen; Arthur pin bergerak","gesekan-kertas"),
 "V052":(["Rouen"],["NORMANDY"],"tahan Rouen, label Rouen saja kuat","Arthur pin padam di Rouen; tanpa gambar kekerasan; label Gaillard/Paris tidak kuat","pin-padam"),
 "NB2":([],["NORMANDY"],"mundur: mask Normandia utuh merah","jeda pukulan; retakan pin Gaillard samar di tepi timur mask","—"),
 "V076":(["Château Gaillard"],["NORMANDY"],"geser Normandia ke kanan frame","pin Gaillard denyut saja (Paris→Gaillard 77px <180, panah dilarang); pengepungan mulai","pin-denyut"),
 "V077":(["Château Gaillard","Rouen"],["NORMANDY"],"tahan Gaillard kanan, Seine terlihat","label Gaillard kuat, Rouen pin saja (tidak bertumpuk); garis Seine biru pucat","—"),
 "V078":(["Château Gaillard"],["NORMANDY"],"zoom sangat pelan ke pin Gaillard (satu-satunya zoom blok)","cincin pengepungan menutup pin; musim panas akhir","—"),
 "V079":(["Château Gaillard"],[],"adegan besar tumbuh dari pin Gaillard mengisi area peta","still baru #9 useless mouths setinggi mata; caption Château Gaillard·winter 1203; musik mulai berhenti","slap-besar"),
 "V080":([],[],"tahan adegan besar, Ken Burns pelan","still #9 lanjut; subtitle saja yang bergerak","—"),
 "V080·2":([],[],"tahan adegan besar, gelap perlahan di tepi","still #9 lanjut","—"),
 "V080·3":([],[],"tahan, menggelap ke akhir","musik berhenti sebelum baris selesai; lalu hening besar 1 + tirai II","hening"),
 # BLOK 8 R7→R3
 "V042":(["Constantinople"],["BYZANTIUM"],"tirai→R3 utara pan lalu zoom inset R3→R7 crossfade 10 frame","kartu kembali di dalam tirai; tahun 1204; pin Konstantinopel membesar; Alexios pin padam 8 Feb","zoom-inset"),
 "V042·2":(["Constantinople"],[],"tahan R7 kota","nama Mourtzouphlos label satu nama; tanpa panel","pin-titik"),
 "V043":(["Constantinople"],["LATIN","BYZANTIUM"],"mundur R7: kamp Latin seberang Galata vs kota ungu","dua warna kuat; titik kapal Latin menempel sisi Galata","—"),
 "V044":(["Constantinople"],[],"tahan R7","garis bagi treaty samar di atas peta (skematis); buku utang belum berubah","kertas"),
 "V091":(["Constantinople"],[],"tahan tembok laut R7","titik kapal mendekat lalu ditarik mundur (9 Apr gagal), tanpa panah","air-pelan"),
 "V092":(["Constantinople"],[],"tahan; pin Roma samar tepi frame","segel Innocent kecil redup (larangan) vs pin imam kamp menyala","—"),
 "V093":(["Constantinople"],[],"adegan besar tumbuh dari pin tembok","still baru #11 serangan tembok; angin utara: titik kapal menempel tembok sebelum still penuh","slap-besar+angin"),
 "V094":([],[],"tahan adegan besar","still #11 lanjut; Blachernae disebut subtitle saja","—"),
 "V095":(["Constantinople"],[],"kembali peta R7; panel #10 kiri","panel Mourtzouphlos lari malam caption Apr 1204; pin kaisar lari keluar kota padam","slap-panel"),
 "V096":(["Constantinople"],["LATIN"],"tahan kota ±11px R7","satu langkah warna kota→terakota Latin 1,5dtk + pin asap; kuartal demi kuartal dibatalkan","wash-sapu+api-jauh"),
 "Y1":(["Constantinople"],[],"tahan kota terakota, semua gerak berhenti","pukulan; lalu hening besar 2, musik sudah berhenti","hening"),
 "OB2":(["Constantinople","Nicaea"],[],"adegan besar tumbuh dari pin kota","still baru #12 pengungsi Choniates; titik pengungsi belum di atas still","slap-besar"),
 "OB2·2":([],[],"tahan adegan besar","still #12 lanjut","—"),
 "OB2·3":([],[],"tahan adegan besar, nama penutup","caption Niketas Choniates·1204 sudah tampil sejak OB2; jeda pukulan","—"),
 "V097a":(["Constantinople"],["LATIN"],"kembali R7; titik pengungsi 5-7 bergerak ke Nicaea 192px di latar","buku utang VENICE: PAID sobekan robek; titik pengungsi bukan panah","kertas-robek"),
 "V098":(["Jerusalem"],[],"mundur inset awal; pin Yerusalem menyala 3dtk di tepi","pin Yerusalem menyala lalu redup; kota tetap terakota","pin-titik"),
 "V099":(["Constantinople"],["LATIN"],"panel s53 kiri, kota kanan","panel Baldwin caption May 1204; mahkota pin di kota","slap-panel"),
 "V100":(["Nicaea"],["NICAEA","LATIN"],"mundur inset R7→R3 selama senyap 6","Bizantium pecah 3 langkah: Nicaea ungu gelap menyala, Trebizond/Epirus samar; akhir frame R3","wash-sapu"),
 "V150":(["Nicaea"],["NICAEA"],"tahan R3, pan ke Nicaea","label Nicaea saja kuat; Theodore Laskaris satu nama","pin-titik"),
 "BY1":(["Constantinople","Nicaea"],[],"mundur R3: kota terakota vs Nicaea ungu","dua titik pewaris; jeda pukulan sebelum blok 9","—"),
 # BLOK 10 R1 mask Normandia
 "V106":(["Château Gaillard"],["NORMANDY"],"masuk jauh R1; kanvas digeser Normandia kanan panel (tepi barat x≈780, Gaillard x≈989)","panel s39 kiri 600x450 caption Mar 1204; rambat langkah1 Gaillard merah→biru mulai dari pin Gaillard sinkron kata 'fallen in March'","slap-panel+wash-sapu"),
 "E1":(["Poitou"],[],"pan selatan dalam kanvas R1; panel #14 kiri","panel Eleanor caption Apr 1204; Normandia biru sebagian ditahan di utara frame","slap-panel"),
 "E1·2":(["Poitou","Anjou"],["ANJOU"],"tahan selatan","Poitou opacity sedang memudar; Anjou samar mulai lepas di luar mask; lalu senyap singkat Falaise/Caen","wash-sapu-pelan"),
 "V107":(["Rouen"],["NORMANDY"],"kembali Normandia kanan frame","rambat langkah3 Rouen sinkron 'Rouen surrendered'; label Rouen saja kuat","wash-sapu"),
 "V108":([],["NORMANDY","FRANCE"],"mundur: mask Normandia penuh + Channel","rambat langkah4 biru penuh sinkron 'French again'; label NORMANDY keadaan biru; Brittany arsir tetap","wash-sapu"),
 "F3":(["Normandy"],[],"tahan mask biru","tanpa animasi ulang; pin kota jatuh menyala berurutan samar","pin-titik"),
 "F3·2":(["Paris","Normandy"],["FRANCE"],"pan Paris→Normandia","kilas balik skematis: summons/forfeit pin berurutan, warna tidak mundur","kertas"),
 "F3·3":(["Paris"],["FRANCE"],"mundur patch Paris membesar samar","biru Prancis meluas visual di luar mask (samar, bukan rambat bersumber baru)","wash-sapu-pelan"),
 "V149b":(["Portsmouth"],[],"pan ke Portsmouth/Channel","titik armada berkumpul Portsmouth; baron pin Inggris tidak bergerak","air-pelan"),
 "V149b·2":([],[],"tahan Channel","titik armada bergerak ±171px berhenti lalu balik (gagal, tanpa panah)","air-pelan"),
 "E2":(["England"],["ENGLAND"],"pan Inggris; panel #15 kiri","panel pajak John caption 1205; kantong pajak benda kecil","slap-panel+kertas"),
 "E2·2":(["England"],[],"tahan panel #15","tanda pajak pin menyala berurutan di Inggris; panel masih tampil","pin-titik"),
 "E2·3":(["England","Normandy"],[],"mundur Channel dua sisi","biru Normandia vs merah Inggris; tagihan visual kantong di Inggris","—"),
 "OB4":(["England"],[],"pan turun Inggris","pin kota/ksatria/penyewa menyala berurutan ke bawah; jeda pukulan","pin-titik"),
}
EV.update({
 "V051":{"rute":[R("Mirebeau","Rouen","darat-penuh",299,warna="angevin")]},
 "V052":{"pin":[PIN("Arthur","padam","di Rouen")]},
 "V076":{"rute":[R("Paris","Château Gaillard","pin-denyut",77,warna="france",cat="<180px")]},
 "V091":{"rute":[R("fleet","Constantinople sea walls","titik-bergerak",None,warna="latin",cat="mendekat lalu mundur: gagal")]},
 "V093":{"pin":[PIN("sea walls","denyut","kapal menempel tembok")]},
 "V095":{"pin":[PIN("Mourtzouphlos","lari-keluar-kota")]},
 "V096":{"rambat":[RAM(1,"Constantinople (city)","bizantium","latin","Constantinople",1.5,"13 Apr 1204, tiga hari")],
         "pin":[PIN("Constantinople","asap")]},
 "OB2":{"rute":[R("Constantinople","Nicaea","titik-bergerak",192,warna="bizantium",cat="5-7 titik pengungsi; terlihat sesudah adegan besar, bukan di atas still")]},
 "V097a":{"pin":[PIN("Jerusalem","redup")]},
 "V098":{"pin":[PIN("Jerusalem","menyala-3dtk")]},
 "V100":{"rambat":[RAM(1,"Nicaea","bizantium","nicaea-ungu-gelap","Nicaea",2.0,"1204"),RAM(2,"Trebizond/Epirus","bizantium","bizantium-samar","—",2.0,"1204"),
                    RAM(3,"Constantinople/Thrace","bizantium","latin","Constantinople",2.0,"1204")]},
 "V106":{"rambat":[RAM(1,"Normandy","angevin","france","Château Gaillard",2.0,"6 Mar 1204 (Norgate)",mask="normandy-1204")]},
 "E1·2":{"rambat":[RAM(2,"Normandy","angevin","france","Falaise/Caen",2.0,"Mei 1204 (History Today)",mask="normandy-1204")]},
 "V107":{"rambat":[RAM(3,"Normandy","angevin","france","Rouen",2.0,"24 Jun 1204",mask="normandy-1204")]},
 "V108":{"rambat":[RAM(4,"Normandy","angevin","france","— (biru penuh)",1.5,"Jun 1204",mask="normandy-1204")]},
 "V149b·2":{"rute":[R("Portsmouth","Normandy coast","titik-bergerak",171,warna="angevin",cat="berhenti lalu balik; <180 tanpa panah")]},
})
PLACES = ["Constantinople","Jerusalem","Egypt","Venice","Zara","Rome","Paris","Normandy","England","France",
 "Delhi","Georgia","Trebizond","Nicaea","Bulgaria","Thrace","Adrianople","Thessalonica","Khurasan","India",
 "China","Song","Jin","Béziers","Toulouse","Khwarezm","Samarkand","Otrar","Aragon","Muret","Bouvines",
 "Rouen","Anjou","Poitou","London","Canterbury","Zhongdu","Xia","steppe","Caucasus","Herat","Ghazni","Lahore"]

def blok_nomor(b):
    if b == "PROLOG": return 0
    return int(re.match(r"Blok (\d+)", b).group(1))
def cues(teks, dur):
    # pecah kalimat/klausa; cue maks 2 baris x42 kar, 1-7 dtk, <=20 kar/dtk
    parts = re.split(r"(?<=[.;:])\s+", teks)
    chunks = []
    for p in parts:
        while len(p) > 84:
            cut = p.rfind(", ", 0, 84)
            if cut < 30: cut = p.rfind(" ", 0, 84)
            chunks.append(p[:cut+1].strip()); p = p[cut+1:].strip()
        if p: chunks.append(p)
    total = sum(len(c) for c in chunks) or 1
    out, t = [], 0.0
    for c in chunks:
        d = max(1.0, dur * len(c) / total)
        # bungkus 42 kar/baris maks 2 baris
        lines, cur = [], ""
        for w in c.split():
            if len(cur) + len(w) + 1 > 42 and cur: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        if cur: lines.append(cur)
        out.append({"teks": c, "baris": lines[:2], "mulai_relatif_dtk": round(t,2),
                    "durasi_dtk": round(min(d,7.0),2)})
        t += d
    return out

idx = {r["id"]: i for i, r in enumerate(rows)}
panel_by_start, panel_aktif = {}, {}
for n,(a,b,still,cn,cd,target,ukuran,big) in enumerate(PANEL,1):
    pid = f"PN{n:02d}"
    panel_by_start[a] = {"panel_id":pid,"still":still,"caption_nama":cn,"caption_tanggal":cd,
        "caption_teks": cn + (f" · {cd}" if cd else ""),"durasi_target_plan_dtk":target,
        "ukuran":ukuran,"adegan_besar":big,"baris_mulai":a,"baris_selesai":b,
        "slap": False,"duplikat_subtitle": False}
    for i in range(idx[a], idx[b]+1): panel_aktif[rows[i]["id"]] = pid
# slap hanya panel pertama tiap blok
seen_blok = set()
for a in panel_by_start:
    bn = blok_nomor(rows[idx[a]]["blok"])
    if bn not in seen_blok: panel_by_start[a]["slap"] = True; seen_blok.add(bn)

def jeda_intra(r):
    h = int(hashlib.md5(r["id"].encode()).hexdigest()[:4],16)
    if r["id"] in PUKULAN: return round(0.90 + (h % 41)/100, 2), "pukulan"
    return round(0.30 + (h % 21)/100, 2), "dalam-pikiran"

baris, cursor, tahun = [], 0.0, 1200
TAHUN_AWAL = {1:1198,2:1202,3:1203,4:1203,5:1203,6:1203,7:1199,8:1204,9:1204,10:1204,11:1204,
 12:1204,13:1200,14:1204,15:1206,16:1208,17:1209,18:1206,19:1195,20:1208,21:1215}
for i, r in enumerate(rows):
    bn = blok_nomor(r["blok"]); nxt = rows[i+1] if i+1 < len(rows) else None
    nb = blok_nomor(nxt["blok"]) if nxt else None
    region = BLOK_REGION[bn]
    if r["id"] in ("V100","V150","BY1"): region = "R3"
    if r["id"] == "KA4": region = "R3"
    if bn == 21: region = "R1" if r["id"] in ("MC1","MC2","MC3","MC4") else ("DUNIA" if r["id"] in ("IN2","IN3") else "R3")
    if i == 0 or bn != blok_nomor(rows[i-1]["blok"]): tahun = TAHUN_AWAL.get(bn, tahun)
    yrs = [int(y) for y in re.findall(r"\b(1[12]\d\d)\b", r["teks"])]
    tahun_dari = tahun
    if yrs: tahun = yrs[-1]
    if r["id"] == "P09": tahun = 1204
    if r["id"] == "AY3": tahun = 1219
    frame, kanvas = REG[region]
    ev = EV.get(r["id"], {})
    rinci = RINCI.get(r["id"]) if bn in (7,8,10) else None
    kota = rinci[0] if rinci else [p for p in PLACES if p.lower() in r["teks"].lower()][:2]
    wilayah = rinci[1] if rinci else []
    kamera = {"masuk":"tahan/pan-kecil-mengikuti-subjek","durasi_dtk":0.8,"vo_masuk_dtk":0.0,"denyut_tujuan":False,
              "catatan": rinci[2] if rinci else f"tahan {region}" + (f" ({BLOK_FRAME[bn]})" if bn in BLOK_FRAME else "") + ", pan kecil ke label yang disebut; skala region ditahan"}
    if i == 0 or bn != blok_nomor(rows[i-1]["blok"]):
        if bn in TRANS:
            j,d,v,denyut,kartu = TRANS[bn]
            kamera = {"masuk":j,"durasi_dtk":d,"vo_masuk_dtk":v,"denyut_tujuan":denyut,
                      "catatan":(rinci[2] if rinci else f"transisi {j}; VO masuk +{v} dtk") +
                                (f"; kartu kembali: {kartu}" if kartu else "")}
    panel = panel_by_start.get(r["id"])
    kartu = {"kembali_family": None, "nama_tokoh": None, "benda": None, "buku_utang": None, "kutipan_kertas": None}
    if (i == 0 or bn != blok_nomor(rows[i-1]["blok"])) and bn in TRANS: kartu["kembali_family"] = TRANS[bn][4]
    if r["id"] in KARTU_NAMA: kartu["nama_tokoh"], kartu["benda"] = KARTU_NAMA[r["id"]]
    kartu["buku_utang"] = BUKU_UTANG.get(r["id"])
    if r["id"] in KUTIPAN: kartu["kutipan_kertas"] = {"teks":KUTIPAN[r["id"]][0],"keterangan":KUTIPAN[r["id"]][1]}
    babak_key = "PROLOG" if bn == 0 else r["babak"].split(" —")[0]
    hening = next((s[0] for s in SISIPAN.get(r["id"],[]) if s[0].startswith("hening-besar")), None)
    senyap = next((s[0] for s in SISIPAN.get(r["id"],[]) if "senyap" in s[0]), None)
    sfx = []
    if rinci and rinci[4] != "—": sfx = rinci[4].split("+")
    else:
        if panel and panel["slap"]: sfx.append("slap-panel")
        elif panel: sfx.append("panel-ganti-pelan")
        if ev.get("rambat"): sfx.append("wash-sapu")
        if ev.get("rute"): sfx.append("gesekan-kertas-pelan")
        if kartu["buku_utang"] or kartu["nama_tokoh"]: sfx.append("kertas")
        if r["id"] in LONCENG: sfx.append("lonceng-innocent-"+LONCENG[r["id"]])
    # jeda sesudah + rincian
    base, jenis = jeda_intra(r)
    rincian = [{"jenis":jenis,"durasi_dtk":base}]
    for j,d,ket in SISIPAN.get(r["id"],[]):
        rincian.append({"jenis":j,"durasi_dtk":d,"keterangan":ket})
    if nxt and nb != bn and nb in TRANS:
        rincian.append({"jenis":"vo-masuk-transisi-blok-"+str(nb),"durasi_dtk":TRANS[nb][2],
                        "keterangan":f"kamera {TRANS[nb][0]} {TRANS[nb][1]} dtk, VO masuk +{TRANS[nb][2]}"})
    if nxt: jeda = round(sum(x["durasi_dtk"] for x in rincian),2)
    else: jeda = round(sum(d for _,d,_ in SISIPAN.get(r["id"],[])),2)
    if not nxt: rincian = [{"jenis":j,"durasi_dtk":d,"keterangan":k} for j,d,k in SISIPAN.get(r["id"],[])]
    catatan = rinci[3] if rinci else ev.get("catatan") or (
        f"{region} tahan; label {', '.join(kota) if kota else 'wilayah blok'}; " +
        ("panel tampil" if panel else "peta tanpa panel") + "; maks 8 dtk tanpa perubahan terlihat")
    if panel_aktif.get(r["id"]) and not panel:
        catatan += f"; panel {panel_aktif[r['id']]} masih tampil"
    baris.append({
      "urutan": i+1, "kode": r["id"], "teks": r["teks"], "babak": r["babak"], "blok": r["blok"], "blok_nomor": bn,
      "rincian": "penuh" if bn in (7,8,10) else "lengkap-offset-fleksibel",
      "offset_fleksibel": bn not in (7,8,10), "offset_dtk": round(cursor,2),
      "vo": {"file": "vo-v3192/"+r["file"], "onset_dtk": r["onset_dtk"], "durasi_dtk": r["durasi_dtk"],
             "akhir_bicara_dtk": r["akhir_bicara_dtk"], "speed": r["speed"]},
      "jeda_sesudah_dtk": jeda, "jeda_jenis": jenis, "rincian_jeda": rincian,
      "mt": {"region": region, "frame": BLOK_FRAME.get(bn) if region=="R3" else None,
        "frame_km": {"lebar":frame[0],"tinggi":frame[1]} if frame else None,
        "kanvas_km": {"lebar":kanvas[0],"tinggi":kanvas[1]} if kanvas else None,
        "tahun": {"dari": tahun_dari, "ke": tahun, "putar_dtk": 0.8 if tahun != tahun_dari else 0,
                  "tampil": ("1198–1215" if r["id"]=="P11" else tahun)},
        "kamera": kamera, "rute": ev.get("rute",[]), "rambat": ev.get("rambat",[]), "pin": ev.get("pin",[]),
        "panel": panel, "panel_aktif": panel_aktif.get(r["id"]),
        "kartu": kartu,
        "label_frame": {"peristiwa_kiri_atas": (panel["caption_nama"] if panel and panel["adegan_besar"] else None),
                        "wilayah": wilayah, "kota": kota, "warna_kuat": WARNA[bn]},
        "caption": ({"nama":panel["caption_nama"],"tanggal":panel["caption_tanggal"],
                     "teks":panel["caption_teks"],"duplikat_subtitle":False} if panel else None),
        "suara": {"musik_babak": MUSIK[babak_key], "sfx": sfx,
                  "lonceng_innocent": LONCENG.get(r["id"]),
                  "hening_besar_sesudah": hening, "peta_senyap_sesudah": senyap},
        "subtitle": {"tampil": r["id"] not in KUTIPAN,
                     "catatan": "sembunyi selama kartu kutipan" if r["id"] in KUTIPAN else "burn-in maks 2 baris, tidak mengulang caption",
                     "cue": cues(r["teks"], r["durasi_dtk"])}},
      "catatan_visual": catatan})
    cursor += r["durasi_dtk"] + jeda

total = cursor
vo_total = sum(r["durasi_dtk"] for r in rows)
sisipan_total = sum(d for v in SISIPAN.values() for _,d,_ in v)
jeda_total = sum(b["jeda_sesudah_dtk"] for b in baris)
panel_list = [b["mt"]["panel"] for b in baris if b["mt"]["panel"]]
# durasi tampil panel terukur dari baris tercakup
for p in panel_list:
    seg = baris[idx[p["baris_mulai"]]:idx[p["baris_selesai"]]+1]
    cakupan = sum(x["vo"]["durasi_dtk"] + (x["rincian_jeda"][0]["durasi_dtk"] if x["rincian_jeda"] and x["rincian_jeda"][0]["jenis"] in ("dalam-pikiran","pukulan") else 0) for x in seg)
    # panel biasa keluar sesudah target (tengah baris bila VO lebih panjang); adegan besar ditahan selama barisnya
    p["durasi_tampil_taksiran_dtk"] = round(cakupan if p["adegan_besar"] else min(p["durasi_target_plan_dtk"], cakupan),1)
    p["keluar"] = "sesudah baris adegan besar" if p["adegan_besar"] else "sesudah target, kembali ke peta (boleh tengah baris)"
validasi = {
 "baris": len(baris), "cocok_manifest_id_teks_durasi": all(
    b["kode"]==r["id"] and b["teks"]==r["teks"] and b["vo"]["durasi_dtk"]==r["durasi_dtk"]
    for b,r in zip(baris,rows)),
 "panel_tampilan": len(panel_list), "adegan_besar": sum(1 for p in panel_list if p["adegan_besar"]),
 "still_baru_terdaftar": len(STILL_BARU),
 "still_baru_catatan": "plan v3.19.2 mendaftar 30 (#1-#30); tugas menyebut 29 — selisih 1 tidak dibuang diam-diam, #9 kunci gaya belum ada",
 "momen_senyap_12dtk": sum(1 for v in SISIPAN.values() for j,_,_ in v if j.startswith("peta-senyap")),
 "senyap_singkat": 1, "hening_besar": 5, "tirai": 4,
 "jeda_intrablok_pikiran_0.3-0.5": all(0.3<=b["jeda_sesudah_dtk"]<=0.5 for i,b in enumerate(baris[:-1])
    if b["blok_nomor"]==baris[i+1]["blok_nomor"] and len(b["rincian_jeda"])==1 and b["jeda_jenis"]=="dalam-pikiran"),
 "jeda_pukulan_0.9-1.3": all(0.9<=b["rincian_jeda"][0]["durasi_dtk"]<=1.3 for b in baris if b["jeda_jenis"]=="pukulan" and b["rincian_jeda"][0]["jenis"]=="pukulan"),
 "tidak_ada_jeda_0.6_seragam": not any(b["rincian_jeda"] and b["rincian_jeda"][0]["durasi_dtk"]==0.6 for b in baris),
 "caption_tidak_duplikat_subtitle": all(not p["caption_teks"].lower() in
    " ".join(x["teks"] for x in baris[idx[p["baris_mulai"]]:idx[p["baris_selesai"]]+1]).lower() for p in panel_list),
 "warna_kuat_maks_2": all(len(b["mt"]["label_frame"]["warna_kuat"])<=2 for b in baris),
 "rute_di_bawah_180_tanpa_panah": all(rt["jenis"] in ("pin-denyut","titik-bergerak")
    for b in baris for rt in b["mt"]["rute"] if rt["px_jalur"] is not None and rt["px_jalur"]<180),
 "rute_laut_berwaypoint": all(rt["waypoint"] and len(rt["waypoint"])>=4
    for b in baris for rt in b["mt"]["rute"] if rt["jenis"]=="laut-putus"),
 "subtitle_cue_maks_2baris_42kar": all(len(c["baris"])<=2 and all(len(l)<=42 for l in c["baris"])
    for b in baris for c in b["mt"]["subtitle"]["cue"]),
 "durasi_vo_dtk": round(vo_total,1), "jeda_dan_sisipan_dtk": round(jeda_total,1),
 "sisipan_terdaftar_dtk": sisipan_total,
 "durasi_film_taksiran_dtk": round(total,1), "durasi_film_taksiran_menit": round(total/60,2),
 "panel_melebihi_target_plan": [f"{p['panel_id']} {p['still']} {p['baris_mulai']}–{p['baris_selesai']}: tampil ±{p['durasi_tampil_taksiran_dtk']} dtk vs target {p['durasi_target_plan_dtk']} dtk (VO terukur lebih panjang)"
    for p in panel_list if p["durasi_tampil_taksiran_dtk"] > p["durasi_target_plan_dtk"]+3]}
plan = {"proyek":"The World When Constantinople Fell (1198–1215)","format":"map-timeline-regional",
 "versi_rencana":"v3.19.2-shot-plan-per-baris-20261213",
 "sumber":{"manifest_vo":"produksi-1204/vo-v3192/manifest.json","naskah":"produksi-1204/naskah/naskah-1204-v3.19.2-stage.md",
           "shot_plan_blok":"produksi-1204/shot-plan-v3192-20261213.md"},
 "aturan":{"layout":"peta 1280x623 penuh, rel hilang kecuali tirai, tahun kanan atas, panel 600x450 kiri / adegan besar area peta",
   "jeda":"0,3-0,5 dalam pikiran; 0,9-1,3 sesudah pukulan; sisipan (senyap/hening/tirai/transisi) terpisah di rincian_jeda",
   "label":"satu nama satu tanggal per frame; caption tidak menduplikat subtitle",
   "panah":"≥180px frame 1280 atau pin denyut/titik bergerak; rute laut wajib waypoint",
   "offset":"blok 7/8/10 rincian penuh offset terkunci relatif; blok lain offset_fleksibel=true"},
 "still_baru_registry":[{"nomor":n,"still":f"baru-{n:02d}","isi":v} for n,v in STILL_BARU.items()],
 "panel_registry":panel_list,"validasi":validasi,"baris":baris}
out = BASE/"shot_plan.json"
if out.exists() and not (BASE/"shot_plan.json.bak-pre-v3192-20261213").exists():
    shutil.copy(out, BASE/"shot_plan.json.bak-pre-v3192-20261213")
out.write_text(json.dumps(plan,ensure_ascii=False,indent=1))
print(json.dumps(validasi,ensure_ascii=False,indent=1))
# ringkasan md
from collections import Counter
per_blok = Counter(b["blok"] for b in baris)
md = ["# Ringkasan shot plan per baris v3.19.2 — pilot 1204 (2026-12-13)","","Sumber: manifest VO terukur (251 baris) + naskah v3.19.2 + shot-plan-v3192 (21 blok). Blok 7/8/10 rinci penuh; blok lain lengkap, `offset_fleksibel=true`. Generator: `scripts/build_shot_plan_v3192.py`. Plan lama dicadangkan ke `shot_plan.json.bak-pre-v3192-20261213`.","",
 f"- Baris: **{validasi['baris']}**, cocok manifest (id+teks+durasi): **{validasi['cocok_manifest_id_teks_durasi']}**",
 f"- Durasi VO terukur: **{validasi['durasi_vo_dtk']} dtk ({validasi['durasi_vo_dtk']/60:.1f} mnt)**; jeda+sisipan {validasi['jeda_dan_sisipan_dtk']} dtk",
 f"- **Durasi film taksiran: {validasi['durasi_film_taksiran_dtk']} dtk = {validasi['durasi_film_taksiran_menit']} menit** (termasuk senyap/hening/tirai/penutup 23,5 dtk; layar akhir ditaksir 17,5 dari 15–20)",
 f"- Panel: **{validasi['panel_tampilan']} tampilan**, adegan besar **{validasi['adegan_besar']}**",
 f"- Still baru terdaftar: **{validasi['still_baru_terdaftar']}** (#1–#30). Tugas menyebut 29; plan v3.19.2 mendaftar 30 dan #9 kunci gaya belum ada — selisih dicatat, tidak ada still dibuang diam-diam.",
 f"- Momen senyap 12 dtk: **{validasi['momen_senyap_12dtk']}** (nomor ⑤ Normandia diganti rambat sinkron VO + senyap singkat Falaise/Caen 3 dtk sesudah E1·2); hening besar **5** (+penutup 2 dtk); tirai **4**",
 f"- Jeda intrablok pikiran 0,3–0,5: {validasi['jeda_intrablok_pikiran_0.3-0.5']}; pukulan 0,9–1,3: {validasi['jeda_pukulan_0.9-1.3']}; tanpa 0,6 seragam: {validasi['tidak_ada_jeda_0.6_seragam']}",
 f"- Caption tidak duplikat subtitle: {validasi['caption_tidak_duplikat_subtitle']}; warna kuat maks 2: {validasi['warna_kuat_maks_2']}; rute <180px tanpa panah: {validasi['rute_di_bawah_180_tanpa_panah']}; rute laut ber-waypoint: {validasi['rute_laut_berwaypoint']}; subtitle cue ≤2 baris×42 kar: {validasi['subtitle_cue_maks_2baris_42kar']}","",
 "## Baris per blok","","| Blok | Baris | Panel |","|---|---|---|"]
panel_per = Counter(baris[idx[p['baris_mulai']]]['blok'] for p in panel_list)
for blok,n in per_blok.items(): md.append(f"| {blok} | {n} | {panel_per.get(blok,0)} |")
md += ["","## Panel melebihi target plan (VO terukur lebih panjang dari target tampil)","","- "+"\n- ".join(validasi["panel_melebihi_target_plan"]) if validasi["panel_melebihi_target_plan"] else "- tidak ada",
 "","Keputusan: panel ditahan selama baris tercakup (tidak dipotong di tengah VO); bila Skipper mau target 8–16 dtk mutlak, adegan besar terkait perlu still kedua/kolase atau VO dipangkas — bukan diputuskan di plan ini."]
(BASE/"ringkasan-shot-plan-v3192-20261213.md").write_text("\n".join(md)+"\n")
print("tertulis", out, BASE/"ringkasan-shot-plan-v3192-20261213.md")
