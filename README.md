# SFresh Reborn

Icon pack Android: squircle lembut agak 3D/clay, warna brand, glyph
mengikuti logo aplikasinya supaya gampang dikenali tanpa membaca label.
Paket terpisah dari S Fresh Pack lama — keduanya bisa terpasang
berdampingan, tinggal pilih di launcher.

![Contact sheet](docs/contact-sheet.jpg)

![Ikon baru v1.1.0](docs/contact-sheet-v1.1.0.jpg)

![Ikon baru v1.2.0](docs/contact-sheet-v1.2.0.jpg)

![Sebelum vs sesudah v1.3.0](docs/contact-sheet-v1.3.0.jpg)

![Alias v1.3.1](docs/contact-sheet-v1.3.1.jpg)

![Sistem pakai aset tema v1.3.2](docs/contact-sheet-v1.3.2.jpg)

![Padanan aset v1.3.3](docs/contact-sheet-v1.3.3.jpg)

## Isi v1.3.3

- Padanan aset tema untuk app terpasang yang yakin brand/fungsinya
  sama: **Chrome → aset `com.mi.globalbrowser`** (permintaan
  pengembang), Turrit → aset Telegram, Facebook Lite → aset Facebook,
  CapCut → aset `com.lemon.lv` (logo sama, banner 2027 hilang),
  KsuWebUI → aset KernelSU. Katalog **939 ikon**, **992 paket**.
- Kandidat ragu tidak diterapkan, menunggu pilihan pengembang:
  Asisten, Sandi, Gramophone, File Manager +/Files by Google,
  Brave/Pawxy/Viola, Play Store, SIM Toolkit, WhatsApp (aset ada `+`).

## Isi v1.3.2

- Aplikasi sistem generik memakai **aset tema sfresh/sfresh** bila ada
  padanan fungsinya, bukan ikon original HP: Kamera
  (`me.fukia.yaoyoro.aperture` → aset `com.android.camera`), Perekam
  (→ `com.android.soundrecorder`), Galeri (→ `com.android.gallery3d`),
  Kalender Etar (→ `com.google.android.calendar`), Telepon
  (→ `com.google.android.dialer`), Pesan
  (→ `com.google.android.apps.messaging`), File
  (→ `com.android.fileexplorer`), Radio FM (→ `com.miui.fm`).
  8 drawable original-HP v1.3.0 dihapus, katalog **944 ikon**,
  tetap **992 paket** terpetakan.
- Sudah aset tema sejak awal: jam, kalkulator, kontak, pengaturan,
  browser Jelly, musik Eleven, alias sistem vendor v1.3.1.
- Tidak diganti: SIM Toolkit (tidak ada aset SIM), Gramophone/File
  Manager +/Files by Google/Sandi (brand spesifik), dan app sistem
  tanpa padanan aset (wallpaper, keyboard, bluetooth, installer,
  emergency, healthconnect, dll).

## Isi v1.3.1

- Audit aset: 867 aset tema semua sudah masuk pack, 847 terpetakan ke
  paketnya sendiri, 20 aset tema non-app. Yang dimanfaatkan lagi:
  **56 alias sah** dari aset yang sama (varian Lite/beta aplikasi sama
  + aplikasi sistem sefungsi Samsung/ColorOS/vivo/Transsion/LineageOS)
  sehingga **992 paket** terpetakan, katalog tetap 952 ikon.
- PUBG Mobile diganti aset tema PUBG versi China (artwork asli) dan
  WhatsApp Business diganti ikon WhatsApp original + badge B; sisa 30
  ikon gambar programatik tidak punya aset tema, dipertahankan.

## Isi v1.3.0

- Koreksi arah: aset tema ini adalah ikon **original** aplikasi yang
  diperbagus, bukan glyph digambar ulang. **53 ikon** hasil gambar
  programatik v1.1.0/v1.2.0 yang aplikasinya terpasang di HP
  pengembang diganti ikon originalnya, cuma diperbagus
  (`tools/enhance_originals_v130.py`): tile squircle penuh, saturasi
  +15%, kontras +5%, highlight glossy halus, border glass. Bentuk dan
  warna glyph tidak diubah. Termasuk WhatsApp (tanda `+` hilang tanpa
  rombak) dan 8 alias v1.2.0 (Telepon, Kamera, Kalender, Galeri,
  Perpesanan, Radio FM, File, SIM Toolkit) yang kini punya ikon ori
  sendiri — tulisan Mandarin di Kalender dan Radio biru hilang.
- Katalog **952 ikon**, **936 paket** terpetakan.
- 32 ikon gambar programatik untuk aplikasi yang **tidak terpasang**
  di HP pengembang (bank/e-wallet/game dll) dipertahankan sementara,
  menunggu ikon originalnya tersedia — tidak digambar ulang lagi.
- Masking tidak berubah: iOS glass varian F tanpa `iconback`,
  `scale 1.05`.

## Isi v1.2.0

- **944 ikon** 256×256 (WebP) di katalog; **936 paket aplikasi**
  terpetakan di `appfilter.xml` (naik dari 909/893), sisanya aset tema.
- Menutup **43 aplikasi terpasang yang sebelumnya belum terpetakan**
  di HP pengembang: 35 ikon digambar baru programatik
  (`tools/draw_icons_v120.py`, glyph besar menyerupai logo aslinya —
  termasuk proyek sendiri DevBox/DevMCP/DrxTool/Sclone/SaPay/Sstiker/
  Sboard/SFresh Reborn/S Fresh Pack/Al-Qur'an Pro, plus Brave,
  APKMirror, myIM3, Speedtest, Wa Enhancer, dll) dan 8 alias ke ikon
  pack yang glyph-nya memang sama (Telepon, Kamera, Kalender, Galeri,
  Perpesanan, Radio FM, File, SIM Toolkit) tanpa file duplikat.
  Ikon asli aplikasi hanya dilihat sebagai referensi, tidak disalin.
