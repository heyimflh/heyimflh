# PRODUCT REQUIREMENTS DOCUMENT (PRD)

# GitHub Profile README — `heyimflh`

> **Product codename:** MIDNIGHT AURORA  
> **Tagline:** Build. Learn. Innovate.  
> **Document version:** 1.0  
> **Date:** 28 December 2026  
> **Status:** Ready for implementation  
> **Owner:** Fakhri Abdullah (`@heyimflh`)  
> **Primary implementation tool:** Google Antigravity  
> **Primary deliverable:** A polished, maintainable GitHub Profile README and its local visual assets.

---

## 0. Executive Summary

Proyek ini bertujuan membangun ulang **GitHub Profile README** milik `@heyimflh` secara mandiri, tanpa menggunakan template siap pakai dari GitSkins atau generator sejenis.

Hasil akhirnya harus terasa seperti **personal developer portfolio yang dikurasi dengan matang**: modern, premium, aesthetic, tech-oriented, mudah dipindai, dan tetap menonjolkan karya nyata. Desain menggunakan identitas visual **Midnight Aurora** dengan dasar midnight navy, aksen aurora teal/emerald, komposisi editorial yang lapang, serta sedikit animasi dekoratif yang halus.

Profil harus memperkenalkan Fakhri sebagai:

**Informatics Student · Frontend Developer · Digital Product Builder**

README tidak boleh hanya menjadi kumpulan badge, statistik, dan animasi. Pengunjung harus dapat memahami dalam beberapa detik:

1. Siapa pemilik profil dan apa fokus pengembangannya.
2. Teknologi apa yang sedang digunakan atau dipelajari.
3. Proyek apa yang pernah atau sedang dibangun.
4. Prestasi dan pengalaman relevan yang benar-benar dapat dipertanggungjawabkan.
5. Ke mana pengunjung dapat melihat proyek atau menghubungi pemilik profil.

**Prinsip teknis paling penting:** GitHub Profile README adalah dokumen Markdown yang dirender oleh GitHub, bukan website bebas. Implementasi harus menggunakan GitHub Flavored Markdown dan HTML terbatas yang didukung GitHub. Jangan membangun aplikasi React, website, CSS page, atau JavaScript interaktif untuk README ini.

---

## 1. Product Overview

### 1.1 Product Definition

Produk yang dibangun adalah sebuah **GitHub Profile README** di repository khusus bernama `heyimflh`, yang akan muncul pada halaman profil GitHub pemilik akun.

README berfungsi sebagai landing page profesional untuk memperkenalkan identitas, keahlian, perjalanan belajar, karya, dan cara menghubungi pemilik akun.

### 1.2 Problem Statement

Profil GitHub saat ini belum memperlihatkan identitas dan kualitas karya pemilik akun secara kuat. Pengunjung dapat melihat repository dan grafik kontribusi, tetapi belum mendapatkan gambaran singkat mengenai:

- Latar belakang dan arah pengembangan pemilik akun.
- Bidang teknologi yang diminati.
- Proyek yang paling representatif.
- Pengalaman kompetisi dan program teknologi.
- Tautan untuk melihat hasil pekerjaan lebih lanjut.

### 1.3 Product Vision

Membangun profil GitHub yang terlihat seperti **digital identity seorang developer yang aktif belajar dan membangun produk digital**, bukan halaman profil generik yang dipenuhi dekorasi.

### 1.4 Primary Audiences

| Audiens | Informasi yang mereka cari |
|---|---|
| Recruiter / calon kolaborator | Identitas, kemampuan, proyek, kontribusi, kontak |
| Mentor / dosen | Latar belakang akademik, proses belajar, proyek nyata |
| Developer lain | Tech stack, repository, dokumentasi, cara berkolaborasi |
| Juri / komunitas kompetisi | Kualitas produk, demo, peran, dan pencapaian |

### 1.5 Main User Journey

Alur ideal pengunjung:

1. Melihat banner dan nama pemilik profil.
2. Memahami role dan fokus teknologi melalui tagline dan About.
3. Menemukan proyek unggulan.
4. Membuka repository atau demo proyek.
5. Melihat teknologi, pencapaian, dan fokus belajar.
6. Menghubungi pemilik profil melalui tautan yang tersedia.

---

## 2. Goals, Non-Goals, and Success Criteria

### 2.1 Goals

- Membentuk personal branding yang konsisten untuk `@heyimflh`.
- Menampilkan maksimal 3–4 proyek unggulan yang benar-benar layak dipamerkan.
- Menggunakan desain Midnight Aurora yang premium dan mudah dikenali.
- Menambahkan sedikit animasi aesthetic tanpa membuat halaman ramai atau mengganggu.
- Memastikan README tetap mudah dibaca di desktop, mobile, light mode, dan dark mode.
- Membuat seluruh aset lokal agar mudah dipelihara dan tidak bergantung pada template generator.
- Menjaga informasi, teknologi, prestasi, serta status proyek tetap akurat.

### 2.2 Non-Goals

Hal-hal berikut **bukan** bagian dari proyek ini:

