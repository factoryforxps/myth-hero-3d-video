#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build a single-hero short film from a JSON manifest.

Every shot is trimmed from a VideoGen clip that carries its OWN AI-generated
score + SFX (about 5.17s, 768x1344, 24fps, 32kHz stereo AAC). The script:
  1. cuts each shot on 24fps frame boundaries -> 1080x1920, white-flash (or
     black) fades, CRF15 intermediates, concat;
  2. decodes the clip's own audio on the SAME frame range, measures each slice
     with ebur128, applies per-shot gain to hit the shot's target LUFS, clamps
     peak to 0.88, adds cos fades, and glues everything into one master track;
  3. runs two-pass loudnorm (default I=-14, TP=-1, LRA=9, linear);
  4. muxes a CRF15 master and a CRF19 release (H.264 + AAC 192k 48k), writes
     build-log.json and prints a QC summary.

Usage:
  python build_short.py --manifest episode.json --out out/hero-ep01.mp4
  python build_short.py --manifest assets/manifest.example.json --smoke 12
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf

FPS = 24
SR = 48000
SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FF = r"D:/wk/2026-12-16-23-57-07/saite-skill/.bin/ffmpeg.exe"


def find_bin(env_key, name, explicit=None):
    for cand in (explicit, os.environ.get(env_key), DEFAULT_FF if name == "ffmpeg" else DEFAULT_FF.replace("ffmpeg", "ffprobe")):
        if cand and os.path.isfile(cand):
            return cand
    which = shutil.which(name)
    if which:
        return which
    sys.exit(f"cannot find {name}; set {env_key} or put it on PATH")


def run(cmd, soft=False):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0 and not soft:
        print("CMD FAILED:", " ".join(str(c) for c in cmd))
        print(r.stderr.decode("utf-8", "ignore")[-2000:])
        sys.exit(1)
    return r


def probe_lufs(ff, wav):
    r = run([ff, "-hide_banner", "-nostats", "-i", wav, "-af", "ebur128=peak=true", "-f", "null", "-"], soft=True)
    txt = r.stderr.decode("utf-8", "ignore")
    m = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", txt)
    tp = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", txt)
    return (float(m[-1]) if m else -99.0), (float(tp[-1]) if tp else -99.0)


def has_audio(ffprobe, path):
    r = run([ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "csv=p=0", path], soft=True)
    return bool(r.stdout.decode("utf-8", "ignore").strip())


def decode_audio(ff, path):
    raw = run([ff, "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "pipe:1"]).stdout
    arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    return arr


def resolve_clip(clip, manifest_dir, cwd):
    if os.path.isabs(clip) and os.path.isfile(clip):
        return clip
    cands = [
        os.path.join(manifest_dir, clip),
        os.path.join(cwd, clip),
        os.path.join(SKILL_ROOT, "assets", "clips", os.path.basename(clip)),
        os.path.join(SKILL_ROOT, clip),
    ]
    for c in cands:
        if os.path.isfile(c):
            return os.path.abspath(c)
    sys.exit(f"clip not found: {clip} (looked in manifest dir, cwd, skill assets/clips)")


def cos_fade_in(arr, n):
    if n > 0:
        arr[:n] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n)))[:, None]


