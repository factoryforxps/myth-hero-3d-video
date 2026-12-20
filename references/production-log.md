# 制作过程全记录 · 从 0 到《中国神话·不服输》3D 总览片（2026-12-20）

> 这份文档把六位神话人物形象从“文案 → 定妆 → 图生视频 → 配乐音效 → 剪辑成片 → 发布文案 → 沉淀 skill”的每一步、用过的 skill/工具、参数、踩过的坑全部存档。后续做任何单人物短集，都从这里继承经验，不再重复试错。

---

## 一、最终成果清单

| 成果 | 路径 | 说明 |
|---|---|---|
| 总览成片 v3（定稿） | `myth-video/out/myth-full-v3.mp4` | 81.98s / 1080×1920 / 24fps / H.264+AAC 48k / CRF19 / 约 102MB / -14.0 LUFS / TP -1.1 dBFS |
| 总览母版 v3 | `myth-video/out/myth-full-v3-master.mp4` | 同内容 CRF15 高码率母版，约 168MB |
| 17 镜构建日志 | `myth-video/out/full-build-log-v3.json` | 每镜起止、帧数、原始 LUFS、增益、峰值 |
| 历史版本（保留） | `myth-full-82s.mp4`（v1）、`myth-full-85s.mp4`（v2）、`myth-3d-12s.mp4`、`myth-3d-12s-orig-music.mp4`、`myth-hook-7s*.mp4` | 迭代证据链 |
| 3D 静帧原图 | `myth-video/assets/img3d/3d-*.png` | ImageGen 2K（1536×2688） |
| 首帧图 | `myth-video/assets/img3d/3d-bg-*.jpg` | 1080×1920，VideoGen `first_frame` |
| 参考图 | `myth-video/assets/img3d/ref-3d-*.jpg`、`ref-ending-a.jpg`、`ref-nuwa-a.jpg` | 1024×1792，<5MB |
| 图生视频片段 | `myth-video/assets/video/*.mp4` | 每段 5.17s，768×1344，24fps，自带配乐音轨 |
| 总览剪辑脚本 | `myth-video/scripts/build_full.py` | 17 镜分镜表 + 帧边界音画对齐 + 两遍 loudnorm |
| 文案 | `myth-story/script-overview-v1/v2.md`、`platform-copy-v3.md` | 逐字稿 + 三平台发布文案 |
| 固定 skill | `.workbuddy/skills/myth-hero-3d-video/` | 六角色定妆、16 段名场面、SOP、脚本、本记录 |

---

## 二、用过的 skill 与工具（全链路）

| 环节 | skill / 工具 | 用法要点 |
|---|---|---|
| 选题与文案 | 太上老君炼丹炉系列（`tslj-idea` / `tslj-script` 思路） | 从“中国神话不是让你跪着信，而是教你站起来扛”提炼出全片内核“不服输的精神图腾”；写成 6 故事 + 收尾的分镜文案 |
| 早期动效预览（废弃） | 本地 hyperframes + GSAP + SVG 内联 | 7s 钩子预览 v1（天裂/九日/印章）与 v2（金线人物剪影：女娲/后羿/盘古），验证了节奏与文案钩子，但用户要的是真 3D 电影感，最终不作为成片路线 |
| 3D 静帧 | ImageGen（2K，9:16） | `images` 带角色参考图、`aspect_ratio: 9:16`、`resolution: 2K`、`output_dir` 到 `assets/img3d` |
| 图生视频 | VideoGen（`first_frame`） | 不传 `generate_audio`（会报错）；默认产出即带 32kHz 立体声 AAC 配乐+音效 |
| 早期原创配乐尝试 | 本机 MusicGen-small（CPU，`transformers`） | 生成 score-a~f 六条候选；最终未采用为成片主轨（见下） |
| 静帧预处理 | Python + Pillow（`scripts/make_ref.py`） | 参考图压到 1024×1792、首帧裁 1080×1920、按需镜像 |
| 剪辑/混音/响度 | ffmpeg 2018 旧版 + numpy + soundfile（`scripts/build_full.py` / `build_short.py`） | 详见“音频与剪辑规范” |
| 发布文案 | `myth-story/platform-copy-v3.md` | 小红书 / 抖音 / 视频号三版 + 话题 + 置顶评论 |
| 沉淀工具 | skill-creator（WorkBuddy 5.13.2 内置） | 初始化 `myth-hero-3d-video`，补全 SKILL.md 与脚本 |

