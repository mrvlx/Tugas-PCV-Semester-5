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

# fungsi buat rapikan hasil: bulatin setengah ke atas, clip 0-255, jadiin uint8
def rapikan(citra):
    return np.clip(np.floor(citra + 0.5), 0, 255).astype(np.uint8)

# 2. Definisi kernel manual (ga pake cv2.getGaussianKernel dll)
# ---Smoothing---
kernel_mean = np.ones((3, 3), np.float64) / 9.0

kernel_gaussian = np.array([[1, 2, 1],
                            [2, 4, 2],
                            [1, 2, 1]], np.float64) / 16.0

# ---Deteksi tepi---
kernel_sobel_x = np.array([[-1, 0, 1],
                           [-2, 0, 2],
                           [-1, 0, 1]], np.float64)

kernel_sobel_y = np.array([[-1, -2, -1],
                           [ 0,  0,  0],
                           [ 1,  2,  1]], np.float64)

kernel_laplacian = np.array([[ 0,  1, 0],
                             [ 1, -4, 1],
                             [ 0,  1, 0]], np.float64)

# ---Sharpening--- (identitas dikurang laplacian)
kernel_sharpen = np.array([[ 0, -1,  0],
                           [-1,  5, -1],
                           [ 0, -1,  0]], np.float64)

# 3. Fungsi filter manual
# korelasi: padding zero, lalu jumlahkan geseran citra dikali bobot kernel
# (loop cuma 9x seukuran kernel, sisanya operasi numpy vektor -> ringan)
def korelasi(citra, kernel):
    kh, kw = kernel.shape
    ph, pw = kh // 2, kw // 2
    padded = np.pad(citra.astype(np.float64), ((ph, ph), (pw, pw)), mode="constant")
    hasil = np.zeros(citra.shape, dtype=np.float64)
    for i in range(kh):
        for j in range(kw):
            hasil += kernel[i, j] * padded[i:i + citra.shape[0], j:j + citra.shape[1]]
    return hasil

# median: ambil median dari tumpukan 9 citra geseran (ga pake cv2.medianBlur)
def median_filter(citra, ukuran=3):
    p = ukuran // 2
    padded = np.pad(citra, ((p, p), (p, p)), mode="edge")
    tumpukan = [padded[i:i + citra.shape[0], j:j + citra.shape[1]]
                for i in range(ukuran) for j in range(ukuran)]
    return np.median(np.dstack(tumpukan), axis=2)

# normalisasi ke 0-255 biar hasil filter tepi kelihatan jelas di plot
def normalisasi(citra):
    c = citra - citra.min()
    maks = c.max()
    return 255.0 * c / maks if maks > 0 else c

# 4. Terapkan filter
hasil_mean     = rapikan(korelasi(img, kernel_mean))
hasil_gaussian = rapikan(korelasi(img, kernel_gaussian))
hasil_median   = rapikan(median_filter(img, 3))

sobel_x = korelasi(img, kernel_sobel_x)
sobel_y = korelasi(img, kernel_sobel_y)
hasil_sobel_mag = rapikan(normalisasi(np.sqrt(sobel_x**2 + sobel_y**2)))
hasil_laplacian = rapikan(normalisasi(np.abs(korelasi(img, kernel_laplacian))))
hasil_sharpen   = rapikan(korelasi(img, kernel_sharpen))

# 5. Tampilkan hasil
plt.figure(figsize=(18, 12))

plt.subplot(3, 3, 1), plt.imshow(img, cmap='gray'), plt.title('Asli'), plt.axis('off')
plt.subplot(3, 3, 2), plt.imshow(hasil_mean, cmap='gray'), plt.title('Mean 3x3'), plt.axis('off')
plt.subplot(3, 3, 3), plt.imshow(hasil_gaussian, cmap='gray'), plt.title('Gaussian 3x3'), plt.axis('off')

plt.subplot(3, 3, 4), plt.imshow(hasil_median, cmap='gray'), plt.title('Median 3x3'), plt.axis('off')
plt.subplot(3, 3, 5), plt.imshow(sobel_x, cmap='gray'), plt.title('Sobel X'), plt.axis('off')
plt.subplot(3, 3, 6), plt.imshow(sobel_y, cmap='gray'), plt.title('Sobel Y'), plt.axis('off')

plt.subplot(3, 3, 7), plt.imshow(hasil_sobel_mag, cmap='gray'), plt.title('Magnitudo Sobel'), plt.axis('off')
plt.subplot(3, 3, 8), plt.imshow(hasil_laplacian, cmap='gray'), plt.title('Laplacian'), plt.axis('off')
plt.subplot(3, 3, 9), plt.imshow(hasil_sharpen, cmap='gray'), plt.title('Sharpened'), plt.axis('off')

plt.tight_layout()
plt.show()