def cos_fade_out(arr, n):
    if n > 0:
        arr[-n:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n)))[:, None]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", default=None, help="release mp4 (CRF19); default out/<name>.mp4")
    ap.add_argument("--master", default=None, help="master mp4 (CRF15); default out/<name>-master.mp4")
    ap.add_argument("--work", default=None, help="working dir; default out/<name>-work")
    ap.add_argument("--crf", type=int, default=19, help="release CRF (default 19)")
    ap.add_argument("--skip-master", action="store_true")
    ap.add_argument("--smoke", type=float, default=None, help="override every shot dur to N seconds (quick pipeline test, both outputs still produced)")
    ap.add_argument("--ffmpeg", default=None)
    ap.add_argument("--ffprobe", default=None)
    args = ap.parse_args()

    ff = find_bin("HYPERFRAMES_FFMPEG_PATH", "ffmpeg", args.ffmpeg)
    fp = find_bin("HYPERFRAMES_FFPROBE_PATH", "ffprobe", args.ffprobe)
    manifest_path = os.path.abspath(args.manifest)
    manifest_dir = os.path.dirname(manifest_path)
    with open(manifest_path, "r", encoding="utf-8") as f:
        man = json.load(f)

    name = man.get("name") or "short"
    target_lufs = float(man.get("target_lufs", -14.0))
    target_tp = float(man.get("tp", -1.0))
    target_lra = float(man.get("lra", 9.0))
    shots = man["shots"]
    if not shots:
        sys.exit("manifest has no shots")
    if args.smoke:
        for s in shots:
            s["dur"] = args.smoke

    out_path = os.path.abspath(args.out or os.path.join("out", f"{name}.mp4"))
    master_path = os.path.abspath(args.master or os.path.join("out", f"{name}-master.mp4"))
    work = os.path.abspath(args.work or os.path.join("out", f"{name}-work"))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    os.makedirs(os.path.dirname(master_path), exist_ok=True)
    os.makedirs(work, exist_ok=True)

    # cumulative frame boundaries, identical for video and audio
    cums = [0.0]
    for s in shots:
        cums.append(cums[-1] + float(s["dur"]))
    bounds = [int(round(t * FPS)) for t in cums]
    for i in range(1, len(bounds)):
        if bounds[i] <= bounds[i - 1]:
            sys.exit(f"shot {i - 1} is shorter than one frame")
    stories = [int(s.get("story", 1)) for s in shots]
    n = len(shots)
    total_frames = bounds[-1]
    total_sec = total_frames / FPS

    master_audio = np.zeros((total_frames * (SR // FPS), 2), dtype=np.float64)
    pos = 0
    log_shots = []

    print(f"== {name}: {n} shots, {total_frames} frames / {total_sec:.2f}s, target {target_lufs} LUFS")
    for i, s in enumerate(shots):
        N = bounds[i + 1] - bounds[i]
        adur = N / FPS
        start = float(s.get("start", 0.0))
        story = stories[i]
        clip = resolve_clip(s["clip"], manifest_dir, os.getcwd())
        if not has_audio(fp, clip):
            sys.exit(f"clip has no audio stream: {clip}\nEvery shot must carry its own AI score/SFX; regenerate the clip with VideoGen or score it separately first.")

        target = float(s.get("lufs", target_lufs - 0.6))
        # ---- audio slice on the same frame range ----
        x = decode_audio(ff, clip)
        a0 = int(round(start * SR))
        a1 = a0 + N * (SR // FPS)
        seg = x[a0:a1].copy()
        if len(seg) < N * (SR // FPS):
            seg = np.vstack([seg, np.zeros((N * (SR // FPS) - len(seg), 2))])
        tmp = os.path.join(work, f"_slice_{i:02d}.wav")
        sf.write(tmp, seg, SR, subtype="FLOAT")
        lufs, _ = probe_lufs(ff, tmp)
        gain_db = target - lufs
        peak = float(np.max(np.abs(seg)))
        max_gain = 20 * np.log10(0.88 / max(peak, 1e-9))
        if gain_db > max_gain:
            gain_db = max_gain
        seg *= 10 ** (gain_db / 20.0)

        first, last = (i == 0), (i == n - 1)
        story_start = i > 0 and stories[i] != stories[i - 1]
        story_end = i < n - 1 and stories[i] != stories[i + 1]
        fi = 0.35 if first else (0.10 if story_start else 0.04)
        fo = 1.00 if last else (0.35 if story_end else 0.22)
        cos_fade_in(seg, int(fi * SR))
        cos_fade_out(seg, int(fo * SR))
        master_audio[pos:pos + len(seg)] = seg
        pos += len(seg)

        # ---- video slice ----
        fin = 0.30 if first else (0.10 if story_start else 0.07)
        fout = 0.80 if last else (0.10 if story_end else 0.07)
        cin = "black" if first else "white"
        cout = "black" if last else "white"
        vf = (f"trim=start={start}:duration={adur},setpts=PTS-STARTPTS,fps={FPS},"
              f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p,"
              f"fade=t=in:st=0:d={fin}:color={cin},fade=t=out:st={adur - fout:.4f}:d={fout}:color={cout}")
        run([ff, "-v", "error", "-y", "-i", clip, "-vf", vf, "-frames:v", str(N), "-an",
             "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-r", str(FPS),
             "-video_track_timescale", "24000", os.path.join(work, f"s{i:02d}.mp4")])
        pk_after = float(np.max(np.abs(seg)))
        log_shots.append(dict(i=i, story=story, clip=os.path.basename(clip), start=start, dur=round(adur, 3),
                              frames=N, lufs=round(lufs, 1), target_lufs=target, gain=round(gain_db, 1),
                              peak_after=round(pk_after, 3)))
        print(f"s{i:02d} S{story} {os.path.basename(clip):28s} {start:.2f}+{adur:.2f}s  LUFS {lufs:6.1f} -> {target:5.1f}  gain {gain_db:+5.1f}dB  peak {pk_after:.2f}")

    # ---- concat video ----
    with open(os.path.join(work, "list.txt"), "w", encoding="utf-8") as f:
        for i in range(n):
            # absolute paths: old ffmpeg (2018) resolves concat entries against cwd, not the list dir
            f.write("file '" + os.path.join(work, f"s{i:02d}.mp4").replace("\\", "/") + "'\n")
    bg = os.path.join(work, "bg.mp4")
    run([ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(work, "list.txt"), "-c", "copy", bg])

    # ---- master audio + two-pass loudnorm ----
    mix_wav = os.path.join(work, "mix.wav")
    sf.write(mix_wav, master_audio.astype(np.float32), SR, subtype="FLOAT")
    r = run([ff, "-hide_banner", "-nostats", "-i", mix_wav,
             "-af", f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:print_format=json", "-f", "null", "-"], soft=True)
    txt = r.stderr.decode("utf-8", "ignore")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S)
    if not m:
        sys.exit("loudnorm pass1 failed:\n" + txt[-800:])
    js = json.loads(m.group(0))
    af = (f"loudnorm=I={target_lufs}:TP={target_tp}:LRA={target_lra}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    final_wav = os.path.join(work, "mix-final.wav")
    run([ff, "-hide_banner", "-nostats", "-y", "-i", mix_wav, "-af", af, "-ar", str(SR), "-c:a", "pcm_s24le", final_wav])

    # ---- master (CRF15 video copy + AAC) ----
    if not args.skip_master:
        run([ff, "-hide_banner", "-nostats", "-y", "-i", bg, "-i", final_wav,
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-t", f"{total_sec:.3f}", "-movflags", "+faststart", master_path])

    # ---- release (CRF19 re-encode + AAC copy) ----
    rel_video = os.path.join(work, "bg-release.mp4")
    run([ff, "-hide_banner", "-nostats", "-y", "-i", bg, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "24000", rel_video])
    run([ff, "-hide_banner", "-nostats", "-y", "-i", rel_video, "-i", final_wav,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-t", f"{total_sec:.3f}", "-movflags", "+faststart", out_path])

    # ---- QC summary ----
    rel_lufs, rel_tp = probe_lufs(ff, out_path)
    pr = run([fp, "-v", "error", "-show_entries", "format=duration,size,bit_rate",
              "-show_entries", "stream=codec_name,width,height,r_frame_rate,sample_rate,channels,nb_frames",
              "-of", "json", out_path], soft=True)
    rel_log = os.path.join(os.path.dirname(out_path), f"{name}-build-log.json")
    log = dict(name=name, total=round(total_sec, 3), frames=total_frames, fps=FPS,
               target_lufs=target_lufs, target_tp=target_tp, lra=target_lra,
               output_lufs=rel_lufs, output_tp=rel_tp, release=out_path,
               master=None if args.skip_master else master_path, shots=log_shots)
    with open(rel_log, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    print("\n== DONE")
    print(f"release: {out_path}  ({os.path.getsize(out_path) / 1e6:.1f} MB)  measured {rel_lufs:.1f} LUFS / {rel_tp:.1f} dBTP")
    if not args.skip_master:
        print(f"master : {master_path}  ({os.path.getsize(master_path) / 1e6:.1f} MB)")
    print(f"log    : {rel_log}")
    try:
        info = json.loads(pr.stdout.decode("utf-8", "ignore"))["streams"]
        for st in info:
            if st.get("codec_name") in ("h264", "aac"):
                print("stream :", {k: st[k] for k in st if k in ("codec_name", "width", "height", "r_frame_rate", "sample_rate", "channels", "nb_frames")})
    except Exception:
        pass
    if abs(rel_lufs - target_lufs) > 0.6:
        print(f"WARN: measured LUFS {rel_lufs:.1f} differs from target {target_lufs} by >0.6")
    if rel_tp > target_tp + 0.2:
        print(f"WARN: true peak {rel_tp:.1f} dBFS exceeds target {target_tp}")


if __name__ == "__main__":
    main()
