# 中国神话 3D 角色定妆设定集（Character Bible v1 · 2026-12-20）

六位主角来自 82 秒总览片 `myth-video/out/myth-full-v3.mp4`（盘古开天 → 女娲补天+造人 → 共工触山 → 后羿射日 → 黄帝战蚩尤 → 大禹治水）。
本设定集用于后续**单人物系列 AI 短视频**保持同一张脸、同一套衣服、同一种画风。

---

## 一、全系列统一规则

### 1. 画风公式（每条静帧提示词都要带）
> Vertical 9:16 still frame from a Chinese 3D CG animated epic film, high-budget Chinese 3D donghua movie look (Unreal Engine 5 + Octane render, physically based materials, subsurface scattering skin, realistic flowing hair and silk, volumetric lighting, depth of field, film grain). Deep navy and charcoal shadows, gold and vermilion accents, cinematic rim light. No text, no letters, no watermark, no border.

- 画幅：9:16 竖屏；2K 生成（1536×2688）→ 裁 1080×1920。
- 质感：3D CG 国漫电影感（偏写实比例、皮肤纹理、金属/丝绸/毛皮质感），不要 2D 扁平插画、不要 Q 版。
- 每张图都要留**顶部干净天空/云层**，方便构图与后续加版式。
- 禁止：文字、字母、水印、边框、logo、现代物品、脸部崩坏、多人重复。

### 2. 一致性铁律
1. **永远带定妆参考图**：调用 ImageGen 时把该角色的 `hero.jpg`（先转 1024×1792 轻量图，<5MB）放进 `images`，提示词开头固定：
   `Keep the exact same <角色英文名> character design from image 1 (<外形锚点>)...`
2. 只写“新场景 + 新动作”，**不要重新描述会覆盖原设定的五官/发型/配色**；新道具也要声明是临时场景。
3. 视频阶段：先把定稿静帧裁成 1080×1920 `jpg` 做 `first_frame`；提示词首句 `Start from image 1. ...`，动作动词用具体、可拍的（举起/劈下/回头/推近/镜头缓推并上摇），结尾加
   `Epic, cinematic, smooth 3D animation, consistent face, costume and [tail/bow/axe] as image 1.`
4. 生成的每段图生视频约 **5.17 秒 / 768×1344 / 24fps，自带 32kHz 立体声配乐+音效**——每段保留原声，不要静音替换。
5. **方位陷阱**（已踩过）：后羿必须朝**右上方**射日（定妆图已镜像为朝右）；画面里写死 `MUST aim up-right toward the suns, never shoot left, down, or off-screen`。共工撞山朝右→山体在右；大禹开山朝右下劈。

### 3. 成片规格（沿用总览片）
- 1080×1920 / 24fps / H.264 High / yuv420p；音频 AAC 192k 48kHz 立体声；两遍 loudnorm 到 **-14 LUFS / TP -1 dB**。
- **片内不出现文字、无配音/独白**；故事靠画面、独立配乐与音效。若单集需要旁白，另行确认后再开。
- 镜头间：常规白闪 0.07s；章节切换白闪 0.10s；开场黑淡入 0.3s、结尾淡黑 0.8s；每段音频保留原声并做段首尾淡入淡出（详见 `references/episode-workflow.md`）。
- 单集约 **25–50 秒**（5–10 个 5 秒镜头）。

### 4. 发布/版权固定话术
- 文案必须带：`片中人物形象与配乐均为本人原创 AI 生成内容，仅作非商业用途展示，请勿转载、搬运或商用。`
- 发布时勾选平台「AI 生成内容」标识。
- 素材与提示词全部留档（本设定集 + 原图 + 工程脚本），作为版权登记与维权证据链。

---

## 二、六位主角档案

素材目录：`assets/characters/<编号-拼音>/`，建议 `hero.jpg` 为主参考，`alt-*.jpg` 为同角色其他造型/状态参考。