---

## 三、阶段 0：需求收敛（关键决策）

用户多轮明确后的硬约束，后续所有环节都围绕它们：

1. **中国神话 = 不服输的精神图腾**（不是“跪着信”），全片情绪要“站起来扛”。
2. **三维 3D、国风电影感**：写实比例、皮肤/金属/丝绸质感，不要 2D 插画、不要 Q 版。
3. **片内零文字、零配音/独白**；故事靠画面、配乐、音效讲。
4. **配乐必须是 AI 原创、每段独立**，并带音效推进。
5. 人物顺序最终定为：**盘古开天 → 女娲（补天 + 造人）→ 共工触山 → 后羿射日 → 黄帝战蚩尤 → 大禹治水 → 收尾**。
6. 收尾：六位英雄**正面对镜头并肩 → 推近放大 → 化为闪耀金光消散**（不背对屏幕）。
7. 发布文案要带“花了 3 个亿 token 制作”与“人物形象和音乐均为本人原创 AI 生成、非商业用途、请勿转载”。

---

## 四、阶段 1：7 秒钩子动效预览（已归档，不用于成片）

- v1：SVG 天穹下砸、裂纹描线、五色石飞入补裂；后羿九箭+九日变灰；结尾放射光 + 朱红竖排印章「不服输」。
  - 坑：GSAP 不能 tween `letterSpacing`（用 y/opacity 代替）；同 track 多音效报 `duplicate_audio_track` → 每个 clip 独立 audio track；自写 `path_len` 需按空白分词解析 `d`。
- v2：换成金铜渐变 SVG 人物（女娲举石飞石、后羿侧身拉弓镜像朝左、盘古举天）。
  - 坑：SVG 旋转用 `svgOrigin`（HTML 用 `transformOrigin`）；同一元素两次 `fromTo` 报警；盘古脚底裁切 → 上移。
- 成片：`myth-hook-7s-char.mp4`（7.04s / 30fps / -14.97 LUFS / 0 error）。
- **结论**：动效只验证了钩子节奏与文案；真正的 3D 路线从阶段 2 开始。

---

## 五、阶段 2：3D 定妆与图生视频（六角色形象如何诞生）

### 5.1 定妆流程（每位角色都走一遍）

1. **写人物设定**：一句话人设 + 4~6 个外形锚点（发型/服装/配色/专属道具）+ 不可变项。
2. **出定妆图**：ImageGen 提示词固定带画风公式（见 `character-bible.md` §一），生成 9:16 2K 静帧；不满意改锚点重生成，直到“一眼认得”。
3. **首轮三张定调**：女娲（人首蛇身举五色石）、后羿（拉满金弓）、盘古（撕裂混沌）先跑通 3D 电影感，再批量扩展其余角色与名场面。
4. **归档定妆**：每角色选 1 张 `hero.jpg` 为主参考，另有 `alt-*.jpg` 记录不同故事状态（补天/造人、撞山/天倾、劈山/入海等）。
5. **一致性复核**：所有后续静帧都带 `hero` 的轻量参考图（1024×1792，<5MB）+ 提示词首句 `Keep the exact same <角色> character design from image 1 (...)`，只描述新场景与新动作。

### 5.2 图像 → 视频

- 定稿静帧 → 裁 1080×1920 jpg 作 `first_frame` → VideoGen 提示词 `Start from image 1. ...` + 按时间顺序写动作（先…再…最后…）+ 镜头运动 + 光效粒子 + 结尾一致性句 `Epic, cinematic, smooth 3D animation, consistent face, costume and <道具/尾巴> as image 1.`
- 产出规格：约 5.17s / 768×1344 / 24fps，**自带 32kHz 立体声 AAC 音轨**（一次生成同时得到画面 + 配乐 + 音效）。
- 验收：ffmpeg 抽 0.5s 帧条（`fps=2,scale=250:-1,tile=5x2`）逐格看脸、手、服装、朝向。

### 5.3 实际踩过的角色坑