- Mengubah keseluruhan antarmuka GitHub (navbar, background situs, layout repository, contribution graph native, dan sebagainya).
- Membuat personal portfolio website terpisah.
- Membuat aplikasi React, Vue, Next.js, Node.js, atau framework frontend lain.
- Menjalankan JavaScript atau CSS custom pada halaman profil GitHub.
- Membuat animasi kompleks yang memerlukan runtime browser.
- Menambahkan statistik palsu, jumlah pengguna, angka performa, atau klaim keahlian yang belum terbukti.
- Menggunakan template GitSkins atau generator README sebagai output final.
- Mengubah repository proyek lain tanpa persetujuan pemilik.

### 2.3 Success Criteria

Produk dinyatakan berhasil apabila:

- Repository profil bernama tepat `heyimflh`, bersifat public, dan memiliki `README.md` di root.
- README tampil di halaman profil GitHub.
- Hero dan struktur konten terlihat rapi pada desktop serta tetap terbaca di mobile.
- Gambar dapat dimuat, memiliki alt text, dan menggunakan path yang benar.
- Tidak ada tautan rusak, placeholder yang tidak disengaja, atau informasi yang dibuat-buat.
- Animasi berjalan sebagai dekorasi yang halus dan tidak mendominasi isi.
- Pengunjung dapat menemukan proyek unggulan dan tautannya dengan cepat.
- README dapat dipelihara hanya dengan mengubah Markdown dan aset lokal.

---

## 3. Personal Brand and Content Direction

### 3.1 Identity

| Field | Recommended value |
|---|---|
| GitHub username | `heyimflh` |
| Display name | `Fakhri Abdullah` |
| Primary role | `Informatics Student` |
| Supporting roles | `Frontend Developer` · `Digital Product Builder` |
| Academic identity | Informatics, Universitas Sebelas Maret (UNS) |
| Main tagline | `Build. Learn. Innovate.` |
| Supporting statement | `Exploring technology, developing ideas, and building meaningful digital products.` |
| General location | `Indonesia` (optional; do not expose a precise home address) |
| README language | English, with concise and natural wording |

**Content note:** gunakan `Fakhri Abdullah` sebagai display name utama agar tetap personal dan ringkas. Nama lengkap dapat digunakan apabila pemilik akun memang ingin mempublikasikannya.

### 3.2 Brand Personality

Profil harus menyampaikan karakter berikut:

- **Curious:** senang mengeksplorasi teknologi dan mempelajari hal baru.
- **Builder-minded:** berorientasi pada pembuatan produk, bukan hanya teori.
- **Creative:** memperhatikan pengalaman pengguna dan kualitas visual.
- **Technical:** memiliki ketertarikan pada engineering dan problem solving.
- **Grounded:** menyampaikan kemampuan sesuai pengalaman nyata, tidak berlebihan.

### 3.3 Tone of Voice

- Profesional, percaya diri, ramah, dan tidak kaku.
- Kalimat ringkas dan mudah dipahami.
- Hindari klaim seperti `expert`, `master`, atau `10x developer`.
- Hindari kalimat promosi yang berlebihan.
- Gunakan kata kerja konkret: `build`, `explore`, `design`, `develop`, `learn`, `solve`.
- Jangan menulis seolah-olah semua teknologi yang dicantumkan sudah dikuasai secara profesional.

### 3.4 Recommended Profile Bio

Gunakan teks berikut sebagai kandidat bio pada pengaturan profil GitHub:

```text
Informatics Student @ UNS | Frontend Developer | Digital Product Builder
```

README boleh memuat detail lebih lanjut, tetapi bio profil harus tetap ringkas.

---

## 4. Visual Design System

### 4.1 Design Concept — Midnight Aurora

**Midnight Aurora** adalah gaya visual dark-tech yang terinspirasi dari langit malam, cahaya aurora, dan antarmuka produk digital modern.

Karakter visual:

- Premium, clean, cinematic, dan minimal.
- Background midnight navy dengan nuansa slate.
- Aksen teal dan emerald untuk cahaya aurora.
- Komposisi lapang dengan hierarchy yang jelas.
- Elemen visual terpilih, bukan dekorasi berlebihan.
- Fokus utama tetap pada identitas dan proyek.

### 4.2 Color Tokens

| Token | Hex | Usage |
|---|---|---|
| Midnight Navy | `#0B1220` | Warna dasar visual dark asset |
| Deep Slate | `#111827` | Area sekunder / panel visual |
| Aurora Teal | `#2DD4BF` | Aksen utama, highlight |
| Emerald | `#4ADE80` | Aksen sekunder, indikator |
| Soft White | `#E5E7EB` | Teks pada aset dark |
| Muted Slate | `#94A3B8` | Teks sekunder pada aset |
| Light Mist | `#F1F5F9` | Latar aset light mode |
| Dark Ink | `#172033` | Teks pada aset light mode |

**Catatan:** warna ini berlaku untuk aset gambar yang dibuat sendiri. README tetap mengikuti theme dan styling native GitHub. Jangan mencoba memaksakan background atau CSS global ke halaman GitHub.

### 4.3 Typography

GitHub mengendalikan font utama pada halaman README. Karena itu:

- Gunakan heading Markdown standar (`#`, `##`, `###`).
- Gunakan bold untuk penekanan, bukan untuk setiap baris.
- Hindari membuat seluruh isi menjadi gambar hanya demi mendapatkan font tertentu.
- Pada banner, gunakan maksimal satu frasa singkat atau cukup gunakan visual tanpa teks.
- Jangan memasukkan paragraf panjang ke dalam gambar.

