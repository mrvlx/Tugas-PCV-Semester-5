# PCV TUGAS SEMESTER 5
| | |
|---|---|
| **Nama** | Reidita Eirene Anastasia Katampuge |
| **NRP** | 5024241001 |

## PCV - Pengolahan Citra dan Video
Menggunakan bahasa pemrograman Python dengan library OpenCV dan NumPy. Disarankan menggunakan VSCode atau Spyder.

### Fungsi Dasar OpenCV
- `cv2.imread` = membaca citra dari file
- `cv2.imshow` = menampilkan citra ke layar
- `cv2.waitKey` = menunggu tombol ditekan
- `cv2.destroyAllWindows` = menutup semua jendela
- `cv2.VideoCapture` = mengakses webcam

---

## TUGAS

### 1-Intro
Program dasar pengolahan citra dan video yang berisi:

1. **Read & Show Image**  
   Membaca dan menampilkan citra menggunakan `cv2.imread` dan `cv2.imshow`

2. **Filter Warna Citra (BGR)**  
   - Filter Merah: kanal Blue=0, Green=0, Red dipertahankan
   - Filter Hijau: kanal Blue=0, Red=0, Green dipertahankan  
   - Filter Biru: kanal Green=0, Red=0, Blue dipertahankan
   - **Implementasi**: NumPy slicing manual `img[:, :, kanal] = 0`

3. **Filter Warna Video (Webcam)**  
   - Real-time filtering pada webcam
   - Interaksi keyboard: `m`=merah, `h`=hijau, `b`=biru, `q`=quit
   - Tampilan side-by-side: asli vs filter
   - **Implementasi**: Pipeline dengan `cv2.VideoCapture` dan NumPy

#### Output

**Foto Asli**

<img src="Output/1-intro/foto aseli.png" width="400">

**Filter Warna Citra (BGR)**

| Merah | Hijau | Biru |
|---|---|---|
| <img src="Output/1-intro/output filter warna merah.png" width="250"> | <img src="Output/1-intro/output filter warna hijau.png" width="250"> | <img src="Output/1-intro/output filter warna biru.png" width="250"> |

**Filter Warna Video (Webcam)**

| Mode Merah | Mode Hijau | Mode Biru |
|---|---|---|
| <img src="Output/1-intro/Filter video merah.png" width="250"> | <img src="Output/1-intro/Filter video hijau.png" width="250"> | <img src="Output/1-intro/Filter video biru.png" width="250"> |

---
 
### 2-TI-EQ (Transformasi Intensitas & Ekualisasi Histogram)
Program pengolahan citra grayscale yang berisi:
 
1. **Transformasi Intensitas (manual, tanpa `cv2.LUT`)**
   - **Negatif**: `s = 255 - r`
   - **Logaritmik**: `s = c * log(1 + r)`
   - **Gamma Correction**: `s = 255 * (r/255)^gamma` (gamma 0.4 = lebih terang, gamma 2.5 = lebih gelap)
   - **Contrast Stretching**: pemetaan 3 ruas linear dengan titik kontrol `(r1, s1)` dan `(r2, s2)`
   - **Thresholding**: binerisasi manual dengan `np.where(img >= 128, 255, 0)`
2. **Ekualisasi Histogram (manual, tanpa `cv2.equalizeHist`)**
   - Hitung histogram dengan loop manual
   - Hitung PDF (probabilitas) dan CDF (distribusi kumulatif)
   - Bentuk LUT pemetaan `sk = round((L-1) * CDF)`
   - Terapkan LUT ke citra asli
   - Bandingkan histogram sebelum vs sesudah ekualisasi
3. **Visualisasi**
   - Grid 3x3 menampilkan semua hasil transformasi + histogram menggunakan `matplotlib`
#### Output
 
<img src="Output/2-ti-eq.py/ini pcv2.png" width="700">

---

### 3-Filter-Spasial
Program filter spasial pada citra grayscale yang berisi:

1. **Kernel Manual (tanpa `cv2.getGaussianKernel`, `cv2.Sobel`, dll)**
   - **Mean 3x3**: semua bobot `1/9`
   - **Gaussian 3x3**: bobot `[[1,2,1],[2,4,2],[1,2,1]] / 16`
   - **Sobel X & Sobel Y**: deteksi tepi arah horizontal dan vertikal
   - **Laplacian**: `[[0,1,0],[1,-4,1],[0,1,0]]`, deteksi tepi orde dua
   - **Sharpening**: `[[0,-1,0],[-1,5,-1],[0,-1,0]]` (identitas dikurangi Laplacian)
2. **Fungsi Filter Manual (tanpa `cv2.filter2D` / `cv2.medianBlur`)**
   - **Korelasi**: zero padding, lalu jumlahkan citra yang digeser dikali bobot kernel (loop hanya sebanyak elemen kernel, sisanya operasi vektor NumPy)
   - **Median**: padding `edge`, tumpuk 9 citra geseran, lalu ambil median per piksel dengan `np.median`
   - **Magnitudo Sobel**: `sqrt(Gx² + Gy²)`
   - **Normalisasi**: hasil deteksi tepi diskalakan ke 0–255 agar terlihat jelas
