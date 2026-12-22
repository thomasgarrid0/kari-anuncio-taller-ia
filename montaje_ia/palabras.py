import wave, numpy as np, pathlib, subprocess
from faster_whisper import WhisperModel
W = pathlib.Path(__file__).parent / "work"; m = WhisperModel('small', device='cpu', compute_type='int8', local_files_only=True)
for n, a, b in (("hook", 5.4, 12.4), ("hook", 18.4, 22.8), ("cuerpo", 0, None)):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),*(["-to",str(b)] if b else []),"-i",str(W/f"{n}.wav"),"-ar","16000",str(W/"_t.wav")],check=True)
    for s in m.transcribe(str(W/"_t.wav"), language='es', word_timestamps=True, beam_size=5)[0]:
        print(n, [[round(float(w.start)+a,2), round(float(w.end)+a,2), w.word.strip()] for w in s.words])
