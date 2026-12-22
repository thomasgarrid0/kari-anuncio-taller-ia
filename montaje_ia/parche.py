import pathlib
A = pathlib.Path(__file__).parent
def parche(f, pares):
    s = (A / f).read_text(encoding="utf-8")
    for a, b in pares:
        assert s.count(a) == 1, (f, a); s = s.replace(a, b)
    (A / f).write_text(s, encoding="utf-8")
parche("escenas_ia.pytxt", [("entra(c, off, t, 0.0, 300, 820, 1.0, 1, 8)", "entra(c, off, t + 0.16, 0.0, 300, 820, 1.0, 1, 8)")])
parche("hacer_borrador.py", [
    ("""cambia('"sub_osc":   dict', '"sin_uso":   dict')""", """cambia('color="#3A0830"', 'color="#4A1532"'); cambia('color="#B4005F"', 'color="#A02C68"')"""),
    (', (13, 14, "inteligencia artificial", "sub")', ''),
    ('        subs.append([snap(a), snap(min(b, TOTAL)), t, e, YS[sec]])', '        if sec != "cuerpo": e += "_osc"                     # sobre el vestido blanco se lee en ciruela\n        subs.append([snap(a), snap(min(b, TOTAL)), t, e, YS[sec]])'),
    ("'Image.new(\"RGBA\", fa.size, (244, 167, 198, 0))'", "'Image.new(\"RGBA\", fa.size, (201, 62, 128, 0))'"),
    ("""cambia('ROSA = (1.0, 0.18, 0.60)', 'ROSA = (0.97, 0.71, 0.82)')""", """cambia('ROSA = (1.0, 0.18, 0.60)', 'ROSA = (0.97, 0.71, 0.82)')
cambia('((0.71, 0, 0.37) if e.startswith("clave") else (0.23, 0.03, 0.19))', '((0.63, 0.17, 0.41) if e.startswith("clave") else (0.29, 0.08, 0.20))')
cambia('(0.71, 0, 0.37) else 0.0', '(0.63, 0.17, 0.41) else 0.0')"""),
])
