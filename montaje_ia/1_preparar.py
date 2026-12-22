"""Voz (sin silencios, 1,1x, cadena de voz, -13,8 LUFS) y placas de Kari con cámara que sigue la cara (1080x1920, 24 fps, sin audio).
Los originales de Brutos solo se leen. Python del sistema."""
import json, pathlib, re, subprocess, wave
import numpy as np, cv2, mediapipe as mp
AQUI = pathlib.Path(__file__).parent; W = AQUI / "work"
B = pathlib.Path(r"C:\Users\Usuario\Desktop\CLAUDE PROYECTOS\rea_videos\Kari\Brutos\talleres viña")
HOOK = B / "hook_tallerIA.mov"; CTA = B / "cta_boton_mejorarAUDIO.mov"
CUERPO = AQUI.parent / "voz" / "cuerpo_voz_kari_toma1.mp3"
K, FPS, SR = 1.1, 24, 48000
CADENA = "highpass=f=80,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=5.4,alimiter=limit=0.78:attack=3:release=60:latency=1:level=0"
PAL = json.load(open(W / "palabras.json", encoding="utf-8"))

def run(a): subprocess.run(a, check=True)
def leer(p):
    w = wave.open(str(p)); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close(); return x
def escribir(p, x):
    w = wave.open(str(p), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])

# ---------- tramos que se conservan (segundos de la fuente)
def sin_silencios(p, thr=-36.0, minimo=0.20, margen=0.04):
    x = leer(p); h = SR // 100
    v = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1e-9) for i in range(0, len(x) - h + 1, h)]) > thr
    segs = []; i = 0
    while i < len(v):
        if v[i]:
            j = i
            while j < len(v) and v[j]: j += 1
            if segs and (i - segs[-1][1]) / 100 < minimo: segs[-1][1] = j
            else: segs.append([i, j])
            i = j
        else: i += 1
    out = [[max(0, a / 100 - margen), min(len(x) / SR, b / 100 + margen * 2)] for a, b in segs if b - a > 5]
    return out
PARTES = {"hook": [[6.52, 12.06], [18.78, 22.16]], "cuerpo": sin_silencios(W / "cuerpo.wav"), "cta": [[1.08, 6.02]]}
info = {}; offset = 0.0; piezas = []
for n in ("hook", "cuerpo", "cta"):
    x = leer(W / f"{n}.wav"); trozos = []; f = int(0.006 * SR)
    for a, b in PARTES[n]:
        s = x[int(a * SR):int(b * SR)].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); trozos.append(s)
    crudo = np.concatenate(trozos); dur_src = len(crudo) / SR; nf = int(round(dur_src / K * FPS)); dur = nf / FPS
    escribir(W / f"{n}_cortado.wav", crudo)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(W / f"{n}_cortado.wav"), "-af", f"atempo={K},{CADENA}", "-ar", str(SR), "-ac", "1", str(W / f"{n}_cadena.wav")])
    g = -13.8 - lufs(W / f"{n}_cadena.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(W / f"{n}_cadena.wav"), "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:latency=1:level=0", "-ar", str(SR), "-ac", "1", str(W / f"{n}_final.wav")])
    y = leer(W / f"{n}_final.wav"); m = int(round(dur * SR)); y = np.pad(y, (0, max(0, m - len(y))))[:m]; piezas.append(y)
    info[n] = dict(ini=offset, dur=dur, frames=nf, tramos=PARTES[n], ganancia_db=round(g, 2)); offset += dur
escribir(W / "voz.wav", np.concatenate(piezas)); info["total_voz"] = offset

# ---------- palabras en tiempo final
def mapa(n, t):
    acc = 0.0
    for a, b in PARTES[n]:
        if t < a: break
        acc += min(t, b) - a
        if t <= b: break
    return info[n]["ini"] + acc / K
info["palabras"] = {n: [[round(mapa(n, a), 3), round(mapa(n, b), 3), w] for a, b, w in PAL[n]] for n in ("hook", "cuerpo", "cta")}

# ---------- cámara virtual desde el 4K
PLANO = {"abierto": (150, 700), "medio": (215, 650), "cerca": (275, 720)}   # alto de cara y altura de su centro en el cuadro final
CORTES = {"hook": [(6.52, "medio"), (7.46, "abierto"), (8.60, "cerca"), (10.40, "medio"), (18.78, "abierto"), (20.62, "cerca"), (21.38, "medio")],
          "cta": [(1.08, "medio"), (2.26, "abierto"), (3.58, "cerca"), (4.80, "medio")]}
fd = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
def frames(src, n, nf, w, h, color):
    acc = 0.0; hecho = 0
    for k, (a, b) in enumerate(PARTES[n]):
        acc += b - a; fin = nf if k == len(PARTES[n]) - 1 else int(round(acc / K * FPS))
        yield from tramo(src, a, fin - hecho, w, h, color); hecho = fin
def tramo(src, a, nf, w, h, color):
    vf = f"setpts=(PTS-STARTPTS)/{K},fps={FPS},scale={w}:{h}:flags=lanczos" + color
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.3f}", "-i", str(src), "-an", "-vf", vf, "-frames:v", str(nf), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    ult = None
    for _ in range(nf):
        buf = p.stdout.read(w * h * 3)
        if len(buf) == w * h * 3: ult = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        yield ult
    p.stdout.close(); p.wait()