### 4.4 Layout Principles

- Satu kolom utama sebagai default agar responsif.
- Gunakan pemisah section secukupnya.
- Hindari tabel lebar untuk konten utama.
- Jika memakai tabel dua kolom untuk proyek, pastikan teks tetap terbaca pada layar sempit; prefer daftar kartu vertikal jika ada risiko horizontal overflow.
- Jangan menumpuk badge dalam jumlah besar.
- Jaga jarak antarsection dan batasi dekorasi.
- Gunakan maksimal 3–4 proyek unggulan.

### 4.5 Visual References / Keywords

Gunakan kata kunci berikut untuk menjaga konsistensi ketika membuat aset:

`midnight navy`, `aurora teal`, `emerald glow`, `cinematic night sky`, `soft gradient`, `minimal futuristic`, `digital product builder`, `clean technology`, `subtle particles`, `premium editorial layout`.

Hindari tampilan:

- Cyberpunk neon yang terlalu terang.
- Terlalu banyak grid, garis, hologram, dan efek glitch.
- Background yang ramai sehingga mengganggu teks.
- Ilustrasi robot atau AI generik yang tidak berhubungan dengan identitas pemilik.
- Logo perusahaan atau ikon produk yang digunakan tanpa alasan.

---

## 5. README Information Architecture

README harus disusun dengan urutan berikut. Urutan ini menjadi acuan implementasi Antigravity.

### Section 1 — Hero / Brand Header

**Purpose:** membangun kesan pertama dan memperkenalkan identitas secara langsung.

Konten:

- Banner Midnight Aurora.
- Display name: `Fakhri Abdullah`.
- Tagline: `Build. Learn. Innovate.`
- Role: `Informatics Student · Frontend Developer · Digital Product Builder`.
- Satu kalimat pendukung.

Visual requirements:

- Banner wide, dengan rasio sekitar 3.3:1 (contoh kanvas 1200 × 360 px).
- Komposisi tidak menempatkan teks penting terlalu dekat dengan tepi.
- Sediakan varian dark dan light apabila kualitas keduanya baik.
- Banner harus tetap menarik tanpa mengandalkan animasi.
- Gunakan alt text deskriptif.

### Section 2 — About Me

**Purpose:** menjelaskan siapa pemilik profil dan cara berpikirnya.

Draft konten:

```text
I'm an Informatics student at Universitas Sebelas Maret who enjoys turning ideas into useful digital products.

I’m interested in frontend development, software engineering, and the intersection of technology and real-world problems. I enjoy learning by building, experimenting with new tools, and improving the details that make a product useful and enjoyable to use.
```

Antigravity boleh memperhalus copywriting, tetapi tidak boleh menambahkan pengalaman, jabatan, atau klaim yang tidak tersedia.

### Section 3 — Featured Projects / Selected Works

**Purpose:** menjadi bagian paling penting setelah hero.

Tampilkan maksimal 3–4 proyek. Setiap project entry harus memuat:

1. Nama proyek.
2. Ringkasan satu atau dua kalimat tentang tujuan atau masalah yang ditangani.
3. Peran / kontribusi pemilik jika diketahui.
4. Teknologi yang benar-benar digunakan.
5. Status proyek yang akurat.
6. Tautan repository.
7. Tautan live demo jika tersedia.
8. Thumbnail atau screenshot asli jika tersedia dan layak.

#### Project candidates

| Priority | Project | Known context | Status guidance |
|---|---|---|---|
| 1 | **SIAGA** | Sistem Inspeksi Aerial Geospasial Andalan; platform inspeksi infrastruktur berbasis drone dan geospasial. | Deployed / competition project. Demo: `https://siaga-web.vercel.app/`. Repository: `https://github.com/heyimflh/SIAGA-WEB`. |
| 2 | **KosHub** | Aplikasi Android untuk pengelolaan kos; repository menggunakan Java dan integrasi Firebase. | Development project. Repository: `https://github.com/heyimflh/KosHub_App`. Pastikan status terbaru sebelum menyebutnya selesai. |
| 3 | **NUSA RAYA 360** | Konsep platform digital tourism / Digital Twin Nusantara dengan eksplorasi pengalaman budaya dan wisata. | Prototype / in progress only if still accurate. Repository candidate: `https://github.com/heyimflh/NUSANTARAYA`; verify repository URL and readiness before publishing. |
| 4 | **KELANA** | Kebumen Estimation across Locations: Analysis of Numerical Air-temperature; proyek akademik Python dan metode numerik. | Academic / in progress. Do not invent a public repository or demo if it has not been created. |
| Optional | **ELOVIA** | Konsep green technology dan circular resource platform. | Add only after a public repository or presentable prototype exists. |

**Project selection rule:** jangan memaksakan empat proyek jika kualitas dokumentasinya belum cukup. Lebih baik tiga proyek dengan README dan preview yang kuat daripada empat proyek yang belum siap.

**Project content rules:**

