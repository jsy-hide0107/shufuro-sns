"""Tier표 숏폼 렌더러 (1080x1920, 30fps)
사용: python3 make_tier.py episodes/xxx.json <work> [--stills]
  <work>/lines/<id>.wav 필요(gen_voice.py). --stills 는 장면별 정지화면 시트(<work>/sheet.jpg)만 만든다."""
import sys, os, json, subprocess, wave, importlib.util
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; SR = 44100
spec = importlib.util.spec_from_file_location("mp", f"{HERE}/../make_photo.py"); mp = importlib.util.module_from_spec(spec); spec.loader.exec_module(mp)

def plan(ep, work):
    os.makedirs(f"{work}/fast", exist_ok=True); t = 0.0; at = {}
    for L in ep["lines"]:
        d = f"{work}/fast/{L['id']}.wav"
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/lines/{L['id']}.wav", "-af",
            f"{trim},areverse,{trim},areverse,atempo={L.get('speed', ep['speed'])},loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "1", d], check=True)
        L["du"] = len(mp.wav(d)) / SR; L["st"] = t
        its = L.get("items", []); sp = L["du"] + ep["gap"]
        for i, n in enumerate(its):
            a = L.get("item_at", [0.0] * len(its))[i]; b = (L.get("item_at", []) + [1.0])[i + 1] if i + 1 < len(its) else 1.0
            at[n] = dict(st=t + a * sp, du=(b - a) * sp)
        t += L["du"] + ep["gap"] + L.get("hold", 0)
    for it in ep["items"]: assert it["name"] in at, f"나레이션에 없는 회사: {it['name']}"
    ep["at"] = at; return t

def page(p, ep):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
    g = b.new_page(viewport=dict(width=1080, height=1920)); g.on("console", lambda m: print("PAGE", m.text)); g.goto(f"file://{HERE}/tier.html"); g.evaluate("e=>init(e)", ep); return b, g

def seg(a):
    ep, work, k, f0, f1 = a; tmp = f"{work}/seg{k}.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", tmp], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, g = page(p, ep)
        for f in range(f0, f1):
            g.evaluate("t=>render(t)", f / FPS); ff.stdin.write(g.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close(); assert ff.wait() == 0; os.replace(tmp, f"{work}/seg{k}.mp4")

def audio(ep, work, total):
    n = int(total * SR); vo = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    def put(buf, s, at):
        o = max(0, int(at * SR)); e = min(n, o + len(s)); buf[o:e] += s[:e - o]
    for L in ep["lines"]: put(vo, mp.wav(f"{work}/fast/{L['id']}.wav"), L["st"])
    for it in ep["items"]:
        a = ep["at"][it["name"]]; put(fx, mp.sfx("ding" if it.get("top") else "pop", SR) * (1 if it.get("top") else .7), a["st"] + .05)
    prev = None
    for L in ep["lines"]:
        if prev and L["bg"] != prev: put(fx, mp.sfx("whoosh", SR) * .35, L["st"] - .1)
        prev = L["bg"]
    env = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 4) / (SR // 4), "same")
    bg = mp.lofi(n, SR, 100) * .26 * (1 - .5 * np.clip(env * 3, 0, 1)); bg[-SR // 2:] *= np.linspace(1, 0, SR // 2)
    for name, mix in (("full", vo + fx * .8 + bg), ("nobgm", vo + fx * .8)):
        mix = np.clip(mix / max(1, np.abs(mix).max() / .95), -1, 1)
        with wave.open(f"{work}/{name}.wav", "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

def main():
    ep, work = json.load(open(sys.argv[1])), sys.argv[2]; total = plan(ep, work); print("길이", round(total, 1), "초")
    if "--stills" in sys.argv:
        with sync_playwright() as p:
            b, g = page(p, ep); k = 0
            for t in [0.0] + [L["st"] + min(.75, L["du"] * .5) for L in ep["lines"]] + [total - .05]:
                g.evaluate("t=>render(t)", t); g.screenshot(path=f"{work}/st{k:02d}.jpg", type="jpeg", quality=90); k += 1
            b.close()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/st%02d.jpg", "-vf", f"scale=360:-1,tile=6x{-(-k // 6)}", "-frames:v", "1", f"{work}/sheet.jpg"], check=True); return
    N = int(total * FPS); h = N // 2
    with ProcessPoolExecutor(2) as ex: list(ex.map(seg, [(ep, work, 0, 0, h), (ep, work, 1, h, N)]))
    open(f"{work}/l.txt", "w").write("file seg0.mp4\nfile seg1.mp4\n"); audio(ep, work, N / FPS)
    out = f"{HERE}/../../media/{ep['out']}"
    for name, suf in (("full", ""), ("nobgm", "_nobgm")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{work}/l.txt", "-i", f"{work}/{name}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-af", "loudnorm=I=-14:TP=-1:LRA=9", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", f"{out}{suf}.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}.mp4", "-frames:v", "1", "-update", "1", f"{out}_cover.jpg"], check=True); print("OUT", out + ".mp4")
if __name__ == "__main__": main()
