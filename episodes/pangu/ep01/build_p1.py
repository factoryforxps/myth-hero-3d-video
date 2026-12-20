# -*- coding: utf-8 -*-
"""Build P1 《盘古开天辟地》 - 60.0s / 10 shots / 4K 2.39:1 / CN-EN subtitles / documentary male VO.

Stages:
  1) rebuild shot 5 core (Big Bang -> Pangu grows from the point) from the approved 5s preview sources
  2) render 10 4K shot segments (upscale + letterbox + denoise/sharpen/grain + subtitles/title)
  3) build 60s music bed from each clip's own AI score, duck it under the VO, loudnorm -14 LUFS
  4) mux 4K H.264 release + HEVC Main10 master, generate contact sheet and build log
Note: shot 10 video uses a slow zoom on its approved still because VideoGen ran out of credits.
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import uniform_filter1d

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = os.path.join(ROOT, "saite-skill", ".bin", "ffmpeg.exe")
FP = os.path.join(ROOT, "saite-skill", ".bin", "ffprobe.exe")
BASE = os.path.join(PROJ, "out", "pangu-ep1")
RAW = os.path.join(BASE, "raw")
PREV = os.path.join(PROJ, "out", "pangu-4k-preview")
VO = os.path.join(BASE, "vo")
WORK = os.path.join(BASE, "_work")
OUT = os.path.join(BASE, "final")
for d in (WORK, OUT):
    os.makedirs(d, exist_ok=True)

FPS = 24
NFRAMES = [145, 134, 134, 139, 173, 154, 134, 149, 134, 144]
DURS = [n / FPS for n in NFRAMES]
TOTAL = sum(DURS)
assert abs(TOTAL - 60.0) < 0.01, TOTAL

CLIPS = {
    1: "s01-chaos-sea-egg.mp4", 2: "s02-eye-open.mp4", 3: "s03-stand-brace.mp4",
    4: "s04-hands-crack.mp4", 6: "s06-inflation.mp4", 7: "s07-universe-clear.mp4",
    8: "s08-shards-stars.mp4", 9: "s09-gravity-press.mp4",
}
STILL10 = os.path.join(RAW, "s10-hands-hold-sky.png")
CRIP = os.path.join(PREV, "raw", "pangu-bigbang-burst.mp4")
PBANG = os.path.join(PREV, "raw", "pangu-bigbang-5s.mp4")
ZOOM_DIR = os.path.join(PREV, "_zoom", "frames")
TITLE = os.path.join(PREV, "overlays", "title_4k.png")
SCRIM = os.path.join(PREV, "overlays", "scrim_4k.png")
FONT_SANS = os.path.join(PROJ, "assets", "fonts", "NotoSansSC-Bold.otf")
VO_MAN = json.load(open(os.path.join(VO, "vo-manifest.json"), encoding="utf-8"))
LINES = {x["shot"]: x for x in VO_MAN["lines"]}

W4, H4 = 3840, 2160
FRAME_BOTTOM = 1884
UP = ("scale=3840:1680:flags=lanczos,crop=3840:1608:0:36,pad=3840:2160:0:276:black,"
      "hqdn3d=1.0:1.0:2.0:2.0,unsharp=7:7:0.50:5:5:0.0,noise=alls=5:allf=t+u")
ENH = "hqdn3d=1.0:1.0:2.0:2.0,unsharp=7:7:0.50:5:5:0.0,noise=alls=5:allf=t+u"


def run(cmd, label=""):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        print("FAIL", label or " ".join(cmd)[:160])
        print(r.stderr.decode("utf-8", "ignore")[-2500:])
        raise SystemExit(1)
    return r


def ffprobe(path):
    r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration,size,bit_rate",
                        "-show_entries", "stream=codec_name,codec_type,width,height,pix_fmt,r_frame_rate,nb_frames",
                        "-of", "json", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(r.stdout.decode())


# ---------- subtitle overlay ----------
def text_mask(text, font, size, tracking, cx):
    f = ImageFont.truetype(font, size)
    tmp = Image.new("L", (W4, size * 3), 0)
    d = ImageDraw.Draw(tmp)
    widths = []
    for ch in text:
        b = d.textbbox((0, 0), ch, font=f)
        widths.append(b[2] - b[0])
    total = sum(widths) + tracking * (len(text) - 1)
    if total > W4 - 300:
        size = int(size * (W4 - 300) / total)
        return text_mask(text, font, size, max(1, tracking - 2), cx)
    x = int(cx - total / 2)
    m = Image.new("L", (W4, H4), 0)
    md = ImageDraw.Draw(m)
    for ch, w in zip(text, widths):
        b = md.textbbox((0, 0), ch, font=f)
        md.text((x - b[0], 0), ch, font=f, fill=255)
        x += w + tracking
    return m


def layer(mask, color, blur=10, dy=5, alpha=0.78):
    sh = Image.new("L", (W4, H4), 0)
    sh.paste(mask.point(lambda v: int(v * alpha)), (0, dy))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", (W4, H4), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (W4, H4), (0, 0, 0, 255)), (0, 0), sh)
    fg = Image.new("RGBA", (W4, H4), color + (255,))
    out.paste(fg, (0, 0), mask)
    return out


def shift(mask, top):
    b = mask.getbbox()
    out = Image.new("L", (W4, H4), 0)
    out.paste(mask, (0, int(top - b[1])))
    return out


def render_sub(cn, en, path):
    en_m = text_mask(en, FONT_SANS, 52, 2, W4 // 2)
    en_m = shift(en_m, FRAME_BOTTOM - 150 - 52)
    cn_m = text_mask(cn, FONT_SANS, 96, 8, W4 // 2)
    cn_m = shift(cn_m, en_m.getbbox()[1] - 30 - 96)
    canvas = layer(cn_m, (245, 245, 242))
    canvas = Image.alpha_composite(canvas, layer(en_m, (216, 216, 212), blur=8, dy=4, alpha=0.7))
    canvas.save(path)
    return cn_m.getbbox(), en_m.getbbox()


# ---------- stage 1: shot 5 core ----------
def build_shot5_core():
    core = os.path.join(WORK, "shot05-core.mp4")
    if os.path.exists(core):
        return core
    if not os.path.exists(os.path.join(ZOOM_DIR, "zoom_036.png")):
        run([sys.executable, os.path.join(PROJ, "scripts", "make_zoom_frames.py"), "--extract"], "zoom extract")
        run([sys.executable, os.path.join(PROJ, "scripts", "make_zoom_frames.py")], "zoom render")
    fc = (
        "[0:v]fps=24,trim=start=0:duration=2.0,setpts=PTS-STARTPTS," + UP +
        ",fade=t=in:st=0:d=0.20:color=black,fade=t=out:st=1.89:d=0.11:color=white[a];"
        "[1:v]fps=24,format=yuv420p," + ENH + ",fade=t=in:st=0:d=0.11:color=white[b1];"
        "[2:v]fps=24,trim=start=1.5:duration=1.6667,setpts=PTS-STARTPTS," + UP +
        ",fade=t=out:st=1.41:d=0.26:color=black[b2];"
        "[a][b1][b2]concat=n=3:v=1:a=0[v]"
    )
    run([FF, "-v", "error", "-y", "-i", CRIP,
         "-framerate", "24", "-i", os.path.join(ZOOM_DIR, "zoom_%03d.png"),
         "-i", PBANG, "-filter_complex", fc, "-map", "[v]", "-frames:v", "124",
         "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-profile:v", "high", "-level", "5.1", "-pix_fmt", "yuv420p", "-r", "24", core], "shot5 core")
    # audio of shot 5: A 0-2.0s + B 0-3.1667s
    afc = ("[0:a]atrim=0:2.0,asetpts=PTS-STARTPTS,aresample=48000,"
           "afade=t=in:st=0:d=0.05,afade=t=out:st=1.86:d=0.14[a];"
           "[1:a]atrim=0:3.1667,asetpts=PTS-STARTPTS,aresample=48000,"
           "afade=t=in:st=0:d=0.12,afade=t=out:st=2.80:d=0.36[b];"
           "[a][b]concat=n=2:v=0:a=1[aout]")
    a5 = os.path.join(WORK, "shot05-audio.wav")
    run([FF, "-v", "error", "-y", "-i", CRIP, "-i", PBANG, "-filter_complex", afc,
         "-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", a5], "shot5 audio")
    print("shot5 core ok")
    return core


# ---------- stage 2: video segments ----------
def video_segment(n, core):
    seg = os.path.join(WORK, f"seg{n:02d}.mp4")
    if os.path.exists(seg):
        return seg
    src = core if n == 5 else (STILL10 if n == 10 else os.path.join(RAW, CLIPS[n]))
    f = 124 / NFRAMES[n - 1]
    if n == 10:
        inp = ["-loop", "1", "-framerate", "24", "-t", str(124 / FPS), "-i", src]
        vf = (f"zoompan=z='min(zoom+0.0009,1.14)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
              f"d=1:s=1536x672:fps=24,fps=24,trim=start=0:duration={124/FPS:.4f},setpts=PTS-STARTPTS,"
              f"setpts={f:.8f}*PTS,fps=24," + UP)
    else:
        inp = ["-i", src]
        vf = (f"fps=24,trim=start=0:duration={124/FPS:.4f},setpts=PTS-STARTPTS,"
              f"setpts={f:.8f}*PTS,fps=24," + UP)
    run([FF, "-v", "error", "-y"] + inp + ["-vf", vf, "-frames:v", str(NFRAMES[n - 1]),
         "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-profile:v", "high", "-level", "5.1", "-pix_fmt", "yuv420p", "-r", "24", seg],
        f"seg{n:02d} base")
    return seg


def overlay_segment(n, seg):
    final = os.path.join(WORK, f"final{n:02d}.mp4")
    if os.path.exists(final):
        return final
    vfr = n - 1
    line = LINES[n]
    sub = os.path.join(WORK, f"sub{n:02d}.png")
    render_sub(line["cn"], line["en"], sub)
    start = line["vo_start"] - 0.05
    end = line["vo_end"] + 0.15
    fc = ("[0:v]format=yuv420p[bg];[1:v]format=rgba[scr];"
          f"[2:v]format=rgba,fade=t=in:st={start:.3f}:d=0.20:alpha=1,"
          f"fade=t=out:st={end:.3f}:d=0.30:alpha=1[sub];[bg][scr]overlay=0:0[m];[m][sub]overlay=0:0[v]")
    cmd = [FF, "-v", "error", "-y", "-i", seg,
           "-loop", "1", "-framerate", "24", "-t", f"{DURS[vfr]:.4f}", "-i", SCRIM,
           "-loop", "1", "-framerate", "24", "-t", f"{DURS[vfr]:.4f}", "-i", sub]
    if n == 1:
        fc = fc.replace("[m][sub]overlay=0:0[v]",
                        "[m][sub]overlay=0:0[m2];[3:v]format=rgba,fade=t=in:st=0.40:d=0.40:alpha=1,"
                        "fade=t=out:st=3.00:d=0.40:alpha=1[ttl];[m2][ttl]overlay=0:0[v]")
        cmd += ["-loop", "1", "-framerate", "24", "-t", f"{DURS[vfr]:.4f}", "-i", TITLE]
    cmd += ["-filter_complex", fc, "-map", "[v]", "-frames:v", str(NFRAMES[vfr]),
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-profile:v", "high", "-level", "5.1", "-pix_fmt", "yuv420p", "-r", "24", final]
    run(cmd, f"seg{n:02d} overlay")
    return final


# ---------- stage 3: audio ----------
def build_audio():
    sr = 48000
    n = int(TOTAL * sr)
    music = np.zeros((n, 2), dtype=np.float64)
    voice = np.zeros(n, dtype=np.float64)
    for idx in range(1, 11):
        vfr = idx - 1
        t0 = sum(DURS[:vfr])
        f = 124 / NFRAMES[vfr]
        if idx == 5:
            src = os.path.join(WORK, "shot05-audio.wav")
        elif idx == 10:
            src = os.path.join(RAW, "s09-gravity-press.mp4")
        else:
            src = os.path.join(RAW, CLIPS[idx])
        wav = os.path.join(WORK, f"bed{idx:02d}.wav")
        if idx == 10:
            run([FF, "-v", "error", "-y", "-i", src, "-vn", "-af",
                 f"atrim=0:{124/FPS:.4f},asetpts=PTS-STARTPTS,aresample=48000,atempo={f:.8f},volume=0.7,"
                 f"afade=t=in:st=0:d=0.08,afade=t=out:st={DURS[vfr]-0.20:.3f}:d=0.20",
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", wav], f"bed{idx} audio")
        elif idx == 5:
            run([FF, "-v", "error", "-y", "-i", src, "-af",
                 f"aresample=48000,atempo={f:.8f},"
                 f"afade=t=in:st=0:d=0.08,afade=t=out:st={DURS[vfr]-0.20:.3f}:d=0.20",
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", wav], f"bed{idx} audio")
        else:
            run([FF, "-v", "error", "-y", "-i", src, "-vn", "-af",
                 f"atrim=0:{124/FPS:.4f},asetpts=PTS-STARTPTS,aresample=48000,atempo={f:.8f},"
                 f"afade=t=in:st=0:d=0.06,afade=t=out:st={DURS[vfr]-0.16:.3f}:d=0.16",
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", wav], f"bed{idx} audio")
        a, _ = sf.read(wav, dtype="float64")
        if a.ndim == 1:
            a = np.stack([a, a], 1)
        s = int(t0 * sr)
        e = min(n, s + len(a))
        music[s:e] += a[:e - s] * 0.92

        line = LINES[idx]
        va, _ = sf.read(os.path.join(VO, f"s{idx:02d}.wav"), dtype="float64")
        peak = np.max(np.abs(va)) or 1.0
        va = va * (0.52 / peak)
        s2 = int((t0 + line["lead"]) * sr)
        e2 = min(n, s2 + len(va))
        voice[s2:e2] += va[:e2 - s2]

    env = uniform_filter1d(np.abs(voice), 12000)  # 250 ms smoothing
    duck = 1.0 - 0.68 * np.clip(env / 0.10, 0, 1)
    bed = music * duck[:, None]
    mix = bed + voice[:, None] * 0.95
    mix = np.clip(mix, -0.98, 0.98)
    raw = os.path.join(WORK, "mix-raw.wav")
    sf.write(raw, mix.astype(np.float32), sr, subtype="PCM_24")

    r = run([FF, "-hide_banner", "-nostats", "-i", raw,
             "-af", "loudnorm=I=-14:TP=-1:LRA=9:print_format=json", "-f", "null", "-"], "loudnorm measure")
    txt = r.stderr.decode("utf-8", "ignore")
    js = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S).group(0))
    af = (f"loudnorm=I=-14:TP=-1:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:"
          f"offset={js['target_offset']}:linear=true")
    norm = os.path.join(WORK, "mix-final.wav")
    run([FF, "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", "-ac", "2",
         "-c:a", "pcm_s24le", norm], "loudnorm apply")
    return norm, js


def main():
    core = build_shot5_core()
    segs = []
    for n in range(1, 11):
        s = video_segment(n, core)
        f = overlay_segment(n, s)
        segs.append(f)
        print(f"shot {n:2d} video ok ({NFRAMES[n-1]} frames)", flush=True)
    lst = os.path.join(WORK, "concat.txt")
    with open(lst, "w", encoding="utf-8") as fp:
        for s in segs:
            fp.write(f"file '{s.replace(chr(92), '/')}'\n")
    video = os.path.join(WORK, "video-full.mp4")
    run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
         "-c", "copy", "-an", video], "concat video")

    aud, measure = build_audio()
    print("loudnorm", {k: measure[k] for k in ("input_i", "input_tp")}, flush=True)

    rel = os.path.join(OUT, "pangu-ep01-4k.mp4")
    run([FF, "-v", "error", "-y", "-i", video, "-i", aud,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
         "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", rel], "release")
    hevc = os.path.join(OUT, "pangu-ep01-4k-hevc-master.mp4")
    run([FF, "-v", "error", "-y", "-i", rel, "-c:v", "libx265", "-preset", "fast", "-crf", "18",
         "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1", "-x265-params", "log-level=error",
         "-c:a", "copy", "-movflags", "+faststart", hevc], "hevc master")

    r = run([FF, "-hide_banner", "-nostats", "-i", rel, "-af", "ebur128=peak=true", "-f", "null", "-"], "qc")
    txt = r.stderr.decode("utf-8", "ignore")
    lufs = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", txt)[-1]
    peak = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", txt)[-1]
    strip = os.path.join(OUT, "pangu-ep01-strip.jpg")
    run([FF, "-v", "error", "-y", "-i", rel,
         "-vf", "fps=1/6,scale=480:-2,tile=5x2", "-frames:v", "1", strip], "strip")
    log = {"episode": "P1 盘古开天辟地", "duration": TOTAL, "frames": sum(NFRAMES),
           "resolution": "3840x2160", "fps": 24, "lufs": lufs, "peak_dBFS": peak,
           "release": rel, "master": hevc, "strip": strip,
           "narration": {"voice": VO_MAN["voice"], "lines": LINES},
           "note": "shot 10 uses slow zoom on approved still (VideoGen credits exhausted); its score is reused from shot 9"}
    json.dump(log, open(os.path.join(OUT, "build-log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE", round(os.path.getsize(rel) / 1e6, 1), "MB", lufs, "LUFS", peak, "dBFS", flush=True)
    print("probe:", json.dumps(ffprobe(rel), ensure_ascii=False)[:400], flush=True)


if __name__ == "__main__":
    main()