- Untuk SIAGA, pencapaian `Juara 1 — SEFEST 2026` boleh ditampilkan karena telah dinyatakan oleh pemilik profil. Pastikan penamaan kategori lomba dan event konsisten dengan bukti publik yang tersedia.
- Jangan menyatakan semua proyek sebagai produk production-ready.
- Jangan mengklaim seluruh fitur proyek dikerjakan sendiri apabila proyek memiliki kolaborator.
- Jangan memasukkan metrik jumlah pengguna, performa, atau dampak yang tidak dapat diverifikasi.
- Jangan membuat screenshot proyek fiktif. Gunakan screenshot dari proyek aktual atau buat visual representatif yang jelas merupakan ilustrasi.

### Section 4 — Tech Stack

**Purpose:** menunjukkan teknologi yang digunakan tanpa membuat klaim berlebihan.

Kelompokkan teknologi agar mudah dipindai:

| Category | Technologies to consider |
|---|---|
| Languages | C, Java, Python, JavaScript, TypeScript |
| Web | HTML, CSS, Tailwind CSS |
| Backend / Platform | Firebase |
| Tools | Git, GitHub, Linux, Android Studio |

Aturan:

- Tampilkan hanya teknologi yang benar-benar pernah digunakan.
- Hindari menampilkan teknologi hanya karena sedang tren.
- Gunakan badge secukupnya; target maksimal 10–12 visual badges.
- Pastikan nama teknologi dan logo benar.
- Jangan memakai logo atau merek yang tidak berkaitan dengan teknologi yang dicantumkan.
- Jika ikon eksternal tidak bisa dimuat, nama teknologi dalam teks tetap harus terbaca.

### Section 5 — Currently Exploring

**Purpose:** memperlihatkan arah belajar dan rasa ingin tahu pemilik akun.

Topik yang boleh ditampilkan:

- Artificial Intelligence
- Internet of Things (IoT)
- Cybersecurity
- Software Engineering
- Numerical Computing

Gunakan label seperti `Exploring` atau `Currently learning`, bukan `Specialist` atau `Expert`.

### Section 6 — Achievements & Programs

**Purpose:** menampilkan pencapaian yang relevan secara ringkas.

Kandidat konten:

- **1st Place — SEFEST 2026:** terkait proyek SIAGA / web design competition. Verifikasi wording event dan kategori dari sertifikat atau sumber resmi sebelum final.
- **Samsung Innovation Campus 2026 (SIC8 Indonesia):** selected participant / participant. Jangan menuliskan graduated atau completed sebelum program benar-benar selesai.

Bila bukti atau status program belum dapat dikonfirmasi pada saat implementasi, gunakan wording konservatif atau keluarkan dahulu.

### Section 7 — GitHub Activity / Statistics (Optional)

**Purpose:** memberi konteks aktivitas tanpa menggeser fokus dari proyek.

Ketentuan:

- Contribution graph native GitHub sudah ditampilkan oleh halaman profil; README tidak perlu menduplikasi keseluruhan grafik.
- Statistik pihak ketiga bersifat opsional.
- Maksimal satu atau dua kartu statistik sederhana jika tampilannya stabil dan informasinya relevan.
- Hindari angka yang tidak diketahui asalnya.
- Jika layanan statistik gagal, README tetap harus terlihat lengkap.
- Jangan menampilkan statistik private contribution atau data yang memerlukan akses rahasia.

**Default recommendation:** untuk versi pertama, prioritaskan proyek, skill, dan pencapaian. Tambahkan statistik hanya apabila tidak membuat README terasa penuh.

### Section 8 — Contact / Connect

**Purpose:** memberi jalur komunikasi yang jelas.

Tautan yang boleh dipakai setelah diverifikasi:

- GitHub: `https://github.com/heyimflh`
- SIAGA live demo: `https://siaga-web.vercel.app/` (sebagai project demo, bukan personal website).
- LinkedIn: isi hanya setelah URL profil diberikan / diverifikasi.
- Email: isi hanya jika pemilik menyetujui alamat tersebut ditampilkan secara publik.
- Personal portfolio: belum tersedia; jangan membuat tautan seolah-olah website sudah aktif.

Jangan menampilkan alamat email pribadi, nomor telepon, NIM, atau informasi sensitif lainnya tanpa persetujuan eksplisit.

### Section 9 — Footer

Gunakan penutup yang minimal, misalnya:

```text
Thanks for stopping by. Let's build something meaningful.
```

Tidak perlu menambahkan banyak emoji, visitor counter, atau badge dekoratif.

---

## 6. Animation and Micro-Interaction Requirements

### 6.1 Animation Philosophy

Animasi harus menjadi **sentuhan kecil yang meningkatkan karakter visual**, bukan fitur utama.

Karena GitHub README tidak menjalankan JavaScript atau CSS custom, animasi harus berupa media yang sudah dirender sebelumnya, misalnya GIF. README hanya menampilkan file tersebut.

### 6.2 Required Animation — Subtle Aurora Loop

Buat satu animasi utama berupa aurora / light particles yang bergerak sangat pelan.

Spesifikasi:

- Format: GIF.
- Ukuran rekomendasi: sekitar 900 × 180 px atau lebih kecil.
- Durasi loop: 4–6 detik.
- Gerakan: gelombang cahaya teal/emerald bergeser perlahan, partikel kecil bergerak halus.
- Tidak boleh ada flashing, strobe, glitch cepat, atau transisi yang agresif.
- Animasi harus tetap terbaca sebagai dekorasi, bukan konten penting.
- Target file size: idealnya di bawah 1.5 MB.
- Alt text harus menjelaskan bahwa gambar adalah dekorasi aurora animasi.

