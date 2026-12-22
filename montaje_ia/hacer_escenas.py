"""Arma 3_escenas.py con las piezas comunes del montaje orgánico y las escenas propias del anuncio de IA (rosa pastel)."""
import pathlib
A = pathlib.Path(__file__).parent
s = (A.parent.parent / "taller_vina_organico_invertir/montaje/3_escenas.py").read_text(encoding="utf-8")
cab = s[:s.index("# cortes entre escenas")].replace('W = AQUI / "work_v2"', 'W = AQUI / "work"')
helpers = s[s.index("yy, xx = np.mgrid"):s.index("CARA_B = (")]
titu = s[s.index("def t3(lineas"):s.index("# ---------------------------------------------------------------- 1 ·")].replace("lado=PLUM", "lado=ROSA_H")
real = s[s.index("# ---------------------------------------------------------------- 8 · material real"):s.index("def e_taller1():")]
real = real.replace("(0.16, 0.01, 0.14)", "(0.20, 0.07, 0.14)").replace("np.array(MAGENTA, np.float32)", "np.array(ROSA_P, np.float32)")
cuerpo = (A / "escenas_ia.pytxt").read_text(encoding="utf-8")
cortes, escenas = cuerpo.split("# ===ESCENAS===\n")
(A / "3_escenas.py").write_text(cab + cortes + helpers + escenas.replace("# ===PIEZAS===\n", titu + real), encoding="utf-8")
