import json, pathlib, subprocess, numpy as np, cv2
W = pathlib.Path(__file__).parent / "work"; ES = json.load(open(W / "escenas.json")); out = []
for k in [k for k in ES["T"] if k != "fin"]:
    n = int(round(ES["DUR"][k] * 24))
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(W / "escenas" / f"{k}.mp4"), "-vf", "select=eq(n\\," + str(int(n * 0.82)) + "),scale=360:640", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    out.append(np.frombuffer(b, np.uint8).reshape(640, 360, 3))
while len(out) % 6: out.append(np.zeros_like(out[0]))
cv2.imwrite(str(W / "hoja_escenas.jpg"), np.vstack([np.hstack(out[i:i + 6]) for i in range(0, len(out), 6)]))