### 6.3 Optional Animation — Typing / Terminal Accent

Opsional, hanya jika hasilnya benar-benar memperindah profil.

- Satu baris pendek: `BUILD • LEARN • INNOVATE`.
- Gerakan cursor atau highlight sangat lambat.
- Jangan membuat paragraf panjang menjadi animasi.
- Hindari layanan generator SVG eksternal sebagai dependency utama.
- Jika tidak dapat dibuat dengan kualitas baik dan ukuran kecil, hilangkan.

### 6.4 Animation Limits

- Maksimal dua animasi pada versi final; target ideal satu.
- Jangan memakai GIF besar, berulang terlalu cepat, atau mengganggu keterbacaan.
- Animasi tidak boleh menjadi satu-satunya tempat informasi penting berada.
- Sediakan visual statis sebagai fallback.
- Jangan mengandalkan SVG animation / inline script untuk animasi README karena dukungan rendering GitHub memiliki batasan.

---

## 7. Assets and Repository Structure

### 7.1 Required File Structure

Gunakan struktur sederhana berikut. Antigravity harus memeriksa struktur repository yang sudah ada sebelum membuat folder atau menimpa file.

```text
heyimflh/
├── README.md
├── PRD.md
└── assets/
    ├── banner-dark.png
    ├── banner-light.png
    ├── aurora-loop.gif
    ├── aurora-static.png
    ├── projects/
    │   ├── siaga-preview.png
    │   ├── koshub-preview.png
    │   ├── nusantara-preview.png
    │   └── kelana-preview.png
    └── icons/
        └── (optional static icons only)
```

Jika PRD disimpan pada repository terpisah atau tidak ingin dipublikasikan, jangan memaksakan `PRD.md` ke public profile repository. README dan aset yang digunakan tetap harus tersedia di repository profil.

### 7.2 Asset Specifications

| Asset | Suggested dimensions | Format | Guideline |
|---|---:|---|---|
| `banner-dark.png` | 1200 × 360 | PNG / WebP if rendered reliably | Dark Midnight Aurora theme |
| `banner-light.png` | 1200 × 360 | PNG / WebP if rendered reliably | Light counterpart with matching composition |
| `aurora-loop.gif` | 900 × 180 | GIF | One subtle loop, optimized |
| `aurora-static.png` | 900 × 180 | PNG | Static fallback |
| Project preview | 800 × 450 | PNG / JPG | Real screenshot or clearly identified illustration |
| Static icons | 64 × 64 or SVG viewBox | PNG / static SVG | Consistent stroke and visual weight |

### 7.3 Asset Quality Requirements

- Gunakan satu art direction untuk seluruh aset.
- Banner harus memiliki ruang kosong yang cukup untuk tidak terasa padat.
- Jangan rasterize seluruh README menjadi satu gambar.
- Teks penting, project description, dan link harus tetap berupa teks Markdown.
- Hindari screenshot yang terlalu kecil atau tidak terbaca.
- Optimalkan ukuran gambar tanpa merusak kualitas visual.
- Semua aset yang dipakai README harus berada dalam repository publik atau sumber publik yang memang dapat diakses.
- Gunakan relative image paths seperti `./assets/banner-dark.png` agar lebih mudah dipindahkan dan dikloning.

### 7.4 Theme-aware Banner

Gunakan elemen `<picture>` yang didukung pada README untuk menampilkan banner yang sesuai dengan preferensi light/dark mode pengunjung.

Bentuk implementasi yang diharapkan:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.png">
  <img alt="Midnight Aurora — Fakhri Abdullah, Digital Product Builder" src="./assets/banner-dark.png" width="100%">
