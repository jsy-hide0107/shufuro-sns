"""에피소드 JSON의 lines[].tts 를 복제 음성으로 읽어 <work>/lines/<id>.wav 로 저장.
사용: python3 gen_voice.py episodes/xxx.json <work> <목소리: ref.wav | spk.npy/.txt(base64 float16 1024개) | preset:ono_anna>
목소리 파일은 공개 저장소에 절대 올리지 않는다."""
import sys, os, json, base64, time
import numpy as np, torch, soundfile as sf
from huggingface_hub import snapshot_download
from qwen_tts import Qwen3TTSModel, VoiceClonePromptItem
ep, work, voice = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
os.makedirs(f"{work}/lines", exist_ok=True); torch.manual_seed(int(os.environ.get("SEED", 7)))  # 받아쓰기 앞에 「ふぅ」「えー」 같은 숨소리가 붙으면 그 줄만 지우고 SEED 를 바꿔 다시
PRE = voice.split(":")[1] if voice.startswith("preset:") else None
m = Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-0.6B-" + ("CustomVoice" if PRE else "Base")), device_map="cpu", dtype=torch.float32)
if PRE: P = None
elif voice.endswith((".npy", ".txt")):
    e = np.load(voice) if voice.endswith(".npy") else np.frombuffer(base64.b64decode(open(voice).read().strip()), np.float16)
    P = [VoiceClonePromptItem(ref_code=None, ref_spk_embedding=torch.tensor(e.astype(np.float32)), x_vector_only_mode=True, icl_mode=False)]
else:
    P = m.create_voice_clone_prompt(ref_audio=voice, x_vector_only_mode=True)
for L in ep["lines"]:
    f = f"{work}/lines/{L['id']}.wav"
    if os.path.exists(f): continue
    t = time.time(); w, sr = (m.generate_custom_voice(text=L["tts"], language="Japanese", speaker=PRE) if PRE else m.generate_voice_clone(text=L["tts"], language="Japanese", voice_clone_prompt=P))
    sf.write(f, w[0], sr); print(L["id"], round(len(w[0]) / sr, 1), "s /", round(time.time() - t), "sec", flush=True)
