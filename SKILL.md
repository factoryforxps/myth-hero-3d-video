---
name: myth-hero-3d-video
description: 用固定的六位中国神话 3D 人物形象（盘古、女娲、共工、后羿、黄帝、大禹）持续制作"单人物故事向"AI 短视频。当用户说"做盘古/女娲/共工/后羿/黄帝/大禹的单集/短片""继续做神话系列""用之前的六个人物再讲一个故事""国风 3D 神话短视频""复刻上一部的风格/配乐"时使用。内含角色定妆图、16 段名场面视频、统一画风公式、图生视频提示词模板、保留原片 AI 配乐的音画对齐剪辑脚本，以及发布文案与版权留档规范。
---

# Myth Hero 3D Video · 中国神话六人物系列短视频

## 这个 skill 是什么

把《中国神话·不服输》82 秒总览片（`myth-video/out/myth-full-v3.mp4`）的全部资产与方法固化下来：**六位角色的定妆形象 + 统一 3D 国风电影画风 + 每镜自带 AI 配乐的图生视频流程 + 一键成片剪辑脚本**。之后每一集只围绕**一位**人物讲一个转折，产出 25–50 秒竖屏短片，风格、人物脸、配乐质感都和总览片一脉相承。

**成片硬规格（不要改）**

- 1080×1920 · 24fps · H.264 High · yuv420p · AAC 192k 48kHz 立体声
- 响度 **-14 LUFS / TP -1 dBFS**（两遍 loudnorm linear）
- **片内无任何文字、无配音/独白**；故事靠画面 + 每镜自带的 AI 配乐与音效
- 每镜保留自己原片的配乐音轨，不得静音替换为统一 BGM（用户明确否掉过）
- 镜头间白闪 0.07s / 章节切换 0.10s / 开场黑淡入 0.3s / 结尾淡黑 0.8s

## 目录地图（相对本 skill 根目录）

```
SKILL.md
assets/
  characters/01-pangu/ 02-nuwa/ 03-gonggong/ 04-houyi/ 05-huangdi/ 06-dayu/
      hero.jpg（主定妆）+ alt-*.jpg（同角色其他状态）
  characters/99-supporting/  chiyou-fog.jpg（蚩尤雾中剪影） yinglong-storm.jpg（应龙）
  lineup/six-heroes-front.jpg   六人正面站位（盘古→女娲→共工→后羿→黄帝→大禹）
  clips/  16 段名场面（每段 ~5.17s 自带配乐）
  manifest.example.json         可直接跑的示例分镜
references/
  character-bible.md            六角色外形锚点/配色/动词库/不可变项 + 统一画风公式（**必读**）
  episode-workflow.md           单集 7 步 SOP：选题→静帧→图生视频→manifest→成片→质检→发布
  production-log.md             总览片完整制作过程、用过的工具、配乐三次演化、踩坑速查
  platform-copy-template.md     小红书/抖音/视频号发布文案与固定声明模板
scripts/
  make_ref.py                   参考图 1024×1792（<5MB）/ 首帧 1080×1920 / --mirror
  build_short.py                manifest → 成片（白闪转场 + 原片配乐对齐 + loudnorm + QC 日志）
out/example-pangu/              自测样例（9.29s 两镜成片 + 母版 + 抽帧条）
```

## 常用入口

### A. 用户说"再做一集 XX 的短片"

1. 读 `references/character-bible.md` 里该角色的档案（外形锚点、配色、动词库、不可变项）。
2. 按 `references/episode-workflow.md` 走 7 步：写 6–8 镜分镜 → `make_ref.py` 出参考图 → ImageGen 出静帧 → 裁首帧 → VideoGen 出片段 → 写 manifest → `build_short.py` 出片 → 质检 + 发布文案。
3. 已有片段够用时可跳过生成，直接写 manifest 复剪（如 `assets/clips/` 里现成的名场面）。

### B. 用户只要"把现成片段剪成一条"

写 `episode.json`（结构照 `assets/manifest.example.json`）：

