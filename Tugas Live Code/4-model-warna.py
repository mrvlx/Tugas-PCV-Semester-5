import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# 1. Baca gambar (cari image.png di folder script atau satu level di atasnya)
BASE = Path(__file__).resolve().parent
path_gambar = next((p for p in (BASE / "image.png", BASE.parent / "image.png") if p.exists()), None)
if path_gambar is None:
    raise FileNotFoundError("image.png tidak ditemukan di folder script maupun folder parent.")

img_bgr = cv2.imread(str(path_gambar), cv2.IMREAD_COLOR)  # OpenCV bacanya BGR
img = img_bgr[:, :, ::-1]                                 # BGR -> RGB manual (ga pake cv2.cvtColor)
print(f"Shape: {img.shape}, Dtype: {img.dtype}")

# kerja di float 0-1 biar rumusnya persis kayak di teori (Gonzalez)
rgb = img.astype(np.float64) / 255.0
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]

# fungsi buat rapikan hasil: bulatin setengah ke atas, clip 0-255, jadiin uint8
def rapikan(citra):
    return np.clip(np.floor(citra + 0.5), 0, 255).astype(np.uint8)

# channel 0-1 -> grayscale uint8 buat ditampilkan
def abu(x):
    return rapikan(255.0 * x)

# 2. Konversi RGB -> CMYK (manual)
K = 1.0 - np.max(rgb, axis=2)               # black = komplemen channel paling terang
sisa = 1.0 - K                              # = max(R,G,B)
sisa_aman = np.where(sisa > 0, sisa, 1.0)   # biar ga bagi nol di piksel hitam pekat
C = (sisa - R) / sisa_aman
M = (sisa - G) / sisa_aman
Y = (sisa - B) / sisa_aman

# 3. Konversi RGB -> HSV (manual)
maks = np.max(rgb, axis=2)
mini = np.min(rgb, axis=2)
delta = maks - mini

V = maks                                    # value = channel paling terang
maks_aman = np.where(maks > 0, maks, 1.0)
S_hsv = np.where(maks > 0, delta / maks_aman, 0.0)

# hue dihitung per-sektor, tergantung channel siapa yang paling besar
H_hsv = np.zeros_like(maks)
ada_warna = delta > 0                       # piksel abu-abu (delta=0) hue-nya 0
mR = ada_warna & (maks == R)
mG = ada_warna & ~mR & (maks == G)
mB = ada_warna & ~mR & ~mG
H_hsv[mR] = (60.0 * ((G[mR] - B[mR]) / delta[mR])) % 360.0
H_hsv[mG] = 60.0 * ((B[mG] - R[mG]) / delta[mG] + 2.0)
H_hsv[mB] = 60.0 * ((R[mB] - G[mB]) / delta[mB] + 4.0)

# 4. Konversi RGB -> HSI (manual)
I = (R + G + B) / 3.0                       # intensity = rata-rata
jumlah = R + G + B
jumlah_aman = np.where(jumlah > 0, jumlah, 1.0)
S_hsi = np.where(jumlah > 0, 1.0 - 3.0 * mini / jumlah_aman, 0.0)

# hue HSI pake rumus arccos (beda rumus sama HSV, hasil mirip tapi ga identik)
num = 0.5 * ((R - G) + (R - B))
den = np.sqrt(np.maximum((R - G)**2 + (R - B) * (G - B), 0.0))
den_aman = np.where(den > 0, den, 1.0)
theta = np.degrees(np.arccos(np.clip(num / den_aman, -1.0, 1.0)))
H_hsi = np.where(B <= G, theta, 360.0 - theta)
H_hsi = np.where(den > 0, H_hsi, 0.0)       # piksel abu-abu hue-nya 0

# 5. Konversi balik (buat verifikasi konversinya bener)
def cmyk_ke_rgb(C, M, Y, K):
    sisa = 1.0 - K
    return np.dstack(((1.0 - C) * sisa, (1.0 - M) * sisa, (1.0 - Y) * sisa))

def hsv_ke_rgb(H, S, V):
    c = V * S
    Hp = H / 60.0
    x = c * (1.0 - np.abs(Hp % 2.0 - 1.0))
    m = V - c
    nol = np.zeros_like(H)
    sektor = np.floor(Hp).astype(int) % 6
    kondisi = [sektor == i for i in range(6)]
    Rp = np.select(kondisi, [c, x, nol, nol, x, c])
    Gp = np.select(kondisi, [x, c, c, x, nol, nol])
    Bp = np.select(kondisi, [nol, nol, x, c, c, x])
    return np.dstack((Rp + m, Gp + m, Bp + m))