3. **Visualisasi**
   - Grid 3x3: Asli, Mean, Gaussian, Median, Sobel X, Sobel Y, Magnitudo Sobel, Laplacian, Sharpened

#### Output

<img src="Output/3-filter-spasial/Figure_1.png" width="700">

---

### 4-Model-Warna
Program konversi model warna yang seluruhnya dihitung manual (tanpa `cv2.cvtColor`), berisi:

1. **Persiapan**
   - Citra dibaca sebagai BGR lalu dibalik ke RGB dengan slicing `img[:, :, ::-1]`
   - Nilai dinormalisasi ke rentang 0–1 agar sesuai dengan rumus teori
2. **RGB → CMYK**
   - `K = 1 - max(R, G, B)`
   - `C = (1 - K - R) / (1 - K)`, begitu juga M (dari G) dan Y (dari B)
   - Penanganan pembagian nol pada piksel hitam pekat
3. **RGB → HSV**
   - `V = max(R, G, B)`, `S = (max - min) / max`
   - Hue dihitung per sektor tergantung kanal mana yang paling besar (R, G, atau B)
4. **RGB → HSI**
   - `I = (R + G + B) / 3`, `S = 1 - 3·min(R, G, B) / (R + G + B)`
   - Hue memakai rumus `arccos` (`θ` jika `B ≤ G`, `360° - θ` jika `B > G`)
5. **Konversi Balik (Verifikasi)**
   - CMYK → RGB, HSV → RGB, dan HSI → RGB dihitung kembali secara manual
   - Galat maksimum terhadap citra asli dicetak ke terminal (idealnya ≈ 0)
6. **Visualisasi**
   - Grid 4x4: baris RGB (asli + kanal R, G, B), baris CMYK (C, M, Y, K), baris HSV (H, S, V + hasil balik), baris HSI (H, S, I + hasil balik)
   - Hue (0–360°) dinormalisasi ke 0–255 agar dapat ditampilkan sebagai grayscale

#### Output

<img src="Output/4-model-warna/Figure_1.png" width="700">

---

### 5-Morphology
Program operasi morfologi pada citra biner yang berisi:

1. **Binerisasi Manual**
   - `np.where(img >= 128, 255, 0)`, karena efek morfologi paling jelas terlihat pada citra biner
2. **Structuring Element (SE) Manual**
   - Kotak 3x3 dan kotak 5x5 (matriks 0/1, hanya posisi bernilai 1 yang dipakai)
3. **Operasi Morfologi Manual (tanpa `cv2.erode` / `cv2.dilate` / `cv2.morphologyEx`)**
   - **Erosi**: nilai minimum tetangga yang terkena SE (objek putih menyusut)
   - **Dilasi**: nilai maksimum tetangga yang terkena SE (objek putih melebar)
   - **Opening**: erosi lalu dilasi, membuang bintik putih kecil
   - **Closing**: dilasi lalu erosi, menambal lubang hitam kecil
   - **Gradien Morfologi**: `dilasi - erosi`, menghasilkan tepi objek
   - **Implementasi**: tumpuk citra geseran sesuai SE lalu ambil `min`/`max`; padding diisi 255 untuk erosi dan 0 untuk dilasi agar tepi citra tidak rusak
4. **Verifikasi Sifat Morfologi** (dicetak ke terminal)
   - Jumlah piksel putih pada citra biner, hasil erosi, dan hasil dilasi
   - Sifat `erosi ≤ biner ≤ dilasi`
   - Opening dan closing bersifat idempoten (diterapkan dua kali hasilnya sama)
5. **Visualisasi**
   - Grid 3x3: Asli, Biner, Erosi 3x3, Dilasi 3x3, Opening 3x3, Closing 3x3, Erosi 5x5, Dilasi 5x5, Gradien

> **Catatan:** pada citra ini latar belakangnya putih dan garisnya hitam, sehingga erosi justru membuat garis hitam terlihat lebih tebal, sedangkan dilasi membuat garis hitam menipis atau hilang. SE 5x5 memberi efek yang lebih kuat dibanding 3x3.

#### Output

<img src="Output/5-morphology/Figure_23.png" width="700">

---

## Cara Menjalankan

Install library yang dibutuhkan:

```bash
pip install opencv-python numpy matplotlib
```

Jalankan dari **root folder repository** (karena `1-Intro.py` dan `2-ti-eq.py` membaca gambar dari path relatif `Tugas Live Code/image.png`):

```bash
python "Tugas Live Code/1-Intro.py"
python "Tugas Live Code/2-ti-eq.py"
python "Tugas Live Code/3-filter-spasial.py"
python "Tugas Live Code/4-model-warna.py"
python "Tugas Live Code/5-morphology.py"
```

Script 3–5 mencari `image.png` otomatis di folder script, jadi bisa dijalankan dari folder mana saja.

## Struktur Folder

```
Tugas-PCV-Semester-5/
├── README.md
├── Tugas Live Code/
│   ├── image.png
│   ├── 1-Intro.py
│   ├── 2-ti-eq.py
│   ├── 3-filter-spasial.py
│   ├── 4-model-warna.py
│   └── 5-morphology.py
└── Output/
    ├── 1-intro/
    ├── 2-ti-eq.py/
    ├── 3-filter-spasial/
    ├── 4-model-warna/
    └── 5-morphology/
```