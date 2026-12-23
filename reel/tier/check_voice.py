"""나레이션 받아쓰기 확인: python3 check_voice.py <work>"""
import sys, glob, soundfile as sf, numpy as np, subprocess
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in sorted(glob.glob(sys.argv[1] + "/lines/*.wav")):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    print(f[-6:-4], "".join(s.text for s in m.transcribe(a, language="ja", beam_size=3)[0]))
