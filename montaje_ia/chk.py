import sys, json, subprocess, numpy as np, cv2, pathlib
W = pathlib.Path(__file__).parent / "work"; info = json.load(open(W/"info.json",encoding="utf-8")); T = json.load(open(W/"titulos.json"))
out = []
for n, r in T.items():
    nf = r["f1"] - r["f0"]
    for k in (nf//2,):
        def lee(p, i, alfa):
            c = 4 if alfa else 3
            b = subprocess.run(["ffmpeg","-v","error","-i",str(p),"-vf",f"select='eq(n\,{i})'"+("" if alfa else ",scale=in_color_matrix=bt709:out_range=full"),"-frames:v","1","-f","rawvideo","-pix_fmt","rgba" if alfa else "rgb24","-"],capture_output=True).stdout
            return np.frombuffer(b,np.uint8).reshape(1920,1080,c).astype(np.float32)/255
        f = lee(W/f"cam_{r['clip']}.mp4", r["f0"]+k, False); o = lee(W/f"{n}.mov", k, True)
        m = f*(1-o[...,3:]) + o[...,:3]*o[...,3:]
        out.append(cv2.resize((m[...,::-1]*255).astype(np.uint8),(540,960)))
cv2.imwrite(str(W/"chk_titulos.jpg"), np.hstack(out))
