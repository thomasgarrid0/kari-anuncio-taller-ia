import json, pathlib, re
A = pathlib.Path(__file__).parent
s = (A.parent.parent / "taller_vina_anuncio_ecommerce/montaje/1_preparar.py").read_text(encoding="utf-8")
def cambia(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
cambia('HOOK = B / "_blacknavidad_V2.MOV"', 'HOOK = B / "hook_tallerIA.mov"')
cambia('cuerpo_voz_kari_toma2.mp3', 'cuerpo_voz_kari_toma1.mp3')
cambia('"hook": [[0.70, 5.52]]', '"hook": [[6.52, 10.16], [10.40, 12.06], [18.78, 22.16]]')
cambia('x = leer(W / ("cta_vc.wav" if n == "cta" and (W / "cta_vc.wav").exists() else f"{n}.wav"))', 'x = leer(W / f"{n}.wav")')
a = s.index('CORTES = {"hook"'); b = s.index('fd = mp.solutions')
s = s[:a] + '''CORTES = {"hook": [(6.52, "medio"), (7.46, "abierto"), (8.60, "cerca"), (10.40, "medio"), (18.78, "abierto"), (20.62, "cerca"), (21.38, "medio")],
          "cta": [(1.08, "medio"), (2.26, "abierto"), (3.58, "cerca"), (4.80, "medio")]}
''' + s[b:]
# la imagen sigue los mismos tramos que el audio (el gancho se arma con tres trozos de la toma)
cambia('def frames(src, a, nf, w, h, color):\n', '''def frames(src, n, nf, w, h, color):
    acc = 0.0; hecho = 0
    for k, (a, b) in enumerate(PARTES[n]):
        acc += b - a; fin = nf if k == len(PARTES[n]) - 1 else int(round(acc / K * FPS))
        yield from tramo(src, a, fin - hecho, w, h, color); hecho = fin
def tramo(src, a, nf, w, h, color):
''')
cambia('    a = PARTES[n][0][0]; nf = info[n]["frames"]\n', '    nf = info[n]["frames"]\n')
s = s.replace('frames(src, a, nf, 1080, 1920, color)', 'frames(src, n, nf, 1080, 1920, color)').replace('gen = frames(src, a, nf, 2160, 3840, color)', 'gen = frames(src, n, nf, 2160, 3840, color)')
cambia('ini = [int(round((t - a) / K * FPS)) for t, _ in CORTES[n]] + [nf]', 'ini = [int(round((mapa(n, t) - info[n]["ini"]) * FPS)) for t, _ in CORTES[n]] + [nf]')
# color: el gancho ya es SDR; solo se iguala al CTA si existe la LUT
a = s.index('    # el gancho viene en HDR'); b = s.index('    cajas = []', a)
s = s[:a] + '''    # el gancho (SDR) se iguala al CTA en piel y vestido con la LUT de 1a_lut_gancho.py
    color = ",format=rgb24,lut3d=work/gancho_como_cta.cube" if n == "hook" and (W / "gancho_como_cta.cube").exists() else ""
''' + s[b:]
s = s.replace('s in (2, 4) and', 's in (2, 5) and')
(A / "1_preparar.py").write_text(s, encoding="utf-8")
# palabras (gancho y cierre corregidos a mano con el texto dicho)
H = [[6.60,6.66,"Si"],[6.66,6.92,"tienes"],[6.92,7.08,"un"],[7.08,7.48,"negocio"],[7.48,7.78,"en"],[7.78,8.08,"Viña"],[8.08,8.24,"del"],[8.24,8.58,"Mar"],[8.58,8.68,"y"],[8.68,8.96,"todavía"],[8.96,9.42,"haces"],[9.42,9.82,"todo"],[9.82,10.08,"manual,"],
     [10.50,10.78,"esto"],[10.78,11.08,"te"],[11.08,11.28,"va"],[11.28,11.36,"a"],[11.36,11.60,"ahorrar"],[11.60,11.95,"horas."],
     [18.86,19.18,"Aprende"],[19.18,19.30,"a"],[19.30,19.58,"usar"],[19.58,19.78,"la"],[19.78,20.24,"inteligencia"],[20.24,20.64,"artificial"],[20.64,21.06,"en"],[21.06,21.22,"un"],[21.22,21.42,"taller"],[21.42,22.05,"presencial."]]
E = json.load(open(A.parent.parent / "taller_vina_anuncio_ecommerce/montaje/work/palabras.json", encoding="utf-8"))
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8', local_files_only=True)
C = [[round(float(w.start),2), round(float(w.end),2), w.word.strip()] for g in m.transcribe(str(A / "work/cuerpo.wav"), language='es', word_timestamps=True, beam_size=5)[0] for w in g.words]
json.dump(dict(hook=H, cuerpo=C, cta=E["cta"]), open(A / "work/palabras.json", "w", encoding="utf-8"), ensure_ascii=False)