### 01 盘古 Pangu —— 开天辟地的巨人
- **定妆图**：`assets/characters/01-pangu/hero.jpg`（撕裂混沌巨蛋）；备选 `alt-lift-sky.jpg`（双手撑天）、`alt-hua-world.jpg`（身化山河，卧姿）。
- **一句话**：赤裸上身的远古巨人，肌肉夸张、野性长须，凭一双肉掌把天地撑开。
- **外形锁定**：colossal muscular East Asian giant；wild long black hair + long wild beard；**bare chest**；rough fur-and-leaf loincloth with a crimson-red sash；赤脚；金色神光勾边。
- **识别锚点**：**比山还大的体型 + 野生黑长须 + 裸胸毛皮围腰红腰带**。画面里永远比周围元素巨大一个量级。
- **色彩/光**：深蓝黑混沌 + 熔金/琥珀神光，朱红腰带点睛；逆光轮廓光。
- **故事母题**：混沌巨蛋、双手撑天、脚踏大地、身化日月山河、开天斧（后期单集可引入）、与女娲/共工/后羿同框时站队首。
- **动作动词库**：roars and tears the dome open / pushes the sky up with both palms / strains and rises / collapses and dissolves into golden light and rivers / swings a colossal axe。
- **不可变**：胸甲/上衣（不能穿甲或长袍）；胡须发型；红腰带；巨人比例。
- **静帧参考提示（新场景）**：
  > Keep the exact same Pangu character design from image 1 (colossal muscular giant with wild long black hair, long wild beard, bare chest, fur-and-leaf loincloth with red sash). Create a new vertical 9:16 3D CG... [新场景与动作] ...Top area sky with clean space. No text, no letters, no watermark, no border.

### 02 女娲 Nüwa —— 补天造人的创世女神
- **定妆图**：`assets/characters/02-nuwa/hero.jpg`（人首蛇身举五色石）；备选 `alt-create-humans.jpg`（河岸造人）、`alt-fire-rain.jpg`（天裂火雨）。
- **一句话**：人身蛇尾的创世 goddess，金红华服飘带，手托五色神石补苍天，又捏黄土造人。
- **外形锁定**：beautiful East Asian goddess；human upper body + long **golden-scaled serpent tail**（腿部以下是蛇尾，不是双脚）；long flowing black hair with gold hairpins and gold crown；layered **gold and vermilion silk Hanfu**（广袖、露肩/齐胸）；long floating ribbons。
- **识别锚点**：**金色鳞片蛇尾 + 金红汉服飘带 + 手中五色发光石**。蛇尾是最强符号，任何镜头都要露尾。
- **色彩/光**：朱红、鎏金、米金 + 深蓝夜空；五色石分别发金、青蓝、翠绿、白、朱红五种光。
- **故事母题**：天裂火雨、五色石补天、鳌足撑四极、捏黄土造人、吹仙气让泥人苏醒、蛇尾盘坐河岸。
- **动作动词库**：raises her arm holding the glowing stone / stones rise in arcs toward the crack / coils her serpent tail / shapes little golden clay figures in her palm / breathes golden light onto them。
- **不可变**：蛇尾（绝不画成双腿）；金冠+金发簪；金红汉服；飘带；五色石发光属性。
- **静帧参考提示（新场景）**：
  > Keep the exact same goddess Nüwa character design from image 1 (beautiful East Asian goddess with human upper body and long golden-scaled serpent tail, long black hair with gold hairpins, layered gold and vermilion silk Hanfu with floating ribbons). Create a new vertical 9:16 3D CG... [新场景与动作] ...No text, no letters, no watermark, no border.

### 03 共工 Gonggong —— 怒触不周山的水神
- **定妆图**：`assets/characters/03-gonggong/hero.jpg`（踏浪冲锋挥拳）；备选 `alt-hit-mountain.jpg`（撞山崩裂）、`alt-sky-tilt.jpg`（天倾西北）。
- **一句话**：赤发赤瞳的狂暴水神，黑红铜甲、下身缠着深蓝水蛇尾，掀起洪水与赤雷撞向不周山。
- **外形锁定**：gigantic furious muscular East Asian warrior；**wild long crimson-red hair** and burning red eyes；crimson and black **bronze scale armor**；a huge coiling **dark-blue water-serpent tail** around his waist/lower body；红色披风/裙甲。
- **识别锚点**：**炸开的赤红长发 + 黑红鳞甲 + 深蓝水蛇尾 + 赤色闪电**。
- **色彩/光**：绯红、玄黑、冷蓝水浪、赤红闪电；和女娲的暖金/后羿的橘金要一眼区分。
- **故事母题**：怒冲、踏浪、挥拳撞不周山、天柱崩裂、天倾西北地陷东南、星河倾泻、洪水东流。
- **动作动词库**：charges across surging water / draws back his fist and smashes the sky-pillar / shockwave of dust and red lightning / roars as rocks explode / stands tiny on the broken cliff。
- **不可变**：赤红发色与赤瞳；黑红甲；深蓝蛇尾；狂暴气质（不是儒将）。
- **静帧参考提示（新场景）**：
  > Keep the exact same Gonggong character design from image 1 (gigantic furious warrior, wild long crimson-red hair, crimson and black bronze scale armor, dark-blue water-serpent tail). Create a new vertical 9:16 3D CG... [新场景与动作] ...No text, no letters, no watermark, no border.