| 问题 | 处理 |
|---|---|
| 后羿箭向画面**左侧出画**（方向错） | 首帧水平镜像（`ImageOps.mirror`）重生成 + 提示词写死 `MUST aim up-right toward the suns, never left/down/off-screen`；定妆图也固定为朝右版 |
| 女娲补天做了两遍 | 保留五色石补天，去掉火雨版，新增“河岸造人”镜（掌中金色泥人苏醒） |
| 收尾“背影看云海”不合意 | 改成六英雄正面并肩单镜（vanish）：推近放大 → 金光爆亮 → 光子上升消散 |
| 盘古/众神同框难 | 用 `assets/lineup/six-heroes-front.jpg` 定六人左右站位：盘古、女娲、共工、后羿、黄帝、大禹 |
| 参考图过 5MB 被拒 | 先压成 1024×1792 jpg（约 0.3~0.6MB）再传 |
| 人物糊脸/多手 | 简化动作描述、加 `consistent face/body`，或换更简洁的首帧重生成 |

---

## 六、阶段 3：配乐与音效方案的三次演化（最重要的一课）

### 方案 A：外部生成配乐（MusicGen-small，本机 CPU）——未采用

- `gen_music.py` / `gen_music2.py`：`facebook/musicgen-small` 权重下到 `myth-video/models/musicgen-small`，CPU 8 线程约 130s/条，生成 13.5s 候选 score-a~f。
- 选了 score-c（调性最稳、末尾渐强），再按秒点叠音效：riser、impact-bass、9×pop、whoosh、click，分轨调 rms 后混音（`mix_audio.py`），两遍 loudnorm 到 -14 LUFS。
- 坑：`impact-bass` rms 0.56 过响，需压到 0.2~0.46；bgm/sfx 要分别统计 rms 再配平。
- **结论**：技术上行得通，但和画面动作是“两张皮”，合成后用户明确反馈“音乐变味了，不如每段 5 秒原片自带的配乐好听”。

### 方案 B（用户否掉）

把各段原片音轨静音，统一换成同一条 MusicGen 配乐。问题：每段动作高潮点对不上，整体情绪变平。

### 方案 C：每镜保留自己原片的 AI 配乐 + 音效，按剪辑点裁接（最终方案）

1. 每段 VideoGen 原片都自带完整配乐+音效（峰值/响度各不相同，如 -9.5 ~ -12.8 LUFS）。
2. `build_short.py` / `build_full.py` 对每一镜：
   - **画面**按与音频相同的帧区间 `trim`（绝对不用 `-ss`，旧版 ffmpeg 会漂移）→ 1080×1920 / 24fps / CRF15 中间片。
   - **音频**从原片解码 48k 双声道 float，按 `帧数 × 2000` 样本切片，与画面逐样本对齐。
   - 用 `ebur128` 测该切片响度，按章节目标值给增益；峰值限 0.88（约 -1.1 dBFS）。
   - 段首/段尾做余弦淡入淡出，避免接缝爆音。
3. 全片拼接后用 `ebur128` 复测，最后两遍 `loudnorm=I=-14:TP=-1:LRA=9:linear=true`。
4. 响度设计：**按章节递进**——开篇盘古 -15.3 → 女娲 -15.0/-14.9 → 共工 -14.3 → 后羿 -13.9 → 黄帝 -13.6 → 大禹 -14.0 → 收尾 -12.6，越到高潮越响，结尾最饱满。

**最终成片响度**：-14.0 LUFS / TP -1.1 dBFS（完全达标）。
**听感验收**：各章节接缝处 `gap` 检测（-0.03~+0.03s）无爆音、无掉音。

### 剪辑节奏与转场规范（沿用至单集）

- 章节内镜头切换：白闪 0.07s；章节切换：白闪 0.10s；开场黑淡入 0.3s；结尾淡黑 0.8s。
- 对应音频淡入/淡出：首镜 0.35/—、章节首 0.10、章节末 0.35、章内 0.04/0.22、末镜淡出 1.0s。
- 每镜时长 4.2~5.1s，单镜不用满 5.17s，给转场留余量。

---

## 七、阶段 4：总览片三次剪辑迭代

