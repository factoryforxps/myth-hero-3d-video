#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Convert a still / hero image into a lightweight reference image or a 1080x1920 first frame.

Usage:
  # 1024x1792 (<5MB) reference image for ImageGen `images`
  python make_ref.py assets/characters/01-pangu/hero.jpg work/ref/pangu-ref.jpg

  # 1080x1920 first frame for VideoGen `first_frame`
  python make_ref.py work/3d-pangu-hua.png work/first/3d-bg-pangu-hua.jpg --crop-hero

  # mirror horizontally (fix direction, e.g. Houyi must aim up-right)
  python make_ref.py work/3d-houyi.png work/3d-bg-houyi-flip.jpg --crop-hero --mirror
"""
import argparse
import os
import sys

from PIL import Image, ImageOps

REF_SIZE = (1024, 1792)
HERO_SIZE = (1080, 1920)
MAX_BYTES = 5 * 1024 * 1024


def cover(src, size):
    """Center-crop to the target aspect ratio, then resize."""
    tw, th = size
    w, h = src.size
    target_ratio = tw / th
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        nw = int(round(h * target_ratio))
        left = (w - nw) // 2
        box = (left, 0, left + nw, h)
    else:
        nh = int(round(w / target_ratio))
        top = (h - nh) // 2
        box = (0, top, w, top + nh)
    return src.crop(box).resize(size, Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description="Make ImageGen reference image / VideoGen first frame")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--crop-hero", action="store_true",
                    help="output 1080x1920 first frame instead of 1024x1792 reference")
    ap.add_argument("--mirror", action="store_true", help="mirror horizontally")
    ap.add_argument("--quality", type=int, default=88)
    args = ap.parse_args()

    if not os.path.isfile(args.src):
        sys.exit(f"source not found: {args.src}")
    out_dir = os.path.dirname(os.path.abspath(args.dst))
    os.makedirs(out_dir, exist_ok=True)

    img = Image.open(args.src).convert("RGB")
    if args.mirror:
        img = ImageOps.mirror(img)
    size = HERO_SIZE if args.crop_hero else REF_SIZE
    img = cover(img, size)

    q = args.quality
    while True:
        img.save(args.dst, "JPEG", quality=q, optimize=True, progressive=True)
        size_bytes = os.path.getsize(args.dst)
        if size_bytes <= MAX_BYTES or q <= 60:
            break
        q -= 6
    print(f"{args.dst}  {size[0]}x{size[1]}  {size_bytes / 1024:.0f} KB  quality={q}")
    if size_bytes > MAX_BYTES:
        sys.exit("ERROR: still larger than 5MB, lower --quality manually")


if __name__ == "__main__":
    main()
