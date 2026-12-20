# 单人物 AI 短视频制作 SOP（myth-hero-3d-video）

目标：每次只讲**一位**神话人物的故事，产出一条 25–50 秒、9:16、3D 国风、无字幕无配音、每镜头自带独立 AI 配乐+音效、-14 LUFS 的成片。

## 0. 环境与路径

- 项目根：`D:/wk/2026-12-16-23-57-07`
- 旧工程参考（可复用字体/音效/脚本思路）：`myth-video/`（成片 `out/myth-full-v3.mp4`）
- ffmpeg / ffprobe：`D:/wk/2026-12-16-23-57-07/saite-skill/.bin/ffmpeg.exe`、`ffprobe.exe`（2018 老版本：无 xfade，需用 `fade color=white` + concat；不支持 `-ss` 精确定位用 `trim` filter）
- 工具：ImageGen（静帧，2K，9:16）、VideoGen（图生视频 `first_frame`，约 5.17s / 768×1344 / 24fps，**自带 32kHz 立体声配乐**）
- 工具注意：
  - ImageGen `images` 传参考图必须 **< 5MB**（报 `Image exceeds 5242880-byte`），先 `make_ref.py` 转 1024×1792 jpg（约 0.3MB）。
  - VideoGen 不接受 `generate_audio` 参数（会报错），默认就有音轨。
  - 旧版 ffmpeg 无 `xfade`，转场用 fade in/out 到白色再 concat。

## 1. 选题与分镜（约 10 分钟构思）

- 先定“人物故事内核一句话 + 6–8 个镜头”：**名场面 → 危机 → 蓄力 → 高潮动作 → 结果/余韵**。
- 每镜 ≈ 4.2–5.1 秒，总长 = 镜头时长之和；片内**不出现文字、无配音**。
- 写清楚每镜：参考定妆图、新场景、动作、镜头运动、前后镜头的色彩衔接。
- 每镜尽量带一个“可拍的动词”：撕裂、举起、拉满弓、松弦、劈下、撞山、托举、回头。

## 2. 静帧（ImageGen）

1. `python scripts/make_ref.py assets/characters/<角色>/hero.jpg work/ref/<角色>-ref.jpg`
2. 调用 ImageGen：
   - `images: [".../ref/<角色>-ref.jpg"]`
   - `aspect_ratio: "9:16"`, `resolution: "2K"`, `name: "<ep>-sNN"`, `output_dir: "<项目>/assets/img3d"`
   - 提示词模板：
     `Keep the exact same <角色> character design from image 1 (<外形锚点>). Create a new vertical 9:16 3D CG animated epic film still: [新场景+动作+光效+镜头]. <统一画风公式>. Top area sky with clean space. No text, no letters, no watermark, no border.`
3. 验收：抽缩略预览看人物是否一眼认得、脸/服装/道具/方向是否正确、顶部是否留白。
4. 裁首帧：`python scripts/make_ref.py <png> <jpg> --crop-hero`，生成 1080×1920 的 0.5MB 左右 jpg（这个直接作 VideoGen 的 `first_frame`）。

## 3. 图生视频（VideoGen）

- `first_frame: ".../3d-bg-<name>.jpg"`，`name: "clip-<ep>-sNN"`，`output_dir: "<项目>/assets/video"`
- 提示词：`Start from image 1. 3D CG Chinese mythology animated film. [按时间顺序写动作：先…再…最后…；写镜头运动、光效、粒子、衣摆]. Epic, cinematic, smooth 3D animation, consistent face, costume and <关键道具/尾巴> as image 1.`
- 方向要写死（后羿：`MUST shoot up-right toward the suns, never left/down/off-screen`）。
- 验收：`ffmpeg -i clip.mp4 -vf "fps=2,scale=250:-1,tile=5x2" -frames:v 1 out/qc/<clip>-half.jpg` 看半秒条。
  - 人物糊脸/多手 → 加“consistent face/body”，重生成或换更简单动作。
  - 方向错（后羿射左/出画）→ 镜像首帧 `ImageOps.mirror` 再生成，并写死方向约束。
  - 每个新片段必须自带音轨（`ffprobe` 应看到 `aac 32000 Hz 2ch`）；如果没音轨，需重生成或在混音阶段另配。