```json
{
  "name": "dayu-ep01",
  "target_lufs": -14.0, "tp": -1.0, "lra": 9.0,
  "shots": [
    {"story": 1, "clip": "06-dayu-flood.mp4", "start": 0.0, "dur": 4.7, "lufs": -14.6},
    {"story": 1, "clip": "06-dayu-carve.mp4", "start": 0.0, "dur": 4.8, "lufs": -14.3},
    {"story": 2, "clip": "06-dayu-sea.mp4",   "start": 0.0, "dur": 5.05, "lufs": -13.8}
  ]
}
```

```bash
python scripts/build_short.py --manifest episode.json --out out/dayu-ep01.mp4
```

- `clip` 支持绝对路径、相对 manifest 目录、或直接写 `assets/clips/` 里的文件名。
- `story` 是章节号：同章节内白闪 0.07s，换章节白闪 0.10s + 音频淡出 0.35s。
- `lufs` 为该镜目标响度（省略则取 `target_lufs - 0.6`）；按情绪在 -15.5 ~ -12.6 间递进。
- 输出：`out/<name>.mp4`（CRF19 发布版）、`out/<name>-master.mp4`（CRF15 母版）、`out/<name>-build-log.json`（每镜切片响度/增益/峰值 + 成片实测 LUFS/TP），并在终端打印 stream 参数与偏差告警。
- ffmpeg 查找顺序：`--ffmpeg` → 环境变量 `HYPERFRAMES_FFMPEG_PATH` → `D:/wk/2026-12-16-23-57-07/saite-skill/.bin/ffmpeg.exe` → PATH。

### C. 用户给了张新图，要转参考图/首帧

```bash
python scripts/make_ref.py <src> work/ref/<角色>-ref.jpg                 # 1024×1792 参考图
python scripts/make_ref.py <src> work/first/3d-bg-<镜>.jpg --crop-hero   # 1080×1920 首帧
python scripts/make_ref.py <src> work/first/3d-bg-<镜>-flip.jpg --crop-hero --mirror  # 方向错时镜像
```

## 六角色速查（细节看 `character-bible.md`）

| 编号 | 人物 | 主定妆 | 一眼认出的锚点 | 排行/气质 | 主色 |
|---|---|---|---|---|---|
| 01 | 盘古 | `01-pangu/hero.jpg` | 巨人比例 + 野性黑长须 + 裸胸毛皮围腰红腰带 | 开篇，力量 | 深蓝黑 + 熔金 + 朱红 |
| 02 | 女娲 | `02-nuwa/hero.jpg` | 人首**金色蛇尾** + 金红汉服飘带 + 五色石 | 创世，温柔坚定 | 朱红 + 鎏金 + 夜空蓝 |
| 03 | 共工 | `03-gonggong/hero.jpg` | 炸开的**赤红长发** + 黑红鳞甲 + 深蓝水蛇尾 + 赤雷 | 怒，毁灭感 | 绯红 + 玄黑 + 冷蓝 |
| 04 | 后羿 | `04-houyi/hero.jpg`（已镜像朝右） | 束发红抹额 + 露右肩赤金皮甲 + 巨型金弓（**永远朝右上射**） | 决绝，一击定音 | 橘金 + 朱红 + 炭黑 |
| 05 | 黄帝 | `05-huangdi/hero.jpg` | 金玉冕冠 + 明黄玄黑帝袍 + 青铜战车 + 指南车金针 | 正统帝者，号令 | 明黄 + 鎏金 + 玄黑 + 雾灰 |
| 06 | 大禹 | `06-dayu/hero.jpg` | 短须 + **蓑衣** + 红腰带 + 青铜开山斧（过门不入，不回头） | 苦行，扛 | 冷青灰 + 青铜金 + 暖红 |

配角：蚩尤 = 雾中巨影双弯角青铜面具（`99-supporting/chiyou-fog.jpg`，做黄帝单集前先补一张正面定妆）；应龙 = 金鳞羽翼雷龙（`99-supporting/yinglong-storm.jpg`）。