### 04 后羿 Houyi —— 射落九日的弓神
- **定妆图**：`assets/characters/04-houyi/hero.jpg`（**已镜像，朝右举弓**）；备选 `alt-land-revive.jpg`（九日射落后的回春大地，纯景无人）。
- **一句话**：束发红抹额的弓神，赤金皮甲露右肩，拉满一张雕金巨弓，一箭化九道金光射落九日。
- **外形锁定**：strong heroic East Asian man；**topknot with crimson headband**；bare right shoulder/arm；**vermilion and gold leather armor** with gold shoulder guard；red sash；ornate **golden great bow** and glowing golden arrows。
- **识别锚点**：**高束发髻 + 红抹额 + 露右肩赤金皮甲 + 巨型金弓**。方向永远朝右上方射。
- **色彩/光**：橘金、朱红、炭黑；十日天空橙红热浪，箭光为亮金。
- **故事母题**：十日并出、大地焦裂、拉满弓、松弦一箭化九、九日成炭坠落、独日当空、焦土回青。
- **动作动词库**：draws the ornate golden bow at full draw / releases with a snap / arrow streaks up-right and splits into nine golden beams / each struck sun dims into a smoldering ember / turns his head toward the lone sun。
- **不可变**：拉弓朝右上方；金弓造型；红抹额+发髻；右肩裸露；不换现代武器。
- **静帧参考提示（新场景）**：
  > Keep the exact same Houyi character design from image 1 (heroic archer with topknot and crimson headband, bare right shoulder, vermilion and gold leather armor, ornate golden bow). Create a new vertical 9:16 3D CG... If he shoots, the arrow MUST fly up-right toward the suns, never left/down/off-screen. ...No text, no letters, no watermark, no border.

### 05 黄帝 Xuanyuan Yellow Emperor —— 涿鹿定天下的帝者
- **定妆图**：`assets/characters/05-huangdi/hero.jpg`（金甲玄黄袍立于青铜战车，侧旁指南车金针发光）。
- **一句话**：头戴金玉冕冠、身披明黄玄黑帝王袍的轩辕黄帝，站在青铜战车上，靠指南车金针破开大雾定天下。
- **外形锁定**：tall majestic East Asian man；**gold and jade crown**（冕冠垂旒）；long black hair；**yellow and black imperial robes** with gold armor pieces、red sash、wide sleeves；commanding pose；伴战车/青铜**指南车**，车上金色指路金人。
- **识别锚点**：**明黄+玄黑帝王袍 + 金玉冕冠 + 指南车金针**。全片最“正统帝王”的一位，区别于赤膊的盘古、赤发的共工。
- **色彩/光**：明黄、鎏金、玄黑、雾灰；指南车光柱为亮金。
- **故事母题**：涿鹿浓雾、黄帝立于战车号令、指南车金针破雾、应龙行云布雨、风伯雨师、蚩尤旗倒、云开日出。
- **动作动词库**：stands on the bronze war chariot and raises one arm forward / the golden pointer shines and cuts a path through the fog / robes and banners whip in wind / commands the army forward。
- **不可变**：冕冠+黄黑帝袍；不要换成铠甲武将或平民；指南车为青铜车+金色小人。
- **静帧参考提示（新场景）**：
  > Keep the exact same Yellow Emperor character design from image 1 (tall majestic man with gold and jade crown, yellow and black imperial robes, gold armor pieces, red sash, on a bronze war chariot with a golden south-pointing compass chariot). Create a new vertical 9:16 3D CG... [新场景与动作] ...No text, no letters, no watermark, no border.