## 4. 拼成片（manifest + build_short.py）

写 `episode.json`（示例见 `assets/manifest.example.json`）：

```json
{
  "name": "pangu-ep01",
  "shots": [
    {"story": 1, "clip": "assets/video/clip-pangu-chaos.mp4", "start": 0.0, "dur": 4.6, "lufs": -14.6},
    {"story": 1, "clip": "assets/video/3d-clip-pangu.mp4",   "start": 0.0, "dur": 4.2, "lufs": -14.6},
    {"story": 2, "clip": "assets/video/clip-pangu-hua.mp4",   "start": 0.05, "dur": 4.7, "lufs": -14.0}
  ]
}
```

- `story`：章节号；同 chapter 内镜头间白闪 0.07s、音频淡入 0.04s/淡出 0.22s；章节切换白闪 0.10s、音频淡入 0.10s/淡出 0.35s；首镜黑淡入 0.3s，末镜淡黑 0.8s。
- `dur` 是目标时长，脚本按 24fps 帧取整对齐；`lufs` 是该镜目标响度（默认 -14.6，按情绪在 -15.5~-12.6 间调）。
- `clip` 可以是绝对路径、相对 manifest 所在目录、或直接写 `assets/clips/` 里的文件名（如 `"06-dayu-flood.mp4"`）。
- 运行（可先加 `--smoke 2` 用 2 秒/镜快速跑通管线，确认无误再跑完整版）：

```bash
python scripts/build_short.py --manifest episode.json --out out/pangu-ep01.mp4
```

- 可参考已通过的样例 `assets/manifest.example.json` 与产物 `out/example-pangu/ep-example-pangu.mp4`（2 镜 9.29s，-14.0 LUFS / -4.4 dBTP）。
- 建议每集建 `episodes/<name>/` 留档（静帧、首帧、参考图、原片、manifest、build-log、成片、母版）。
- 背景知识、工具历史与踩坑全记录见 `references/production-log.md`。

脚本自动：逐镜裁切+转 1080×1920/24fps/CRF15 + 白闪转场 → 拼接画面 → 按帧边界从原片解码音频、逐镜测 LUFS 调增益（峰值限 0.88）、加淡入淡出 → 两遍 loudnorm（I=-14, TP=-1, LRA=9）→ mux → 输出两份（母版 + CRF19 发布版）与 `build-log.json`。

## 5. 质检清单

```bash
FP="D:/wk/2026-12-16-23-57-07/saite-skill/.bin/ffprobe.exe"
FF="D:/wk/2026-12-16-23-57-07/saite-skill/.bin/ffmpeg.exe"
"$FP" -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels,nb_frames -of default=nw=1 out/<成片>.mp4
"$FF" -hide_banner -nostats -i out/<成片>.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|Peak:" | tail -2
"$FF" -v error -y -i out/<成片>.mp4 -vf "fps=1,scale=200:356,tile=8x5" -frames:v 1 out/qc/<成片>-strip.jpg
```

逐项过：1080×1920 / 24fps / H.264 High / AAC 48k 立体声 / 时长 = 分镜和；响度 -14±0.5 LUFS、TP ≤ -1.0 dBFS；切点处 `gap(-0.03..+0.03s)` 无爆音；抽帧条里人物一致、无文字、无穿帮；有问题的镜头回退重生成。

## 6. 发布与留档

- 文案套 `myth-story/platform-copy-v3.md`：标题+正文+话题+封面+置顶评论。
- 末尾固定：`片中人物形象与配乐均为本人原创 AI 生成内容，仅作非商业用途展示，请勿转载、搬运或商用。`
- 勾选平台「AI 生成内容」标识；**保留**提示词、首帧、生成片段、工程脚本、成片（版权登记/维权证据）。
- 新角色的定妆图验收后，归档到 `assets/characters/<编号-拼音>/` 并更新 `references/character-bible.md`；新配角先补定妆再进单集。
