import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# 1. Baca gambar (cari image.png di folder script atau satu level di atasnya)
BASE = Path(__file__).resolve().parent
path_gambar = next((p for p in (BASE / "image.png", BASE.parent / "image.png") if p.exists()), None)
if path_gambar is None:
    raise FileNotFoundError("image.png tidak ditemukan di folder script maupun folder parent.")

img = cv2.imread(str(path_gambar), cv2.IMREAD_GRAYSCALE)
print(f"Shape: {img.shape}, Dtype: {img.dtype}")

# 2. Binarisasi manual (efek morfologi paling jelas dilihat di citra biner)
biner = np.where(img >= 128, 255, 0).astype(np.uint8)

# 3. Structuring Element (SE) manual: matriks 0/1, yang dipakai cuma posisi bernilai 1
se_3x3 = np.ones((3, 3), np.uint8)   # kotak 3x3
se_5x5 = np.ones((5, 5), np.uint8)   # kotak 5x5, efeknya lebih kuat

# 4. Fungsi morfologi manual (ga pake cv2.erode / cv2.dilate)
# erosi  = minimum tetangga yang kena SE (objek menyusut, lubang melebar)
# dilasi = maksimum tetangga yang kena SE (objek melebar, lubang kecil menutup)
# trik: tumpuk citra geseran sesuai SE, lalu min/max sepanjang tumpukan
# (loop cuma seukuran kernel, sisanya numpy vektor -> ringan)
def morfologi(citra, se, mode):
    kh, kw = se.shape
    ph, pw = kh // 2, kw // 2
    # padding: erosi diisi 255, dilasi diisi 0, biar tepi citra ga rusak gara-gara padding
    nilai_pad = 255 if mode == "erosi" else 0
    padded = np.pad(citra, ((ph, ph), (pw, pw)), mode="constant", constant_values=nilai_pad)
    tumpukan = [padded[i:i + citra.shape[0], j:j + citra.shape[1]]
                for i in range(kh) for j in range(kw) if se[i, j] == 1]
    tumpukan = np.dstack(tumpukan)
    return tumpukan.min(axis=2) if mode == "erosi" else tumpukan.max(axis=2)

def erosi(citra, se):
    return morfologi(citra, se, "erosi")

def dilasi(citra, se):
    return morfologi(citra, se, "dilasi")

def opening(citra, se):
    return dilasi(erosi(citra, se), se)   # erosi dulu baru dilasi: buang bintik putih kecil

def closing(citra, se):
    return erosi(dilasi(citra, se), se)   # dilasi dulu baru erosi: tambal lubang hitam kecil

# 5. Terapkan operasi
hasil_erosi    = erosi(biner, se_3x3)
hasil_dilasi   = dilasi(biner, se_3x3)
hasil_opening  = opening(biner, se_3x3)
hasil_closing  = closing(biner, se_3x3)
hasil_erosi_5  = erosi(biner, se_5x5)
hasil_dilasi_5 = dilasi(biner, se_5x5)

# gradien morfologi: dilasi - erosi = tepi objek (aman uint8 karena dilasi >= erosi)
hasil_gradien = hasil_dilasi - hasil_erosi

# 6. Verifikasi sifat morfologi (buat laporan)
print(f"Piksel putih -> biner: {np.count_nonzero(biner)}, "
      f"erosi: {np.count_nonzero(hasil_erosi)}, dilasi: {np.count_nonzero(hasil_dilasi)}")
print(f"Sifat erosi <= biner <= dilasi : {bool(np.all(hasil_erosi <= biner) and np.all(biner <= hasil_dilasi))}")
print(f"Opening idempoten : {np.array_equal(opening(hasil_opening, se_3x3), hasil_opening)}")
print(f"Closing idempoten : {np.array_equal(closing(hasil_closing, se_3x3), hasil_closing)}")

# 7. Tampilkan hasil
plt.figure(figsize=(18, 12))

plt.subplot(3, 3, 1), plt.imshow(img, cmap='gray'), plt.title('Asli'), plt.axis('off')
plt.subplot(3, 3, 2), plt.imshow(biner, cmap='gray'), plt.title('Biner (t=128)'), plt.axis('off')
plt.subplot(3, 3, 3), plt.imshow(hasil_erosi, cmap='gray'), plt.title('Erosi 3x3'), plt.axis('off')

plt.subplot(3, 3, 4), plt.imshow(hasil_dilasi, cmap='gray'), plt.title('Dilasi 3x3'), plt.axis('off')
plt.subplot(3, 3, 5), plt.imshow(hasil_opening, cmap='gray'), plt.title('Opening 3x3'), plt.axis('off')
plt.subplot(3, 3, 6), plt.imshow(hasil_closing, cmap='gray'), plt.title('Closing 3x3'), plt.axis('off')

plt.subplot(3, 3, 7), plt.imshow(hasil_erosi_5, cmap='gray'), plt.title('Erosi 5x5'), plt.axis('off')
plt.subplot(3, 3, 8), plt.imshow(hasil_dilasi_5, cmap='gray'), plt.title('Dilasi 5x5'), plt.axis('off')
plt.subplot(3, 3, 9), plt.imshow(hasil_gradien, cmap='gray'), plt.title('Gradien (Dilasi - Erosi)'), plt.axis('off')

plt.tight_layout()
plt.show()