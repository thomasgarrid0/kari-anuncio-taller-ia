import subprocess, json, pathlib, numpy as np, whisperx
D = pathlib.Path(__file__).parent
am, meta = whisperx.load_align_model(language_code="es", device="cpu")
x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(D/"work_v2"/"hook_vc.wav"),"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout, np.int16).astype(np.float32)/32768
r = whisperx.align([{"start":6.4,"end":12.15,"text":"Si tienes un negocio en Viña del Mar y todavía haces todo manual, esto te va a ahorrar horas."},{"start":18.7,"end":22.25,"text":"Aprende a usar la inteligencia artificial en un taller presencial."}], am, meta, x, "cpu")
o = json.load(open(D/"work"/"hook_align.json",encoding="utf-8"))["orig"]
d = [(w["word"], abs(w["start"]-p[1])*1000) for w,p in zip(r["word_segments"], o) if p[3] >= 0.4]
v = [a for _,a in d]
print("DESVIO palabras fiables", len(v), "mediana ms", round(float(np.median(v))), "p90", round(float(np.percentile(v,90))), "max", max(d, key=lambda z:z[1]))
