# -*- coding: utf-8 -*-
"""P1 documentary male narration (edge-tts, no generation credits).
Generates one slow, deep male line per shot; auto-adjusts rate so each line
fits inside its shot with 0.4-0.6s lead-in and 0.6-0.8s tail.
"""
import asyncio, json, os, re, subprocess
import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(PROJECT, "out", "pangu-ep1")
OUT = os.path.join(BASE, "vo")
os.makedirs(OUT, exist_ok=True)
FF = os.path.join(ROOT, "saite-skill", ".bin", "ffmpeg.exe")
FP = os.path.join(ROOT, "saite-skill", ".bin", "ffprobe.exe")

VOICE = "zh-CN-YunjianNeural"   # deep, restrained documentary male
PITCH = "-3Hz"

SHOTS = [
    (1, 6.0, "最初，只有混沌。没有天，没有地，也没有光。", "In the beginning, there was only chaos — no sky, no earth, no light."),
    (2, 5.6, "混沌深处，盘古睁开了眼。", "Deep within the chaos, Pangu opened his eyes."),
    (3, 5.6, "他要劈开的，是无边的黑暗。", "What he would split open was a darkness without end."),
    (4, 5.8, "万古沉寂，裂开第一道缝。", "After ages of silence, the first crack appeared."),
    (5, 7.2, "中心一点，轰然炸开——宇宙，开始了。", "From one point at the center — a burst. The universe began."),
    (6, 6.4, "光，以亿万倍的速度，向四面八方奔涌。", "Light rushed outward in every direction, billions of times over."),
    (7, 5.6, "混沌散尽，光第一次自由穿行，宇宙透明了。", "The chaos thinned; light moved freely for the first time. The universe became transparent."),
    (8, 6.2, "碎壳飞散成万千宇宙，第一代恒星点亮长夜。", "Shards scattered into countless universes; the first stars lit the long night."),
    (9, 5.6, "光有了。可新的天，开始向下压。", "There was light. But the new sky began to press down."),
    (10, 6.0, "盘古抬起双手，把它托住。", "Pangu raised both hands — and held it up."),
]


def duration(path):
    r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return float(r.stdout.decode().strip())


async def render(text, path, rate):
    c = edge_tts.Communicate(text, VOICE, rate=rate, pitch=PITCH)
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])


async def main():
    manifest = []
    for n, shot_dur, cn, en in SHOTS:
        tmp = os.path.join(OUT, f"s{n:02d}-base.mp3")
        mp3 = os.path.join(OUT, f"s{n:02d}.mp3")
        wav = os.path.join(OUT, f"s{n:02d}.wav")
        target = shot_dur - 1.25   # 0.45s lead-in + 0.8s tail
        await render(cn, tmp, "+0%")
        base = duration(tmp)
        rate = int(round((base / target - 1) * 100))
        rate = max(-22, min(14, rate))
        for attempt in range(4):
            await render(cn, mp3, f"{rate:+d}%")
            d = duration(mp3)
            if d <= target * 1.03:
                break
            rate = min(20, rate + 5)
        subprocess.run([FF, "-v", "error", "-y", "-i", mp3, "-ar", "48000", "-ac", "1",
                        "-af", "highpass=f=80,equalizer=f=3500:t=q:w=0.8:g=1.5,alimiter=limit=0.70",
                        "-c:a", "pcm_s16le", wav], check=True)
        # lead-in 0.45s (shot 5 uses 0.30s)
        lead = 0.30 if n == 5 else 0.45
        manifest.append({"shot": n, "shot_dur": shot_dur, "cn": cn, "en": en,
                         "wav": os.path.relpath(wav, BASE).replace("\\", "/"),
                         "rate": rate, "base_dur": round(base, 3), "dur": round(d, 3),
                         "lead": lead, "vo_start": round(lead, 3),
                         "vo_end": round(lead + d, 3)})
        print(f"shot {n:2d} base={base:.2f}s rate={rate:+d}% final={d:.2f}s window={target:.2f}s")
        os.remove(tmp)
    json.dump({"voice": VOICE, "pitch": PITCH, "lines": manifest},
              open(os.path.join(OUT, "vo-manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("saved", os.path.join(OUT, "vo-manifest.json"))


asyncio.run(main())
