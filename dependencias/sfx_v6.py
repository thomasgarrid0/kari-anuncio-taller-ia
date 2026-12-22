"""Efectos de sonido v6: muestras reales (Pixabay, licencia libre comercial sin atribución, de la skill media-use)
+ biblioteca Viegas (sintetizada, uso libre). Cada muestra se nivela por sonoridad y se alinea por su golpe:
- whooshes / impactos / clics: el pico de energía cae justo en el instante del evento
- riser: termina (su pico) justo en el evento
Uso desde el generador: render(events, total, out_wav)  con events = [(t, "tipo"), ...]
"""
import os, subprocess
import numpy as np

SR = 48000
P = os.path.expanduser("~/.claude/skills/media-use/audio/assets/sfx")
V = os.path.expanduser("~/.claude/skills/videos-explicativos-claude/musica/sfx")
_cache = {}


def load(path):
    if path not in _cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
        act = np.abs(x).max(1) > np.abs(x).max() * 0.05
        rms = np.sqrt((x[act] ** 2).mean()) if act.any() else 1e-3
        _cache[path] = x / rms * 10 ** (-20 / 20)          # todas a −20 dBFS RMS (parte activa)
    return _cache[path]


def peak_idx(x, win=0.02):
    e = np.convolve((x ** 2).sum(1), np.ones(int(win * SR)), "same"); return int(np.argmax(e))


def crop(x, a, b, fade=0.01):
    a, b = max(int(a * SR), 0), min(int(b * SR), len(x)); y = x[a:b].copy(); f = int(fade * SR)
    if f and len(y) > 2 * f: y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y


def lib():
    L = {}
    wc = load(f"{P}/whoosh-cinematic.mp3"); k = peak_idx(wc) / SR
    L["whoosh_titulo"] = (crop(wc, k - 0.9, k + 0.7, 0.05), "pico", -7)
    L["impacto"] = (load(f"{P}/impact-bass-1.mp3"), "pico", -5)
    L["impacto_grande"] = (load(f"{P}/impact-bass-2.mp3"), "pico", -4)
    rs = load(f"{P}/riser.mp3"); k = peak_idx(rs, 0.1) / SR
    r = crop(rs, k - 2.4, k + 0.05, 0.02); r[: int(0.6 * SR)] *= np.linspace(0, 1, int(0.6 * SR))[:, None]
    L["riser"] = (r, "fin", -8)
    L["brillo"] = (load(f"{P}/sparkle.mp3"), "inicio", -13)
    L["whoosh_corto"] = (load(f"{P}/whoosh-short.mp3"), "pico", -11)
    L["corte"] = (load(f"{V}/whoosh/whoosh-corto-1.wav"), "pico", -15)
    L["tachado"] = (load(f"{V}/swoosh/swoosh-texto-2.wav"), "pico", -10)
    for i, n in enumerate(("pop-1", "pop-2", "pop-burbuja")): L[f"pop{i}"] = (load(f"{V}/pop/{n}.wav"), "pico", -9)
    L["clic_suave"] = (load(f"{P}/click-soft.mp3"), "pico", -17)
    L["clic"] = (load(f"{P}/click.mp3"), "pico", -11)
    L["campana"] = (load(f"{P}/chime.mp3"), "inicio", -11)
    L["caja"] = (load(f"{V}/dinero/cha-ching.wav"), "inicio", -11)
    L["ding"] = (load(f"{V}/notificacion/ding-1.wav"), "inicio", -12)
    # obturador de cámara: clic mecánico + clic seco 70 ms después (espejo y cortinilla)
    a, b = load(f"{V}/click/click-mecanico.wav"), load(f"{P}/click.mp3")
    sh = np.zeros((int(0.45 * SR), 2)); sh[: len(a)] += a * 1.0; o = int(0.07 * SR); m = min(len(b), len(sh) - o); sh[o:o + m] += b[:m] * 0.8
    L["obturador"] = (sh, "inicio", -6)
    return L


def render(events, total, out_wav):
    L = lib(); mix = np.zeros((int((total + 3) * SR), 2))
    for t, kind in events:
        x, anchor, gain = L[kind]; g = 10 ** (gain / 20)
        a = int(t * SR) - (peak_idx(x) if anchor == "pico" else len(x) if anchor == "fin" else 0)
        if a < 0: x = x[-a:]; a = 0
        n = min(len(x), len(mix) - a); mix[a:a + n] += x[:n] * g
    mix = mix[: int(total * SR)]
    pk = np.abs(mix).max()
    if pk > 0.89: mix *= 0.89 / pk                         # techo −1 dBFS
    import wave
    w = wave.open(out_wav, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    return out_wav