### 06 大禹 Yu the Great —— 三过家门而不入的治水者
- **定妆图**：`assets/characters/06-dayu/hero.jpg`（山脊挥开山斧劈山）；备选 `alt-sea-tamed.jpg`（洪水入海，背影过茅屋不入）。
- **一句话**：短须束发、披蓑衣红腰带的治水英雄，握着青铜开山斧劈山凿峡，把洪水导流入海，路过亮灯茅屋也不回头。
- **外形锁定**：strong heroic East Asian man with weathered face；short beard；tied black hair；**straw rain cape（蓑衣）** over hemp tunic；crimson-red sash；bronze-and-gold **divine mountain-opening axe**；草鞋/绑腿。
- **识别锚点**：**蓑衣 + 短须 + 红腰带 + 青铜金纹开山斧**。和黄帝（帝冠黄袍）、后羿（红抹额金弓）明显区分。
- **色彩/光**：冷青灰暴雨洪水 + 青铜金斧光 + 暖红腰带；转场后金青日出。
- **故事母题**：洪水滔天、堤坝溃决、挥斧劈山开峡、洪水改道东流入海、远山茅屋亮灯、过门不入、百川归海。
- **动作动词库**：swings the giant glowing bronze axe down / a crack splits the mountain and water bursts through / walks away along the ridge past the glowing cottage without looking back / stands on the ridge overlooking the calm river and sea。
- **不可变**：蓑衣与开山斧；短须；不穿帝王华服；不回头（“过门不入”是人物内核）。
- **静帧参考提示（新场景）**：
  > Keep the exact same Yu the Great character design from image 1 (heroic East Asian man, weathered face, short beard, tied black hair, straw rain cape over hemp tunic, red sash, bronze-and-gold mountain-opening axe). Create a new vertical 9:16 3D CG... [新场景与动作] ...No text, no letters, no watermark, no border.

---

## 三、配角与常驻元素（暂为场景资产，需要时再单独定妆）

| 名称 | 现有素材 | 设定要点 |
|---|---|---|
| 蚩尤 Chiyou | `assets/characters/99-supporting/chiyou-fog.jpg` | 雾中巨影：双弯巨角、青铜面具、赤红双眼，体型压过军队；目前只有剪影，单集前需补正面定妆 |
| 应龙 Yinglong | `assets/characters/99-supporting/yinglong-storm.jpg` | 金鳞巨龙，巨型羽翼、鹿角，口吐雷雨；悬于风暴云中 |
| 六人同框 | `assets/lineup/six-heroes-front.jpg` | 左→右：盘古、女娲、共工、后羿、黄帝、大禹，面朝镜头站成一排；总览片收尾化作金光消散 |
| 道具 | — | 五色石（金/青/绿/白/朱红发光）、巨型金弓、青铜开山斧、指南车+金色指路金人、混沌巨蛋、不周山天柱、十日、应龙羽翼 |

> 注意：总览片里的**蚩尤巨影只有雾中剪影**，如果要做“黄帝战蚩尤”单集，先用 ImageGen 生成一张蚩尤正面定妆图并存入 `99-supporting/`，之后再走同样的一致性流程。

---

## 四、单集快速配方（以某位英雄为主的 30–45 秒短片）

1. **定人物**：从本设定集取该角色 `hero.jpg` → `scripts/make_ref.py` 生成 1024×1792 参考图。
2. **定结构**：开场名场面（5s）+ 危机（2 镜）+ 高潮动作（2 镜）+ 结果与余韵（1–2 镜）≈ 6–8 镜 = 30–40 秒。
3. **出静帧**：逐镜调 ImageGen（带参考图 + 统一画风公式 + 新场景动作），存 `assets/img3d/<ep>-<shot>.png`，人工验收后裁 1080×1920 jpg 做首帧；参考图确保 <5MB。
4. **出动画**：逐镜 VideoGen（first_frame + 动作提示 + 一致性收尾句），拿到自带配乐+音效的 5.17s 片段，抽 0.5s 帧条验收；方向/脸部/服装错就重生成或先镜像首帧再生成。
5. **拼成片**：写 manifest.json（见 `references/episode-workflow.md` 示例）→ `python scripts/build_short.py --manifest manifest.json --out out/<单集>.mp4`（自动逐镜裁切、白闪转场、每段原声、两遍 loudnorm -14 LUFS）。
6. **质检**：ffprobe 参数、响度、接缝电平、每 5 秒抽帧；确认无文字。
7. **发布**：三平台文案套用总览片模板（`myth-story/platform-copy-v3.md`），改标题/故事段/话题即可；带 AI 标识、原创非商业声明、3 亿 token 梗。
