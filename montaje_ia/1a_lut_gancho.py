"""LUT que acerca el gancho a la luz y los colores del CTA (medidas de cara, vestido y pelo de Kari, ver analiza.py).
La corrección azulada del vestido se aplica solo a píxeles poco saturados, para no enfriar la piel."""
import pathlib, numpy as np, cv2
W = pathlib.Path(__file__).parent / "work"; N = 33
g = np.linspace(0, 1, N, dtype=np.float32)
b, gg, r = np.meshgrid(g, g, g, indexing="ij")
rgb = np.stack([r, gg, b], -1).reshape(-1, 1, 3)
lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
Ln = np.interp(L, [0, 2, 14, 25, 39, 46, 53, 66, 80, 92, 100], [0, 6.5, 24, 42, 62, 72, 83, 87.5, 91.5, 96, 100]).astype(np.float32)
croma = np.hypot(A, B); neutro = np.clip((22 - croma) / 10, 0, 1) * np.clip((L - 30) / 18, 0, 1) * np.clip((96 - L) / 14, 0, 1)
da = np.interp(L, [0, 3, 14, 39, 60, 100], [0, 0.3, 1.0, 2.4, 1.0, 0]) * (1 - neutro) + neutro * -2.2
db = np.interp(L, [0, 3, 14, 39, 60, 100], [0, 2.2, 1.6, 0.8, 0.4, 0]) * (1 - neutro) + neutro * -8.5
lab = np.stack([Ln, A + da, B + db], -1).astype(np.float32)
out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1).reshape(-1, 3)
with open(W / "gancho_como_cta.cube", "w") as f:
    f.write(f"LUT_3D_SIZE {N}\n"); f.writelines(f"{x:.5f} {y:.5f} {z:.5f}\n" for x, y, z in out)
print("LUT lista")