for n, src in (("hook", HOOK), ("cta", CTA)):
    nf = info[n]["frames"]
    # el gancho (SDR) se iguala al CTA en piel y vestido con la LUT de 1a_lut_gancho.py
    color = ",format=rgb24,lut3d=work/gancho_como_cta.cube" if n == "hook" and (W / "gancho_como_cta.cube").exists() else ""
    cajas = []
    for fr in frames(src, n, nf, 1080, 1920, color):
        r = fd.process(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)); box = None
        if r.detections:
            d = max(r.detections, key=lambda d: d.score[0]).location_data.relative_bounding_box
            box = ((d.xmin + d.width / 2) * 1080, (d.ymin + d.height / 2) * 1920, d.height * 1920)
        cajas.append(box)
    ok = [i for i, c in enumerate(cajas) if c]
    assert len(ok) > nf * 0.6, f"{n}: cara en {len(ok)}/{nf}"
    C = np.stack([np.interp(np.arange(nf), ok, [cajas[i][j] for i in ok]) for j in range(3)], 1)
    ker = np.ones(11) / 11
    C = np.stack([np.convolve(np.pad(C[:, j], 5, mode="edge"), ker, "valid") for j in range(3)], 1)
    ini = [int(round((mapa(n, t) - info[n]["ini"]) * FPS)) for t, _ in CORTES[n]] + [nf]
    wr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                           "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "12",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(W / f"cam_{n}.mp4")], stdin=subprocess.PIPE)
    salida = []; planos = []
    gen = frames(src, n, nf, 2160, 3840, color)
    for s, (f0, f1) in enumerate(zip(ini, ini[1:])):
        tipo = CORTES[n][s][1]; hh, cyo = PLANO[tipo]
        zbase = float(np.clip(hh / np.median(C[f0:f1, 2]), 1.0, 2.4))
        planos.append(dict(ini=f0, fin=f1, tipo=tipo, zoom=round(zbase, 2)))
        for i in range(f0, f1):
            fr = next(gen); u = (i - f0) / max(1, f1 - f0 - 1)
            z = zbase * (1 + 0.045 * u)
            if n == "hook" and s in (2, 5) and i - f0 < 5: z *= 1 + 0.10 * (1 - (i - f0) / 5) ** 2    # zoom de golpe
            # al caminar el tamaño de la cara cambia: se corrige para mantener el encuadre
            if n == "hook": z = float(np.clip(z * (np.median(C[f0:f1, 2]) / C[i, 2]) ** 0.7, 1.0, 2.5))
            cw, ch = 1080 / z, 1920 / z                         # en coordenadas 1080x1920
            x0 = float(np.clip(C[i, 0] - cw / 2, 0, 1080 - cw)); y0 = float(np.clip(C[i, 1] - cyo / z, 0, 1920 - ch))
            M = np.float32([[z / 2, 0, -x0 * z], [0, z / 2, -y0 * z]])   # fuente 2160x3840 -> salida
            out = cv2.warpAffine(fr, M, (1080, 1920), flags=cv2.INTER_AREA if z < 1.6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            wr.stdin.write(out.tobytes())
            salida.append([(C[i, 0] - x0) * z, (C[i, 1] - y0) * z, C[i, 2] * z])
    wr.stdin.close(); assert wr.wait() == 0
    info[n]["planos"] = planos; info[n]["caras"] = [[round(v, 1) for v in c] for c in salida]
    print(n, nf, "cara detectada", len(ok), planos)
json.dump(info, open(W / "info.json", "w", encoding="utf-8"), ensure_ascii=False)
print("voz", round(offset, 2), "s | LUFS", lufs(W / "voz.wav"), "| tramos cuerpo", len(PARTES["cuerpo"]))
for n in ("hook", "cuerpo", "cta"): print(n, " ".join(f"{w}[{a:.2f}]" for a, b, w in info["palabras"][n]))
