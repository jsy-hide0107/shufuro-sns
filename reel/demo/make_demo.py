"""시연 영상 렌더러 (1080x1920, 30fps). 사용법은 같은 폴더의 README.md
사용: python3 make_demo.py episodes/xxx.json <work> <sounds> [--audio-only]  |  episodes/xxx.json <work> --stills
출력: <work>/<out>.mp4, _cover.jpg. 게시할 때만 media/ 로 복사한다(시안을 공개 저장소의 media/ 에 섞지 않기 위해)."""
import sys, os, json, subprocess, wave
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/../tier")
import make_tier as mt
FPS, SR = mt.FPS, mt.SR

def plan(ep, work):
    mt.plan(dict(ep, items=[]), work); t = 0.0          # 속도·음량을 맞춘 wav 를 <work>/fast 에 만든다
    for L in ep["lines"]:
        L["du"] = len(mt.mp.wav(f"{work}/fast/{L['id']}.wav")) / SR; L["st"] = t; t += L["du"] + ep["gap"] + L.get("hold", 0)
    ep["total"] = t; return t

def page(p, ep):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
    g = b.new_page(viewport=dict(width=1080, height=1920)); g.on("console", lambda m: print("PAGE", m.text)); g.on("pageerror", lambda e: print("ERROR", e))
    g.goto(f"file://{HERE}/demo.html"); g.evaluate("e=>init(e)", ep); return b, g

def seg(a):
    ep, work, k, f0, f1 = a; tmp = f"{work}/seg{k}.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", tmp], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, g = page(p, ep)
        for f in range(f0, f1): g.evaluate("t=>render(t)", f / FPS); ff.stdin.write(g.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close(); assert ff.wait() == 0; os.replace(tmp, f"{work}/seg{k}.mp4")

def times(ep):
    """직접 볼 장면: 0·2·5초, 각 문장의 시작 직후와 끝, 말풍선이 나온 뒤, 마지막."""
    st = {L["id"]: L["st"] for L in ep["lines"]}; T = {0.0, 2.0, 5.0, ep["total"] - .04}
    for L in ep["lines"]: T |= {L["st"] + .1, L["st"] + L["du"] + L.get("hold", 0)}
    for m in ep.get("chat", []): T.add(st[m["line"]] + m["at"] + .5)
    return sorted(round(x, 2) for x in T)

def audio(ep, work, snd):
    n = int(ep["total"] * SR); vo, fx = np.zeros(n, np.float32), np.zeros(n, np.float32); st = {L["id"]: L for L in ep["lines"]}
    def put(buf, s, at):
        o = max(0, int(at * SR)); e = min(n, o + len(s)); buf[o:e] += s[:e - o]
    for L in ep["lines"]: put(vo, mt.mp.wav(f"{work}/fast/{L['id']}.wav"), L["st"])
    keys = mt.load(snd, "keyboard-high-speed1", .3); quiet = []
    def typing(a, b): put(fx, keys[:int((b - a) * SR)] * np.minimum(1, np.linspace((b - a) * 20, 0, max(1, len(keys[:int((b - a) * SR)])))), a)
    for i, L in enumerate(ep["lines"]):
        if L["scene"] == "hook": put(fx, mt.load(snd, "question1", .15), L["du"] * .42)
        if L["scene"] == "type": typing(L["st"] + .12, L["st"] + L["du"] + L.get("hold", 0) + ep["gap"] - .83)
        if L["scene"] == "result": put(fx, mt.load(snd, "correct2", .3), L["st"] + .75)
        if L["scene"] == "stuck": quiet.append((L["st"], L["st"] + L["du"] + L.get("hold", 0) + ep["gap"]))   # 막히는 순간은 음악을 뺀다
    for i, m in enumerate(ep.get("chat", [])):
        at = st[m["line"]]["st"] + m["at"]
        if m["who"] == "q": put(fx, mt.load(snd, "cursor2", .5), at + .28)
        elif i: typing(at - .85, at - .1)
    env = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 3) / (SR // 3), "same")
    m = mt.load(snd, "bgm", ep.get("bgm_gain", .34), ep.get("bgm_start", 12))[:n]; bg = np.zeros(n, np.float32); bg[:len(m)] = m
    g = np.ones(n, np.float32)
    for a, b in quiet: g[int(a * SR):int(b * SR)] = .12
    bg *= np.convolve(g, np.ones(SR // 5) / (SR // 5), "same") * (1 - .35 * np.clip(env * 2, 0, 1)); bg[-SR:] *= np.linspace(1, 0, SR)
    for name, x in (("full", vo + fx + bg), ("nobgm", vo + fx)):
        x = np.clip(x / max(1, np.abs(x).max() / .95), -1, 1)
        with wave.open(f"{work}/{name}.wav", "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())

def main():
    ep, work = json.load(open(sys.argv[1])), sys.argv[2]; total = plan(ep, work); print("길이", round(total, 1), "초", [(L["id"], round(L["st"], 2)) for L in ep["lines"]])
    if "--stills" in sys.argv:
        subprocess.run(f"rm -f {work}/st*.jpg", shell=True)
        with sync_playwright() as p:
            b, g = page(p, ep); T = times(ep)
            for k, t in enumerate(T): g.evaluate("t=>render(t)", t); g.screenshot(path=f"{work}/st{k:02d}.jpg", type="jpeg", quality=90)
            b.close()
        print("장면", list(enumerate(T)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/st%02d.jpg", "-vf", f"scale=300:-1,tile=8x{-(-len(T) // 8)}", "-frames:v", "1", f"{work}/sheet.jpg"], check=True); return
    snd = sys.argv[3]; N = int(total * FPS); h = N // 2; out = f"{work}/{ep['out']}"
    if "--audio-only" not in sys.argv:
        with ProcessPoolExecutor(2) as ex: list(ex.map(seg, [(ep, work, 0, 0, h), (ep, work, 1, h, N)]))
    open(f"{work}/l.txt", "w").write("file seg0.mp4\nfile seg1.mp4\n"); audio(ep, work, snd)
    for name, suf in (("full", ""), ("nobgm", "_nobgm")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{work}/l.txt", "-i", f"{work}/{name}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-af", "loudnorm=I=-14:TP=-1:LRA=9", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", f"{out}{suf}.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}.mp4", "-frames:v", "1", "-update", "1", f"{out}_cover.jpg"], check=True); print("OUT", out + ".mp4")
if __name__ == "__main__": main()
