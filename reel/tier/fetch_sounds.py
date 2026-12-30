"""실제 음원 내려받기 (공개 저장소에 원본을 올리지 말 것 — 두 사이트 모두 재배포 금지)
사용: python3 fetch_sounds.py <저장폴더> [OpenTracks 곡 번호, 기본 13494 = 「2:23 AM」しゃろう]
BGM: OpenTracks(旧DOVA-SYNDROME) 상업 이용 무료·표기 불필요 https://opentracks.com/_contents/license/
효과음: 効果音ラボ 상업 이용 무료·표기 불필요 https://soundeffect-lab.info/agreement/ (Content ID 등록 금지)"""
import sys, os, re, subprocess, time
out, no = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "13494"); os.makedirs(out, exist_ok=True)
C = ["curl", "-sL", "-A", "Mozilla/5.0", "-m", "60"]; u = f"https://opentracks.com/bgm/detail/{no}/download"; ck = f"{out}/ck"
h = subprocess.run(C + ["-c", ck, "-b", ck, u], capture_output=True).stdout.decode("utf8", "ignore")
tok = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)', h)[1]
subprocess.run(C + ["-c", ck, "-b", ck, "-e", u, "--data-urlencode", "csrfmiddlewaretoken=" + tok, "-d", "track=1", u, "-o", f"{out}/bgm.mp3"], check=True); os.remove(ck)
for d, n in (("anime", "question1"), ("anime", "sceneswitch1"), ("anime", "roll-finish1"), ("anime", "correct2"), ("button", "cursor2"), ("machine", "keyboard-high-speed1")):
    b = f"https://soundeffect-lab.info/sound/{d}/"; time.sleep(1); subprocess.run(C + ["-e", b, f"{b}mp3/{n}.mp3", "-o", f"{out}/{n}.mp3"], check=True)
for f in os.listdir(out):
    if f.endswith(".mp3"): print(f, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{out}/{f}"], capture_output=True, text=True).stdout.strip() or "실패")