现有可复用名场面（`assets/clips/`）：`01-pangu-chaos` `01-pangu-hua` `02-nuwa-mend-sky` `02-nuwa-create-humans` `03-gonggong-run` `03-gonggong-hit` `03-gonggong-tilt` `04-houyi-shoot` `04-houyi-revive` `05-huangdi-fog` `05-huangdi-compass` `05-huangdi-storm` `06-dayu-flood` `06-dayu-carve` `06-dayu-sea` `07-ending-vanish`。

## 统一画风公式（每条静帧提示词都带）

> Vertical 9:16 still frame from a Chinese 3D CG animated epic film, high-budget Chinese 3D donghua movie look (Unreal Engine 5 + Octane render, physically based materials, subsurface scattering skin, realistic flowing hair and silk, volumetric lighting, depth of field, film grain). Deep navy and charcoal shadows, gold and vermilion accents, cinematic rim light. No text, no letters, no watermark, no border.

一致性铁律：静帧必带该角色 `hero.jpg` 的轻量参考图（`make_ref.py` → 1024×1792，<5MB）；首句 `Keep the exact same <角色> character design from image 1 (<外形锚点>)...`；只写新场景 + 可拍动词；顶部留干净天空；视频首句 `Start from image 1.`，结尾加 `Epic, cinematic, smooth 3D animation, consistent face, costume and <尾巴/弓/斧> as image 1.`。

## 质检（出片后必做）

```bash
FF="D:/wk/2026-12-16-23-57-07/saite-skill/.bin/ffmpeg.exe"
"$FF" -hide_banner -nostats -i out/<成片>.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:|Peak:" | tail -2
"$FF" -v error -y -i out/<成片>.mp4 -vf "fps=1,scale=200:356,tile=8x5" -frames:v 1 out/<成片>-strip.jpg
```

- 画面：1080×1920 / 24fps / 时长 = 分镜和；抽帧条里人物一致、**无任何文字**、无穿帮。
- 音频：-14 ± 0.6 LUFS、TP ≤ -1.0 dBFS；接缝处不爆音、不掉音（`build_short.py` 末行会直接告警）。
- `build-log.json`：每镜 `gain`、`peak_after` 合理；出现负增益过大或峰值顶格要回听该段。
- 成片里出现脸崩/多手/方向错/没音轨 → 回退重生成该镜，不将就。

## 发布与版权留档（固定话术）

- 文案带：`花了 3 个亿 token 去制作`；末尾固定：`片中人物形象与配乐均为本人原创 AI 生成内容，仅作非商业用途展示，请勿转载、搬运或商用。`
- 勾选平台「AI 生成内容」标识；三平台文案模板见 `references/platform-copy-template.md`（工作区原稿 `myth-story/platform-copy-v3.md`）。
- **留档**：每集新建 `episodes/<name>/` 存静帧、首帧、参考图、原片、manifest、build-log、成片与母版；新造型存为 `alt-*.jpg` 不覆盖 `hero.jpg`，并同步更新 `character-bible.md`。这套留档就是美术作品/视听作品的版权证据链。

## 必须记住的坑

1. 旧版 ffmpeg 无 `xfade` → `fade color=white` + `concat`；concat 列表写**绝对路径**；裁切用 `trim` 不用 `-ss`。
2. 音画同步：48k/24fps 每帧 2000 样本，切片长度严格 `N × 2000`。
3. ImageGen 参考图必须 <5MB；VideoGen 不接受 `generate_audio` 参数（默认就有 32kHz 立体声配乐）。
4. 方向写死（`MUST aim up-right toward the suns, never left/down/off-screen`），错了就镜像首帧重生。
5. 不要用统一 BGM 覆盖原片配乐；响度靠逐镜 ebur128 增益 + 两遍 loudnorm。

## 延伸阅读

- 角色全部设定：`references/character-bible.md`
- 单集 7 步 SOP：`references/episode-workflow.md`
- 总览片完整制作历程与踩坑：`references/production-log.md`
