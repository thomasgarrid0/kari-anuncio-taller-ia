import cv2, numpy as np, json, pathlib, mediapipe as mp
W = pathlib.Path(__file__).parent/"work"; info = json.load(open(W/"info.json",encoding="utf-8"))
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0)
filas = []; tiras = []
for n in ("hook","cta"):
    cap = cv2.VideoCapture(str(W/f"cam_{n}.mp4")); R = {"cara":[], "vestido":[], "pelo":[]}; i=0
    while True:
        ok, f = cap.read()
        if not ok: break
        if i % 12 == 0:
            cx, cy, h = info[n]["caras"][i]; lab = cv2.cvtColor(f.astype(np.float32)/255, cv2.COLOR_BGR2LAB)
            m = seg.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).segmentation_mask > 0.85
            def caja(x0,y0,x1,y1): z=np.zeros(m.shape,bool); z[max(0,int(y0)):int(y1), max(0,int(x0)):int(x1)]=True; return z & m
            cara = caja(cx-.30*h, cy-.15*h, cx+.30*h, cy+.35*h); R["cara"] += list(lab[cara & (lab[...,0]>35)][::7])
            v = caja(cx-.9*h, cy+1.2*h, cx+.9*h, cy+2.9*h); R["vestido"] += list(lab[v & (lab[...,0]>50) & (np.abs(lab[...,1])<14) & (lab[...,2]<4)][::17])
            p = caja(cx-1.0*h, cy-.9*h, cx+1.0*h, cy+1.2*h); R["pelo"] += list(lab[p & (lab[...,0]<22)][::7])
            if i % 48 == 0: tiras.append(cv2.resize(f,(360,640)))
        i+=1
    for k,v in R.items():
        a=np.array(v); print(n,k,len(a), "Lab", np.round(np.median(a,0),1) if len(a) else None)
cv2.imwrite(str(W/"color.jpg"), np.hstack(tiras))