| 版本 | 时长 | 改动 | 结果 |
|---|---|---|---|
| v1（`myth-full-82s.mp4`） | 81.96s / 1967 帧 | 17 镜，女娲仅补天，收尾日出 | 首次实现每段保留原片配乐，接缝无爆音 |
| v2（`myth-full-85s.mp4`） | 85.04s / 2041 帧 | 女娲段改“补天+造人”（去火雨）；收尾改“背影看云海 → 白闪 → 六英雄正面转身” | 用户觉得背影段不好，再改 |
| v3（`myth-full-v3.mp4`） | 81.98s / 1967 帧 | 收尾改单镜“正面并肩 → 放大 → 化金光消散”；其他不动 | **定稿** |

---

## 八、阶段 5：文案与发布

- 逐字稿：`myth-story/script-overview-v2.md`（六段 + 收尾，约 82s 口播版，成片未用配音）。
- 三平台发布文案：`myth-story/platform-copy-v3.md`（小红书 / 抖音 / 视频号），统一带：
  - “花了 3 个亿 token 去制作”梗；
  - “片中人物形象与配乐均为本人原创 AI 生成内容，仅作非商业用途展示，请勿转载、搬运或商用。”；
  - 话题标签 + 置顶评论 + 备用回复。
- 版权建议（已答复用户）：六位角色可作**美术作品**登记、成片可作**视听作品**、文案可作**文字作品**；保留提示词、首帧、迭代记录、时间戳与工程脚本作为创作证据。

---

## 九、阶段 6：沉淀为固定 skill `myth-hero-3d-video`

- 归档六角色定妆（`assets/characters/01-pangu … 06-dayu`）+ 配角（`99-supporting`）+ 六人站位图（`assets/lineup`）。
- 归档 16 段名场面片段（`assets/clips/`），可直接复用或作为新角色的画风基准。
- 固化为可执行脚本：`scripts/make_ref.py`（参考图/首帧/镜像）、`scripts/build_short.py`（manifest → 成片，含原片配乐对齐、白闪转场、响度规范、质检摘要）。
- 自测样例：`out/example-pangu/ep-example-pangu.mp4`（2 镜 9.29s，由 `assets/manifest.example.json` 构建，-14.0 LUFS / -4.4 dBTP，抽帧条 `strip.jpg` 验收通过）。
- 后续单集只要补“新镜头”的静帧与图生视频，再写一份 manifest，就可以一键出片。

---

## 十、技术坑位速查（复用前必读）

1. **旧版 ffmpeg（2018）**：没有 `xfade`、`-ss` 精确定位不可靠 → 用 `trim=start=..:duration=..` + `fade color=white` + `concat`；`concat` 列表里必须写**绝对路径**（它按 cwd 解析，不按 list 所在目录）。
2. **音画对齐**：48k / 24fps → 每帧 2000 样本，切片长度必须是 `N × 2000`，不要按秒数浮点算。
3. **响度**：每镜先 `ebur128` 测原片切片，再按章节目标增益；峰值限 0.88；最后两遍 loudnorm（第一遍 print_format=json 取 measured_*，第二遍 linear=true）。
4. **参考图 5MB 限制**：ImageGen 的 `images` 必须先压到 1024×1792 jpg。
5. **VideoGen 无 `generate_audio` 参数**，默认就带音轨；校验 `ffprobe` 有 `aac 32000 Hz 2ch`。
6. **方向写死**：弓箭/劈砍/撞击的方向在提示词里用 `MUST ... never ...` 明确约束，必要时镜像首帧。
7. **抽帧验收**：静帧看全图；视频看 0.5s 帧条；成片看 1s 抽帧条（`fps=1,scale=200:356,tile=8x5`）。
8. **文案禁区**：不写“中国神话是让你跪着信”；不出现任何字幕；不写错人物顺序。

---

## 十一、给后续创作的建议

- 单集选题优先从“名场面动词”出发（例如“大禹三过家门而不入”“后羿一箭化九日”），一集只讲一个转折。
- 复用 `hero.jpg` 定妆前，先确认本次需要的道具/朝向；如需新造型，生成后先存 `alt-*.jpg`，不要覆盖 `hero.jpg`。
- 要让系列有辨识度，可以固定：开场 1 镜名场面 + 结尾 1 镜“金光余韵”，中间 5~7 镜推进。
- 每次发布都保留原始静帧、首帧、片段、manifest、构建日志，形成完整证据链。
