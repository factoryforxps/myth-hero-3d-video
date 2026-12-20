# myth-hero-3d-video · 中国神话六人物 3D AI 短视频 Skill

一套可复用的 **WorkBuddy / Claude Skill**：固定六位中国神话人物的 3D 国风形象，持续制作"单人物故事向"竖屏 AI 短视频（25–50 秒 / 1080×1920 / 24fps / 无字幕无配音 / 每镜自带 AI 配乐与音效 / -14 LUFS）。

> 所有人物形象与配乐均为原创 AI 生成内容，仅作非商业用途展示，请勿转载、搬运或商用。

## 里面有什么

| 路径 | 内容 |
|---|---|
| `SKILL.md` | Skill 入口：触发场景、目录地图、快速用法、六角色速查、质检与发布规范 |
| `references/character-bible.md` | 六角色定妆设定：外形锚点、配色、故事母题、可拍动词库、不可变项、统一画风公式 |
| `references/episode-workflow.md` | 单集 7 步 SOP：选题 → 参考图 → ImageGen 静帧 → VideoGen 图生视频 → manifest → 成片 → 质检发布 |
| `references/production-log.md` | 82 秒总览片完整制作过程：用过的 skill/工具、配乐与音效方案三次演化、踩坑速查 |
| `references/platform-copy-template.md` | 小红书 / 抖音 / 视频号发布文案与原创声明模板 |
| `assets/characters/` | 六位主角定妆图（`hero.jpg` + `alt-*.jpg`）+ 配角（蚩尤、应龙） |
| `assets/lineup/six-heroes-front.jpg` | 六英雄正面站位图 |
| `assets/clips/` | 16 段可复用名场面片段（每段约 5.17s，自带 32kHz 立体声 AI 配乐+音效） |
| `scripts/make_ref.py` | 参考图 1024×1792（<5MB）/ 首帧 1080×1920 / 一键镜像 |
| `scripts/build_short.py` | manifest → 成片：原片配乐逐镜响度对齐、白闪转场、两遍 loudnorm、母版+发布版+构建日志 |
| `assets/manifest.example.json` | 可直接运行的示例分镜（盘古 2 镜） |

## 六位主角

| 编号 | 人物 | 一眼认出的锚点 |
|---|---|---|
| 01 | 盘古 | 巨人比例 + 野性黑长须 + 裸胸毛皮围腰红腰带 |
| 02 | 女娲 | 人首金色蛇尾 + 金红汉服飘带 + 五色石 |
| 03 | 共工 | 炸开的赤红长发 + 黑红鳞甲 + 深蓝水蛇尾 + 赤雷 |
| 04 | 后羿 | 束发红抹额 + 露右肩赤金皮甲 + 巨型金弓（永远朝右上射） |
| 05 | 黄帝 | 金玉冕冠 + 明黄玄黑帝袍 + 青铜战车 + 指南车金针 |
| 06 | 大禹 | 短须 + 蓑衣 + 红腰带 + 青铜开山斧（过门不入，不回头） |

## 快速使用

```bash
# 1) 图片预处理：参考图 / 首帧 / 镜像
python scripts/make_ref.py assets/characters/04-houyi/hero.jpg work/houyi-ref.jpg
python scripts/make_ref.py work/3d-houyi.png work/3d-bg-houyi.jpg --crop-hero --mirror

# 2) 按分镜清单出片（发布版 + 母版 + build-log.json）
python scripts/build_short.py --manifest assets/manifest.example.json --out out/ep.mp4
```

> 脚本需要 Python 3 + `numpy`、`soundfile`、`Pillow`，以及 ffmpeg/ffprobe（旧版 2018 ffmpeg 亦可；可用 `--ffmpeg` 或环境变量 `HYPERFRAMES_FFMPEG_PATH` 指定）。生成静帧/视频需要支持 ImageGen 与 VideoGen 的 WorkBuddy 环境。

## 核心原则

- **一致性**：每条静帧都带角色 `hero.jpg` 参考图 + 固定画风公式，只写新场景与新动作。
- **配乐**：每段图生视频自带 AI 配乐与音效，剪辑时逐镜保留原声、按章节响度递进（-15.5 → -12.6 LUFS），不得静音替换成统一 BGM。
- **成片规格**：1080×1920 / 24fps / H.264 High / AAC 192k 48k 立体声；两遍 loudnorm 到 -14 LUFS / TP -1 dBFS。
- **零文字零配音**：片内不出现任何文字，故事靠画面、配乐、音效推进。
- **版权留档**：提示词、参考图、首帧、片段、manifest、构建日志、成片全部保留。


## P1《盘古开天辟地》· 4K 60 秒成片（2026-12）

- 成片下载：[pangu-ep01-4k.mp4](https://github.com/factoryforxps/myth-hero-3d-video/releases/download/p1-4k/pangu-ep01-4k.mp4)
- Release 页：https://github.com/factoryforxps/myth-hero-3d-video/releases/tag/p1-4k
- 规格：3840×2160 / 24fps / 60.0 秒 / 2.39:1 遮幅 / H.264 / -14.2 LUFS；HEVC 母版与完整构建日志见 `episodes/pangu/ep01/build-log.json`。
- 文案：宇宙大爆炸纪录片版，10 句短句，中文纪录片男声旁白 + 中英双语字幕；已按科学考据把“38万年”归位为宇宙透明节点，不再与地球生命混淆。
- 配套文件：`episodes/pangu/ep01/`（缩略图、构建日志、配音脚本、成片脚本、manifest）。
- 备注：第 10 镜因 VideoGen 额度耗尽，改用已通过的 4K 静帧缓慢推近，配乐沿用第 9 镜。