- Chrome dan Spotify dari v1.1.0 digambar ulang: orb Chrome sekarang
  segmen merah/kuning/hijau + pusat biru yang benar (sebelumnya ada
  jari-jari putih aneh), Spotify sekarang cakram hijau dengan busur
  hitam (sebelumnya mirip ikon wifi).
- Masking tidak berubah: iOS glass varian F tanpa `iconback`,
  `scale 1.05`, border glass di-bake ke ikon terpetakan.
  `ComponentInfo` untuk 43 aplikasi itu dari data launcher nyata.

## v1.1.1

Isi sama persis dengan v1.1.0 final (masking iOS glass tanpa
background + border glass, 42 ikon inti baru) — hanya versionCode
naik. Alasannya jujur: v1.1.0 sempat terbit dua kali, versi interim
sebelum koreksi glass dan versi final sesudahnya, dengan
versionCode yang sama. Yang terlanjur memasang versi interim tidak
ditawari update oleh aplikasi karena versionCode-nya tidak lebih
baru. v1.1.1 menutup celah itu supaya semua dapat isi final yang
sama lewat in-app update.

## Isi v1.1.0

- **909 ikon** 256×256 (WebP) di katalog; **893 paket aplikasi**
  terpetakan di `appfilter.xml`, sisanya aset tema (folder/mask/
  status-bar) yang ikut terbawa dari set aset asalnya.
- **42 ikon inti digambar baru** dengan gaya Reborn yang sama
  (sumber gambar programatik di `tools/draw_icons_v110.py`): Chrome,
  Shopee, Tokopedia, Spotify, Gojek, GoPay, Grab, DANA, OVO, BCA
  mobile, myBCA, BRImo, Livin' by Mandiri, Roblox, Discord, Netflix,
  Play Store, Lazada, Blibli, Bukalapak, Traveloka, tiket.com,
  PLN Mobile, MyPertamina, CapCut, Zoom, Slack, Notion, Termux,
  Minecraft, Mobile Legends, Free Fire, PUBG Mobile, AliExpress,
  Pinterest, Reddit, Threads, LinkAja, SeaBank, Jenius, Flip, dan
  WhatsApp Business (badge B, beda dari WhatsApp biasa).
- WhatsApp digambar ulang bersih — tanda `+` dari aset asal hilang.
- Alias varian paket: TikTok (`com.ss.android.ugc.trill`), Canva
  global, Amazon global, dan LinkAja lama (`com.telkomsel.tcash`)
  menunjuk ikon yang sama tanpa file duplikat. GitHub dan Gemini
  ternyata sudah ada di set aset asal.
- Cakupan jujur: set aset asal berat ke aplikasi China/MIUI; gelombang
  ini menutup ikon inti Indonesia/global yang paling sering dipakai.
  Aplikasi lain yang belum terpetakan dibungkus masking iOS glass
  **tanpa background**: `iconmask` squircle + `iconupon` border glass
  + `scale 1.05`, tanpa `iconback` sama sekali. Border glass yang sama
  juga ditempel (bake) ke semua ikon terpetakan, jadi yang terpetakan
  dan belum terpetakan seragam. Koreksi jujur: v1.0.0 sempat memakai
  masking bingkai gradasi warna-warni yang salah arah — itu diperbaiki
  di v1.1.0 ini sesuai aset glass yang memang sudah disiapkan.
- Pemetaan memakai fallback per paket (`component="<package>"`, dibaca
  SLauncher) plus `ComponentInfo` untuk paket yang activity
  launcher-nya diketahui dari data nyata. Launcher yang hanya membaca
  `ComponentInfo` mungkin belum menerapkan sebagian ikon — cakupan
  activity diperluas bertahap.

## Cara pakai

1. Pasang APK dari [Releases](https://github.com/Sahalarbani/sfresh-reborn/releases).
2. SLauncher: Pengaturan → Tampilan → Paket ikon → **SFresh Reborn**.
   Tombol "Terapkan ke SLauncher" di aplikasi pack membuka pengaturan
   itu (SLauncher tidak punya intent terapkan publik, jadi pack tidak
   bisa memasang dirinya sendiri).
3. Launcher lain: Nova / Lawnchair / ADW / GO / Apex dikenali lewat
   intent discovery standar; terapkan dari pengaturan launcher
   masing-masing.

## Update

Pack punya **in-app update** sejak v1.0.0: buka aplikasi pack, update
dicek otomatis (maksimal 6 jam sekali) atau manual lewat tombol
"Cek update", lalu unduh dengan progres, verifikasi nama package +
versionCode lebih baru + sertifikat tanda tangan sama persis, dan
pasang langsung dari dashboard. Sekali saja Android akan meminta izin
"pasang aplikasi tidak dikenal" untuk pack ini.

Izin hanya dua, khusus update itu: `INTERNET` dan
`REQUEST_INSTALL_PACKAGES`. Tidak ada boot receiver, tidak ada
billing, tidak ada pelacakan.

## Catatan

Nama aplikasi hanya untuk pemetaan; logo dan merek adalah milik
pemiliknya masing-masing, pack ini tidak berafiliasi dengan mereka.
Permintaan penghapusan: buka issue di repo ini.

Peta paket → nama drawable ada di `tools/icon-map.json`;
`tools/audit_icons.py` memeriksa konsistensi ikon, pemetaan, katalog,
dan izin (dijalankan CI sebelum build).