</picture>
```

Pastikan varian default tetap tersedia. Jika salah satu varian belum siap, gunakan satu banner yang kontrasnya aman pada kedua tema.

---

## 8. Technical Constraints and GitHub Compatibility

### 8.1 Platform Constraints

README wajib mematuhi aturan rendering GitHub:

- Gunakan GitHub Flavored Markdown.
- HTML hanya sebagai enhancement yang didukung dan disanitasi oleh GitHub.
- Jangan mengandalkan `<style>`, external CSS, JavaScript, event handler, iframe, atau custom web components.
- Jangan menambahkan script untuk membuat hover effect atau interaksi browser.
- Jangan mengasumsikan GitHub akan menjalankan file HTML lokal sebagai halaman website.
- Gunakan Markdown link dan image embed untuk navigasi dan visual.
- Gunakan relative path untuk aset dalam repository.
- Gunakan `<picture>` untuk theme-specific images apabila dibutuhkan.
- GIF dapat dipakai sebagai media animasi; SVG tidak boleh menjadi satu-satunya cara untuk menghadirkan animasi.

### 8.2 No Build System Required

Proyek ini tidak memerlukan:

- `package.json`
- Node.js
- React / Vue / Next.js
- Vite / Webpack
- Backend API
- Database
- Environment variables
- API secrets

Markdown dan aset visual merupakan output final.

### 8.3 External Dependencies

Minimalkan gambar dari layanan pihak ketiga. Apabila memakai badge eksternal (misalnya Shields.io) atau kartu statistik pihak ketiga:

- Pastikan endpoint benar dan masih aktif.
- Beri alt text.
- Pastikan README tetap dapat dipahami jika gambar eksternal gagal dimuat.
- Jangan mengirim token, credential, atau data privat ke layanan eksternal.
- Jangan membuat jumlah statistik atau rating secara manual.

### 8.4 GitHub Actions (Optional Only)

Versi pertama tidak membutuhkan GitHub Actions.

Jika nanti pemilik ingin menghasilkan contribution snake atau aset dinamis secara otomatis:

- Jadikan fitur fase lanjutan, bukan syarat rilis pertama.
- Periksa repository dan kode action yang digunakan.
- Gunakan permission sekecil mungkin.
- Jangan menambahkan secrets kecuali benar-benar diperlukan.
- Ikuti panduan keamanan GitHub Actions; prefer dependency lockfile atau full-length commit SHA untuk third-party actions.
- Jangan mengaktifkan workflow atau melakukan commit otomatis tanpa persetujuan pemilik.

---

## 9. Content Accuracy and Data Governance

### 9.1 Golden Rule

**Jangan mengarang informasi untuk membuat profil tampak lebih hebat.** Akurasi dan kredibilitas lebih penting daripada banyaknya isi.

### 9.2 Facts That May Be Used

Informasi berikut telah diberikan pemilik dan dapat menjadi dasar draft, dengan verifikasi akhir sebelum dipublikasikan:

- Username GitHub: `heyimflh`.
- Nama: Fakhri Abdullah.
- Mahasiswa S1 Informatika di Universitas Sebelas Maret (UNS), PSDKU Kebumen.
- Memiliki minat pada frontend development dan pengembangan produk digital.
- Proyek SIAGA telah memiliki live demo dan repository.
- SIAGA meraih Juara 1 SEFEST 2026 menurut informasi pemilik.
- Terpilih sebagai peserta Samsung Innovation Campus 2026 / SIC8 Indonesia menurut informasi pemilik.
- Mengembangkan atau mengeksplorasi proyek KosHub, NUSA RAYA 360, KELANA, dan ELOVIA dengan status yang berbeda.
- Teknologi yang pernah digunakan atau dipelajari meliputi C, Java, Python, JavaScript, TypeScript, HTML, CSS, Tailwind CSS, Firebase, Git, GitHub, Linux, dan Android Studio.
- Topik eksplorasi meliputi AI, IoT, Cybersecurity, Software Engineering, dan Numerical Computing.

### 9.3 Facts That Need Verification

Sebelum release, periksa:

- Status terkini setiap proyek.
- Repository URL dan apakah repository bersifat public.
- Demo URL dan apakah demo masih berfungsi.
- Role / kontribusi pemilik dalam setiap proyek.
- Stack aktual tiap repository.
- Wording resmi dan bukti pencapaian kompetisi.
- Status terkini Samsung Innovation Campus.
- LinkedIn URL, email publik, dan personal portfolio URL.
- Screenshot proyek yang akan dipakai.

### 9.4 Never Invent

Jangan mengarang:

- Email, LinkedIn, website pribadi, nomor telepon, atau lokasi spesifik.
- Jumlah pengguna, client, download, stars, forks, atau revenue.
- Persentase peningkatan performa atau dampak proyek.
- Job title, internship, pekerjaan, sertifikasi, dan pengalaman yang belum disebutkan.
- Level kemampuan seperti expert atau senior.
- Status completed / production-ready untuk proyek yang masih berjalan.

Jika informasi belum tersedia, hilangkan sementara atau tinggalkan catatan TODO di dokumen kerja, bukan di README publik.

---

## 10. Accessibility, Responsiveness, and Performance

### 10.1 Accessibility

- Setiap gambar wajib memiliki alt text yang bermakna.
- Jangan menyampaikan informasi penting hanya melalui warna atau gambar.
- Kontras teks pada banner harus cukup.
- Jangan menggunakan emoji sebagai pengganti seluruh label.
- Gunakan heading secara berurutan dan konsisten.
- Link harus memiliki label yang jelas seperti `View repository` atau `Live demo`.
- Hindari teks yang terlalu kecil pada banner atau project preview.

### 10.2 Responsiveness

Uji pada:

- Desktop / laptop.
- Tablet.
- Mobile narrow viewport.
- GitHub light theme.
- GitHub dark theme.

Karena README dirender oleh GitHub, jangan mencoba membuat breakpoint CSS sendiri. Gunakan layout satu kolom, gambar responsif, dan tabel sesedikit mungkin.

### 10.3 Performance

Target optimasi aset:

| Asset type | Target size |
|---|---:|
| Dark / light banner | Ideal < 500 KB each |
| Aurora GIF | Ideal < 1.5 MB |
| Project preview | Ideal < 250 KB each |
| Static icons | Ideal < 50 KB each |
| Total assets | Target < 4 MB |

Jika target ukuran tidak dapat dicapai tanpa mengorbankan kualitas, utamakan kualitas yang wajar dan hapus aset dekoratif yang tidak diperlukan.

---

## 11. Implementation Plan for Antigravity

Antigravity harus bekerja secara bertahap, memeriksa file terlebih dahulu, dan tidak langsung menimpa pekerjaan yang sudah ada.

### Phase 0 — Repository Audit

1. Periksa apakah workspace terhubung ke repository `heyimflh`.
2. Periksa branch aktif dan status Git working tree.
3. Periksa apakah `README.md` sudah ada dan apakah sudah tampil sebagai profile README.
4. Periksa file dan aset yang sudah ada.
5. Jangan menghapus atau mengganti file yang tidak relevan.
6. Buat ringkasan kondisi awal dan daftar informasi yang masih harus diverifikasi.

**Output:** repository audit dan rencana implementasi.

### Phase 1 — Content Blueprint

1. Susun copywriting README berdasarkan Section 5.
2. Verifikasi project link yang sudah diketahui.
3. Tandai informasi yang belum dapat diverifikasi.
4. Pilih 3–4 proyek terbaik berdasarkan readiness.
5. Pastikan tidak ada klaim yang dibuat-buat.

**Output:** struktur konten final sebelum styling.

### Phase 2 — Visual Asset Creation

1. Buat banner Midnight Aurora versi dark dan light.
2. Buat satu aurora loop GIF yang halus.
3. Buat static fallback untuk animasi.
4. Siapkan project preview hanya dari screenshot asli atau ilustrasi yang diberi konteks jelas.
5. Optimalkan aset sesuai Section 7 dan 10.

**Output:** seluruh aset lokal siap dipakai.

### Phase 3 — README Implementation

1. Buat atau perbarui `README.md`.
2. Implementasikan urutan section sesuai Section 5.
3. Gunakan Markdown sebagai struktur utama.
4. Gunakan HTML terbatas hanya bila memberi manfaat nyata.
5. Gunakan relative asset paths.
6. Pastikan README tetap dapat dibaca ketika gambar eksternal tidak tersedia.

**Output:** README versi pertama yang lengkap.

### Phase 4 — Visual and Content QA

1. Periksa rendering README melalui preview lokal jika tersedia.
2. Periksa hasil akhir di GitHub setelah perubahan tersedia di remote.
3. Uji dark mode dan light mode.
4. Uji desktop dan mobile.
5. Periksa link, gambar, alt text, dan penulisan.
6. Periksa ukuran GIF dan banner.
7. Periksa tidak ada HTML/CSS/JavaScript yang tidak didukung.
8. Periksa tidak ada informasi privat atau placeholder yang tertinggal.

**Output:** daftar QA dan perbaikan final.

### Phase 5 — Delivery and Handover

1. Sajikan daftar file yang dibuat atau diubah.
2. Jelaskan cara mengganti foto profil, bio, website, dan social links secara manual di GitHub Settings jika dibutuhkan.
3. Sajikan preview / screenshot hasil akhir jika tool mampu mengambilnya.
4. Berikan instruksi commit dan push.
5. Jangan push, merge, atau mengubah pengaturan akun tanpa perintah eksplisit dari pemilik.

**Output:** final README, assets, QA report, dan panduan penerapan.

---

## 12. Quality Assurance Checklist

### 12.1 Identity and Content

- [ ] Nama dan username benar.
- [ ] Role dan tagline konsisten.
- [ ] About Me singkat, natural, dan tidak berlebihan.
- [ ] Maksimal 3–4 proyek unggulan.
- [ ] Deskripsi proyek menjelaskan nilai / tujuan, bukan hanya nama.
- [ ] Setiap status proyek akurat.
- [ ] Stack sesuai implementasi aktual.
- [ ] Prestasi dan program menggunakan wording yang tepat.
- [ ] Kontak hanya menampilkan tautan yang telah diverifikasi.

### 12.2 Visual

- [ ] Midnight Aurora terlihat konsisten.
- [ ] Banner tidak terlalu ramai.
- [ ] Hierarki visual jelas.
- [ ] Aksen teal/emerald tidak berlebihan.
- [ ] README tidak berubah menjadi kumpulan badge.
- [ ] Animasi halus dan tidak mengganggu.
- [ ] Terdapat fallback statis.
- [ ] Tidak ada project screenshot palsu.

### 12.3 Technical

- [ ] Repository bernama `heyimflh`.
- [ ] Repository public.
- [ ] `README.md` berada di root.
- [ ] Relative image paths benar.
- [ ] Semua gambar dapat dimuat dari GitHub.
- [ ] Alt text tersedia.
- [ ] Tidak ada JavaScript atau CSS custom yang tidak didukung.
- [ ] Tidak ada link rusak.
- [ ] Tidak ada secret, token, atau data pribadi.
- [ ] Tidak ada file besar yang tidak diperlukan.

### 12.4 Final Review

- [ ] Desktop light mode diperiksa.
- [ ] Desktop dark mode diperiksa.
- [ ] Mobile diperiksa.
- [ ] Semua perubahan Git telah ditinjau.
- [ ] Tidak ada file tak terkait yang terubah.
- [ ] Pemilik telah menyetujui hasil akhir sebelum publikasi.

---

## 13. Definition of Done

Implementasi dianggap selesai hanya ketika seluruh kondisi berikut terpenuhi:

1. README final berada pada repository profile yang benar.
2. Seluruh section inti telah diisi dengan konten yang akurat.
3. Minimal tiga project entry yang layak ditampilkan tersedia, atau jumlah lebih sedikit dengan alasan yang jelas.
4. Banner sesuai desain Midnight Aurora dan asetnya teroptimasi.
5. Satu animasi dekoratif utama berfungsi, atau sengaja dihilangkan bila kualitas/performa tidak memenuhi standar.
6. Theme-aware banner digunakan bila kedua varian telah siap.
7. Tampilan desktop/mobile dan light/dark telah diperiksa.
8. Link dan media telah diverifikasi.
9. Tidak ada klaim, URL, kontak, atau angka yang dikarang.
10. Pemilik menerima ringkasan perubahan dan instruksi publikasi.

---

## 14. Instructions for Antigravity Agent

Bagian ini adalah instruksi operasional. Antigravity harus memperlakukan keseluruhan PRD ini sebagai **single source of truth** untuk proyek.

### 14.1 Mandatory Rules

1. Baca `PRD.md` sampai selesai sebelum mengubah file.
2. Mulai dengan repository audit dan implementation plan.
3. Jangan langsung mengubah atau menghapus file sebelum memahami struktur repository.
4. Jangan menggunakan template GitSkins, generator profile README, atau template jadi lain.
5. Bangun desain dan konten secara mandiri berdasarkan PRD ini.
6. Jangan membuat website atau framework frontend; output utama adalah Markdown dan aset gambar.
7. Jangan mengarang fakta, URL, kontak, prestasi, status proyek, atau metrik.
8. Tandai informasi yang belum tersedia dan jangan publikasikan placeholder.
9. Jangan mengubah repository lain.
10. Jangan melakukan push, merge, atau publikasi tanpa persetujuan eksplisit pemilik.
11. Pertahankan file yang tidak relevan dan tampilkan diff sebelum finalisasi.
12. Utamakan keterbacaan, kualitas karya, maintainability, dan akurasi di atas dekorasi.

### 14.2 Expected Deliverables

- `README.md` — final GitHub Profile README.
- `assets/banner-dark.png` — dark banner.
- `assets/banner-light.png` — light banner, apabila dibuat.
- `assets/aurora-loop.gif` — subtle animation.
- `assets/aurora-static.png` — static fallback.
- `assets/projects/*` — preview proyek yang disetujui.
- QA summary — ringkasan pengujian dan hal yang masih perlu verifikasi.

### 14.3 Suggested First Prompt for Antigravity

Salin prompt berikut ketika membuka workspace repository `heyimflh` di Antigravity:

```text
Read the entire PRD.md first. Treat it as the single source of truth for this project.

I want to build my GitHub Profile README independently, without using GitSkins or any pre-made README generator. The visual direction is MIDNIGHT AURORA: premium, clean, cinematic, modern, and minimal, with midnight navy, aurora teal, and emerald accents. Add only subtle, tasteful animation.

IMPORTANT PLATFORM CONSTRAINT:
This is a GitHub Profile README, not a normal website. Use GitHub Flavored Markdown and only GitHub-supported HTML. Do not build React, Next.js, a web app, custom CSS, JavaScript interactions, or a backend. The final deliverable must be a README.md plus optimized local visual assets.

Work in phases:
1. Audit the current repository, branch, files, README, and git status. Do not overwrite or delete anything yet.
2. Produce a concise content audit and implementation plan. Identify every fact, project status, URL, or contact detail that still needs verification.
3. Prepare the README content structure and project selection based on the PRD.
4. Create the Midnight Aurora assets, including a dark/light banner pair when practical, one subtle aurora GIF, a static fallback, and only verified project previews.
5. Implement README.md using relative asset paths and accessible alt text.
6. Review the result for mobile readability, light/dark theme support, broken links, missing images, unsupported HTML, excessive animation, and inaccurate claims.
7. Show me the file changes, preview, QA results, and any unresolved items.

Do not invent my LinkedIn URL, email, personal portfolio URL, project metrics, project completion status, or achievements. Do not claim that a project is production-ready unless the repository or I confirm it. Do not add unverified project screenshots. Do not push, merge, or publish changes until I explicitly approve them.

First, complete Phase 0 only and show me the audit plus the implementation plan. Wait for my review before making broad changes.
```

---

## 15. References and Platform Documentation

Use official documentation as the source for GitHub rendering and Antigravity workflow behavior. Re-check these pages if platform behavior changes.

- [GitHub Docs — Managing your profile README](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)
- [GitHub Docs — About your profile](https://docs.github.com/en/account-and-profile/concepts/personal-profile)
- [GitHub Docs — Quickstart for writing on GitHub](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github)
- [GitHub Docs — Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
- [GitHub Docs — About README files](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [GitHub Docs — Secure use reference for GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [Google Antigravity Docs — Rules](https://antigravity.google/docs/rules/)
- [Google Antigravity Docs — Artifacts](https://antigravity.google/docs/artifacts/)

---

## 16. Final Product Principle

> **A strong developer profile is not the one with the most animations, badges, or statistics. It is the one that makes identity, skills, and real work easy to understand—and makes visitors want to explore the projects behind it.**

Build the profile to be memorable, but let the work speak louder than the decoration.
