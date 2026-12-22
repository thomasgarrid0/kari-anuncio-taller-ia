import subprocess, json, pathlib, numpy as np, whisperx
D = pathlib.Path(__file__).parent
L1 = "Si tienes un negocio en Viña del Mar y todavía haces todo manual, esto te va a ahorrar horas."
L2 = "Aprende a usar la inteligencia artificial en un taller presencial."
am, meta = whisperx.load_align_model(language_code="es", device="cpu"); out = {}
def leer(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout, np.int16).astype(np.float32)/32768
o = leer(D/"work"/"hook.wav"); t = leer(D.parent/"voz"/"gancho_voz_kari_toma1.mp3")
for n, x, segs in (("orig", o, [(6.4, 12.15, L1), (18.7, 22.25, L2)]), ("tts", t, [(0.0, len(t)/16000, L1 + " " + L2)])):
    r = whisperx.align([{"start": a, "end": b, "text": s} for a, b, s in segs], am, meta, x, "cpu")
    out[n] = [[w["word"], w.get("start"), w.get("end"), w.get("score")] for w in r["word_segments"]]
    print(n, len(out[n]), " ".join(f"{w}[{s}-{e}|{c}]" for w,s,e,c in out[n]))
json.dump(out, open(D/"work"/"hook_align.json","w",encoding="utf-8"), ensure_ascii=False)