def hsi_ke_rgb(H, S, I):
    Hr = np.radians(H)
    R2 = np.zeros_like(H); G2 = np.zeros_like(H); B2 = np.zeros_like(H)
    sudut60 = np.radians(60.0)

    m = Hr < np.radians(120.0)              # sektor RG
    B2[m] = I[m] * (1.0 - S[m])
    R2[m] = I[m] * (1.0 + S[m] * np.cos(Hr[m]) / np.cos(sudut60 - Hr[m]))
    G2[m] = 3.0 * I[m] - (R2[m] + B2[m])

    m = (Hr >= np.radians(120.0)) & (Hr < np.radians(240.0))  # sektor GB
    h = Hr[m] - np.radians(120.0)
    R2[m] = I[m] * (1.0 - S[m])
    G2[m] = I[m] * (1.0 + S[m] * np.cos(h) / np.cos(sudut60 - h))
    B2[m] = 3.0 * I[m] - (R2[m] + G2[m])

    m = Hr >= np.radians(240.0)             # sektor BR
    h = Hr[m] - np.radians(240.0)
    G2[m] = I[m] * (1.0 - S[m])
    B2[m] = I[m] * (1.0 + S[m] * np.cos(h) / np.cos(sudut60 - h))
    R2[m] = 3.0 * I[m] - (G2[m] + B2[m])

    return np.clip(np.dstack((R2, G2, B2)), 0.0, 1.0)

balik_cmyk = cmyk_ke_rgb(C, M, Y, K)
balik_hsv  = hsv_ke_rgb(H_hsv, S_hsv, V)
balik_hsi  = hsi_ke_rgb(H_hsi, S_hsi, I)

# galat harusnya ~0 kalau konversinya bener
print(f"Galat maks RGB->CMYK->RGB: {np.max(np.abs(rgb - balik_cmyk)) * 255.0:.6f}")
print(f"Galat maks RGB->HSV->RGB : {np.max(np.abs(rgb - balik_hsv)) * 255.0:.6f}")
print(f"Galat maks RGB->HSI->RGB : {np.max(np.abs(rgb - balik_hsi)) * 255.0:.6f}")

# 6. Tampilkan hasil (hue 0-360 dinormalisasi ke 0-255 biar keliatan)
plt.figure(figsize=(18, 14))

# baris 1: RGB
plt.subplot(4, 4, 1), plt.imshow(img), plt.title('Asli (RGB)'), plt.axis('off')
plt.subplot(4, 4, 2), plt.imshow(img[..., 0], cmap='gray'), plt.title('Kanal R'), plt.axis('off')
plt.subplot(4, 4, 3), plt.imshow(img[..., 1], cmap='gray'), plt.title('Kanal G'), plt.axis('off')
plt.subplot(4, 4, 4), plt.imshow(img[..., 2], cmap='gray'), plt.title('Kanal B'), plt.axis('off')

# baris 2: CMYK
plt.subplot(4, 4, 5), plt.imshow(abu(C), cmap='gray'), plt.title('CMYK - Cyan'), plt.axis('off')
plt.subplot(4, 4, 6), plt.imshow(abu(M), cmap='gray'), plt.title('CMYK - Magenta'), plt.axis('off')
plt.subplot(4, 4, 7), plt.imshow(abu(Y), cmap='gray'), plt.title('CMYK - Yellow'), plt.axis('off')
plt.subplot(4, 4, 8), plt.imshow(abu(K), cmap='gray'), plt.title('CMYK - Black'), plt.axis('off')

# baris 3: HSV
plt.subplot(4, 4, 9), plt.imshow(abu(H_hsv / 360.0), cmap='gray'), plt.title('HSV - Hue'), plt.axis('off')
plt.subplot(4, 4, 10), plt.imshow(abu(S_hsv), cmap='gray'), plt.title('HSV - Saturation'), plt.axis('off')
plt.subplot(4, 4, 11), plt.imshow(abu(V), cmap='gray'), plt.title('HSV - Value'), plt.axis('off')
plt.subplot(4, 4, 12), plt.imshow(rapikan(255.0 * balik_hsv)), plt.title('RGB dari HSV (balik)'), plt.axis('off')

# baris 4: HSI
plt.subplot(4, 4, 13), plt.imshow(abu(H_hsi / 360.0), cmap='gray'), plt.title('HSI - Hue'), plt.axis('off')
plt.subplot(4, 4, 14), plt.imshow(abu(S_hsi), cmap='gray'), plt.title('HSI - Saturation'), plt.axis('off')
plt.subplot(4, 4, 15), plt.imshow(abu(I), cmap='gray'), plt.title('HSI - Intensity'), plt.axis('off')
plt.subplot(4, 4, 16), plt.imshow(rapikan(255.0 * balik_hsi)), plt.title('RGB dari HSI (balik)'), plt.axis('off')

plt.tight_layout()
plt.show()