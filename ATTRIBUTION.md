# 图片来源说明

## 2026-12-11：gemini-奶娃 首批 3 张（新增 `gemini-奶娃` 分类）

- 本批新增 3 张 `gemini-奶娃` 表情（加入后图库合计 85 张），既有 82 张素材保持不变。
- 生成工具：Gemini Image Generator（Nano Banana）。视觉形象参考站内奶蛙表情包风格重新绘制为统一 3D 柔雾质感纯白底角色；不宣称奶蛙/奶龙相关 meme 角色原型为本项目原创或已取得第三方角色商业授权。
- 原画归档：`assets/source/gemini-naiwa-salute.png`（1248×832，3×2 六帧敬礼摇摆动作序列图）、`assets/source/gemini-naiwa-wipe.png`（1248×832，3×2 六帧挥刷擦屏动作序列图）、`assets/source/gemini-naiwa-standby.png`（1024×1024 标准角色参考原画）。
- 本地加工：`scripts/build_gemini_naiwa.py` 使用 Pillow、NumPy 与 OpenCV 执行帧切分、脚底对齐、纯白底净化、局部眨眼/呼吸摇摆形变与双倍超采样漫画关键词字幕渲染，导出 `assets/gifs/`（360×360 GIF）、`assets/chat/`（640×640 大图 GIF）、`assets/emojis/`（256×256 无字幕紧凑上传 Emoji GIF，严格小于 256,000 字节）、`assets/previews/`（640×640 全彩 AVIF 预览，严格小于 256,000 字节）与 `assets/posters/`（640×640 WebP 封面）。
- 批次清单、提示词与哈希记录：`content/gemini-naiwa-01.json`、`content/gemini-naiwa-01-prompts.json`、`content/gemini-naiwa-01-generation.json`。
- 本说明仅记录生成来源与加工方式，不构成对第三方衍生角色形象的商用许可；对外或商业使用前请自行核实权利状态。

## 2026-11-03：纯文字程序员梗 12 张

- 本批新增 12 张纯文字 GIF；加入后图库合计 56 张。既有 44 张素材及其历史批次计数保持不变。
- 本批不是 AI 生图，不含人物、参考图或外部原画。全部文字画面由本地 Pillow 字体排版和本项目 `build_text_batch.py` 生成。
- 标题主码为 `PING`、`PONG`、`402`、`404`、`500`、`503`、`200 OK`、`NULL`、`NaN`、`LGTM`、`git push`、`localhost`；中文程序员梗保留在网站 title 和搜索标签中，不绘制进图片。搜索标签包含「纯文字」「程序员」。640×640 大图和 128×128 Emoji 均只保留居中的大号代码，不含中文副标题或下划线。这些代码主码只是笑话的视觉元素，中文文案不构成 HTTP、网络教程或正式释义。
- 批次清单：`content/dev-text-01.json`；制作配置：`content/dev-text-01-designs.json`；来源与文件 SHA256：`content/dev-text-01-generation.json`。
- 默认生成入口：`rtk python scripts/build_text_batch.py --manifest content/dev-text-01-designs.json`；默认模式拒绝重复 ID。需要替换这 12 张时使用 `rtk python scripts/build_text_batch.py --manifest content/dev-text-01-designs.json --replace`。
- 替换前，原文件与相关清单先备份至 `Pictures/AI` 下的唯一时间目录中的 `previous/`，再复制新的 640×640 无字幕大图和 128×128 无字幕 Emoji 入仓库；旧 44 张 GIF、原画、清单和来源记录不因本批次改写。

## 2026-11-03：全量大图及打工新梗 8 张

- 全部 44 张素材新增 640×640 带字幕大图和 128×128 紧凑 Emoji。仅本地裁切白边、等比例缩放和动画编码，不改变原画来源与权利状态。
- 新批次 `office-chaos-*` 复用既有打工猫、黑帽鸭鸭原画，添加不同的搞笑文案与循环动作；不是新 AI 原画，也不宣称原角色授权发生变化。
- 新梗清单及每张对应原画：`content/office-chaos-02.json`；原画和输出 SHA256：`content/office-chaos-02-generation.json`。
- 实际加工工具：Pillow 和本项目 `build_remix_batch.py`、`build_chat_assets.py`。生图工具未返回可用新原画，自定义生图脚本因缺少 API 凭据未执行生成。
- 新输出另存于本地 Pictures/AI 唯一时间目录后复制入仓库，原始 PNG 和既有完整 GIF 保留不变。


## 新增批次：参考图衍生黑帽鸭鸭 12 张

- 制作日期：2026-10-14。
- 参考来源：用户提供的一张白色鸭子、黑色贝雷帽、大圆眼睛、黄色鸭嘴的表情图片。原作者及授权状态未核实，不宣称该角色为本项目原创或已获原作者商业授权。
- 用户请求基于此图制作职场表情并加入当前图库。参考原件、微信目录、账号标识等私人路径不进入公开仓库或 Pages。
- 工具：Custom ImageGen 包装器委托官方 ImageGen CLI，以 `edit` 模式逐张参考同一张图片；请求模型 `gpt-image-2`，并发数为 1。
- 提示词与逐图场景：`content/duck-office-01-prompts.json`；批次清单：`content/duck-office-01.json`；实际文件哈希与尺寸：`content/duck-office-01-generation.json`。
- 新图移除饮料品牌文字，保留鸭鸭外观，并换成职场动作和道具。模型输出静态 PNG，本地脚本添加字幕与循环动效，生成 320×320 多帧 GIF。
- 2026-10-15 字幕优化：通过本地 `caption_effects.py` 添加关键词漫画描边、弹跳、盖章、挤压及阅读停顿；没有再次调用生图模型或修改原始 PNG。静态封面选用字幕停稳的画面。
- 2026-10-15 Google Chat Emoji 版：从现有鸭鸭 GIF 的角色区域裁切并放大到 128×128，移除字幕和画布留白，重新编码为小于 256 KB 的循环 GIF，存放于 `assets/emojis/`。这不是再次生图，原始 PNG 和完整 GIF 不变。
- 原画、动图与封面分别为 `assets/source/duck-office-*.png`、`assets/gifs/duck-office-*.gif`、`assets/posters/duck-office-*.webp`。
- 本记录不构成版权许可。再分发或商业使用前，应核实参考角色与衍生图的相关权利；如需移除，可按对应 ID 删除清单与素材后重新打包。

## 保留批次：原创打工猫 24 张

- 生成日期：2026-10-14。
- 工具：ImageGen Skill 的官方 `image_gen.py` CLI。
- 请求模型：`gpt-image-2`；逐张生成，批处理并发数为 1。
- 输入：项目编写的文字提示词，见 `content/ai-batch-01-prompts.json`；没有使用旧 OpenMoji 图片或用户私人聊天图片作为参考输入。
- 原画：`assets/source/ai-cat-*.png`，保留生图接口返回的原始文件。
- 本地加工：Pillow 裁切白边、添加中文字幕、制作循环动效、调色编码为 GIF，以及导出静态 WebP 封面。
- GIF 与封面：`assets/gifs/ai-cat-*.gif`、`assets/posters/ai-cat-*.webp`。
- 原画与动图的关系：ImageGen 生成的是静态插画，动画由本地脚本制作，不宣称模型直接输出了动态视频或 GIF。

本说明记录素材来源，不将 AI 生成图自动声明为公有领域或承诺不存在第三方权利。外部分享和商业使用时，请自行核实适用的平台条款及用途要求。

## 旧版素材

旧版使用 OpenMoji 开源表情进行拼贴。它们已从当前图库、原画目录和下载 ZIP 中移除，不与本批新图混用；Git 历史仍保留旧提交。若使用历史版本图片，原署名和 CC BY-SA 4.0 许可仍应保留：

- OpenMoji 作者：HfG Schwäbisch Gmünd 学生、教师与贡献者。
- 项目：https://openmoji.org/ ，https://github.com/hfg-gmuend/openmoji
- 许可证：https://creativecommons.org/licenses/by-sa/4.0/legalcode

新增外部图片时，请另行记录来源和授权，不要将聊天群下载的图片自动视为允许公开发布。

## 本批奶蛙 GIF 来源（13 张）

本批原 GIF 按原样收录；静态封面和 128×128 Emoji 从对应原 GIF 导出。下列文件名与站点清单一致。

### 01–02、05–09、12–13：musemantic/NaiLoong

上游仓库：<https://github.com/musemantic/NaiLoong>。以下原文件均固定到来源记录中的提交；仓库 README 说明，表情图片由贡献者 Fork 仓库的 `image` 分支托管，主仓库负责集中展示。该仓库在对应提交点提供 MIT License，但仓库代码许可不自动证明每一张第三方图片均可再分发。

- `naiwa-field-dance.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/7b3510220121bd0034b97f0005bd78b7b27c9303/assets/memes/naiwa_0010.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0248>。
- `naiwa-suit-dance.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/7b3510220121bd0034b97f0005bd78b7b27c9303/assets/memes/naiwa_0005.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0251>。
- `naiwa-alarm.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/a7b1122cbccbb16e5f47e3f49742cad3d59bd161/assets/memes/naiwa_0157.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0277>。
- `naiwa-bike.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/7b3510220121bd0034b97f0005bd78b7b27c9303/assets/memes/naiwa_0013.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0287>。
- `naiwa-rain.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/ab974a47c2a5e731a22ff9f5a7f23f60e62c3fd9/assets/memes/naiwa_0050.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0289>。
- `naiwa-boxing.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/7b3510220121bd0034b97f0005bd78b7b27c9303/assets/memes/naiwa_0016.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0301>。
- `naiwa-rooftop.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/e55570fa0311d6437997124347da2b5df9a4329b/assets/memes/naiwa_0101.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0309>。
- `naiwa-stage.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/8d6b2febb30a7ffe9e9ea67bc42760a72dff4f1e/assets/memes/naiwa_0240.gif>；图库条目 <https://naiwahub.com/zh/memes/github-naiwa-c13f8635f17d>。
- `naiwa-head-pat.gif`：原图条目 <https://github.com/musemantic/NaiLoong/blob/8d6b2febb30a7ffe9e9ea67bc42760a72dff4f1e/assets/memes/naiwa_0242.gif>；图库条目 <https://naiwahub.com/zh/memes/github-naiwa-f1d0a2f59214>。

### 03–04、10–11：GeorgeNaNN/nailong-memes

上游仓库：<https://github.com/GeorgeNaNN/nailong-memes>。仓库 README 将其说明为奶龙 GIF/静态表情包资源仓库，并称图片作为插件默认图库资源提供下载；这说明仓库允许其图库分发，但不替代原始图片权利人的授权。以下原文件均固定到来源记录中的提交。

- `naiwa-trip.gif`：原图条目 <https://github.com/GeorgeNaNN/nailong-memes/blob/ea5703e70ddbdc666de6be25c8a8f905a2203863/gif/9DE033DCF63AB64C8CE32A908C8D9142.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0253>。
- `naiwa-window-laugh.gif`：原图条目 <https://github.com/GeorgeNaNN/nailong-memes/blob/ea5703e70ddbdc666de6be25c8a8f905a2203863/gif/97A9E87BDC655827B19A125FDC20D9CD.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0263>。
- `naiwa-double-laugh.gif`：原图条目 <https://github.com/GeorgeNaNN/nailong-memes/blob/ea5703e70ddbdc666de6be25c8a8f905a2203863/gif/E85E803CBBCE980B18ABAFC5083F645C.gif>；图库条目 <https://naiwahub.com/zh/memes/dot-naiwa-0326>。
- `naiwa-flip.gif`：原图条目 <https://github.com/GeorgeNaNN/nailong-memes/blob/ea5703e70ddbdc666de6be25c8a8f905a2203863/gif/561104D6641630163307F69453126EF1.gif>；图库条目 <https://naiwahub.com/zh/memes/gh-nailong-memes-e697242e08cc>。

`nailong-memes` 对应提交点的 `LICENSE` 文本如下：

```text
MIT License

Copyright (c) 2026 Zhinan Qiao

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 图库权利说明

NaiwaHub 对上述条目显示“素材权利：尚未核实，权利归相应权利人”。其社区条款同时明确：素材可供下载不代表取得商用、改编、商标、肖像或其他用途的许可；网站代码许可证不适用于第三方图片，原来源附带的许可条件继续保留。因此，本节是来源与署名记录，不构成对 13 张 GIF 的再分发或商业使用授权；实际发布前仍应核对具体图片权利人及许可。

### 单张追加：躺着挖窝窝

`naiwa-dig-pit.gif` 来源：[SOOGIF 奶龙挖洞](https://www.soogif.com/materialPage/uPsJvEJUEO4)。普通 GIF 和全帧预览保留完整 5 秒；上传专用 Emoji（112×112）与 64×64 小动图备选（`samples/emoji-upload/naiwa-64.gif`）均从全帧预览逐帧转码，保留全部 100 帧、每帧 50 毫秒，包含起身、挪枕头和重新躺下的完整动作。文件均小于 256 KB；尚未核实公开再分发授权。

## 热门奶蛙单张追加（4 张）

此批四张及上方的「躺着挖窝窝」另有从所列原 GIF 转码的 AVIF 预览，保持原分辨率、帧数与逐帧时长。AVIF 与聊天 GIF 分别编码，下载包中的全帧文件位于 `previews/`。

选自 2026-12-10 奶蛙 Hub 图库的「热门」排序，序号为该次站内排序位置，不代表下载次数或全网排行。下载版和 Emoji 均从来源动图另行压缩至 256 KB 以内；公开再分发授权尚未核实。

- `naiwa-show-sole.gif`（给你看脚掌）：[来源条目](https://naiwahub.com/zh/memes/dot-naiwa-0345)，热门排序第 16 项。
- `naiwa-salute.gif`（收到，敬礼）：[来源条目](https://naiwahub.com/zh/memes/nw53)，热门排序第 23 项。
- `naiwa-clean-screen.gif`（帮你擦屏）：[来源条目](https://naiwahub.com/zh/memes/dot-naiwa-1067)，热门排序第 52 项。
- `naiwa-waterfall-meditation.gif`（瀑布前打坐）：[来源条目](https://naiwahub.com/zh/memes/gh-nailong-memes-bbf3b79e8b18)，热门排序第 57 项。

## 本批肥嘟嘟 GIF 来源（8 张）

本批原始素材来自 <https://github.com/peibingchen/You-are-really-bold>，固定到提交 `4398a97bb2212919f530b1e168ae2828c477b0eb` 的 `assets/runtime-previews/` 目录。下列原始 WebP 按原动作转码为 GIF；封面和紧凑 Emoji 从对应结果导出，未添加 `chat` 资源。部分 GIF 另制作衍生聊天字幕，仅用于本项目展示，不改变原始素材的来源记录。

- `feidudu-idle.gif`：`assets/runtime-previews/idle.webp`；标题「摸会儿鱼」。
- `feidudu-waving.gif`：`assets/runtime-previews/waving.webp`；标题「收到收到」。
- `feidudu-failed.gif`：`assets/runtime-previews/failed.webp`；标题「当场裂开」。
- `feidudu-jumping.gif`：`assets/runtime-previews/jumping.webp`；标题「好耶」。
- `feidudu-running-left.gif`：`assets/runtime-previews/running-left.webp`；标题「先溜一步」。
- `feidudu-waiting.gif`：`assets/runtime-previews/waiting.webp`；标题「等你回复」。
- `feidudu-review.gif`：`assets/runtime-previews/review.webp`；标题「让我看看」。
- `feidudu-running.gif`：`assets/runtime-previews/running.webp`；标题「火速赶来」。

本批为非官方、粉丝制作内容，不代表美团、肥嘟嘟或其他相关品牌、角色、商标权利人的官方授权、背书或关联。Apache License 2.0 仅覆盖其适用的版权贡献，不授予第三方名称、商标、角色、视觉开发素材或其他外部资产的权利；公开或商业发布完整素材前，仍需由维护者确认相应权利。

以下为本地来源归档 `C:\Users\82742\AppData\Local\Temp\hatch_feidudu_2qb5i705\LICENSE` 的完整 LICENSE 文本：

```text
Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

1. Definitions.

   "License" shall mean the terms and conditions for use, reproduction,
   and distribution as defined by Sections 1 through 9 of this document.

   "Licensor" shall mean the copyright owner or entity authorized by
   the copyright owner that is granting the License.

   "Legal Entity" shall mean the union of the acting entity and all
   other entities that control, are controlled by, or are under common
   control with that entity. For the purposes of this definition,
   "control" means (i) the power, direct or indirect, to cause the
   direction or management of such entity, whether by contract or
   otherwise, or (ii) ownership of fifty percent (50%) or more of the
   outstanding shares, or (iii) beneficial ownership of such entity.

   "You" (or "Your") shall mean an individual or Legal Entity
   exercising permissions granted by this License.

   "Source" form shall mean the preferred form for making modifications,
   including but not limited to software source code, documentation
   source, and configuration files.

   "Object" form shall mean any form resulting from mechanical
   transformation or translation of a Source form, including but
   not limited to compiled object code, generated documentation,
   and conversions to other media types.

   "Work" shall mean the work of authorship, whether in Source or
   Object form, made available under the License, as indicated by a
   copyright notice that is included in or attached to the work
   (an example is provided in the Appendix below).

   "Derivative Works" shall mean any work, whether in Source or Object
   form, that is based on (or derived from) the Work and for which the
   editorial revisions, annotations, elaborations, or other modifications
   represent, as a whole, an original work of authorship. For the purposes
   of this License, Derivative Works shall not include works that remain
   separable from, or merely link (or bind by name) to the interfaces of,
   the Work and Derivative Works thereof.

   "Contribution" shall mean any work of authorship, including
   the original version of the Work and any modifications or additions
   to that Work or Derivative Works thereof, that is intentionally
   submitted to Licensor for inclusion in the Work by the copyright owner
   or by an individual or Legal Entity authorized to submit on behalf of
   the copyright owner. For the purposes of this definition, "submitted"
   means any form of electronic, verbal, or written communication sent
   to the Licensor or its representatives, including but not limited to
   communication on electronic mailing lists, source code control systems,
   and issue tracking systems that are managed by, or on behalf of, the
   Licensor for the purpose of discussing and improving the Work, but
   excluding communication that is conspicuously marked or otherwise
   designated in writing by the copyright owner as "Not a Contribution."

   "Contributor" shall mean Licensor and any individual or Legal Entity
   on behalf of whom a Contribution has been received by Licensor and
   subsequently incorporated within the Work.

2. Grant of Copyright License. Subject to the terms and conditions of
   this License, each Contributor hereby grants to You a perpetual,
   worldwide, non-exclusive, no-charge, royalty-free, irrevocable
   copyright license to reproduce, prepare Derivative Works of,
   publicly display, publicly perform, sublicense, and distribute the
   Work and such Derivative Works in Source or Object form.

3. Grant of Patent License. Subject to the terms and conditions of
   this License, each Contributor hereby grants to You a perpetual,
   worldwide, non-exclusive, no-charge, royalty-free, irrevocable
   (except as stated in this section) patent license to make, have made,
   use, offer to sell, sell, import, and otherwise transfer the Work,
   where such license applies only to those patent claims licensable
   by such Contributor that are necessarily infringed by their
   Contribution(s) alone or by combination of their Contribution(s)
   with the Work to which such Contribution(s) was submitted. If You
   institute patent litigation against any entity (including a
   cross-claim or counterclaim in a lawsuit) alleging that the Work
   or a Contribution incorporated within the Work constitutes direct
   or contributory patent infringement, then any patent licenses
   granted to You under this License for that Work shall terminate
   as of the date such litigation is filed.

4. Redistribution. You may reproduce and distribute copies of the
   Work or Derivative Works thereof in any medium, with or without
   modifications, and in Source or Object form, provided that You
   meet the following conditions:

   (a) You must give any other recipients of the Work or
       Derivative Works a copy of this License; and

   (b) You must cause any modified files to carry prominent notices
       stating that You changed the files; and

   (c) You must retain, in the Source form of any Derivative Works
       that You distribute, all copyright, patent, trademark, and
       attribution notices from the Source form of the Work,
       excluding those notices that do not pertain to any part of
       the Derivative Works; and

   (d) If the Work includes a "NOTICE" text file as part of its
       distribution, then any Derivative Works that You distribute must
       include a readable copy of the attribution notices contained
       within such NOTICE file, excluding those notices that do not
       pertain to any part of the Derivative Works, in at least one
       of the following places: within a NOTICE text file distributed
       as part of the Derivative Works; within the Source form or
       documentation, if provided along with the Derivative Works; or,
       within a display generated by the Derivative Works, if and
       wherever such third-party notices normally appear. The contents
       of the NOTICE file are for informational purposes only and
       do not modify the License. You may add Your own attribution
       notices within Derivative Works that You distribute, alongside
       or as an addendum to the NOTICE text from the Work, provided
       that such additional attribution notices cannot be construed
       as modifying the License.

   You may add Your own copyright statement to Your modifications and
   may provide additional or different license terms and conditions
   for use, reproduction, or distribution of Your modifications, or
   for any such Derivative Works as a whole, provided Your use,
   reproduction, and distribution of the Work otherwise complies with
   the conditions stated in this License.

5. Submission of Contributions. Unless You explicitly state otherwise,
   any Contribution intentionally submitted for inclusion in the Work
   by You to the Licensor shall be under the terms and conditions of
   this License, without any additional terms or conditions.
   Notwithstanding the above, nothing herein shall supersede or modify
   the terms of any separate license agreement you may have executed
   with Licensor regarding such Contributions.

6. Trademarks. This License does not grant permission to use the trade
   names, trademarks, service marks, or product names of the Licensor,
   except as required for reasonable and customary use in describing the
   origin of the Work and reproducing the content of the NOTICE file.

7. Disclaimer of Warranty. Unless required by applicable law or
   agreed to in writing, Licensor provides the Work (and each
   Contributor provides its Contributions) on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
   implied, including, without limitation, any warranties or conditions
   of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
   PARTICULAR PURPOSE. You are solely responsible for determining the
   appropriateness of using or redistributing the Work and assume any
   risks associated with Your exercise of permissions under this License.

8. Limitation of Liability. In no event and under no legal theory,
   whether in tort (including negligence), contract, or otherwise,
   unless required by applicable law (such as deliberate and grossly
   negligent acts) or agreed to in writing, shall any Contributor be
   liable to You for damages, including any direct, indirect, special,
   incidental, or consequential damages of any character arising as a
   result of this License or out of the use or inability to use the
   Work (including but not limited to damages for loss of goodwill,
   work stoppage, computer failure or malfunction, or any and all
   other commercial damages or losses), even if such Contributor
   has been advised of the possibility of such damages.

9. Accepting Warranty or Additional Liability. While redistributing
   the Work or Derivative Works thereof, You may choose to offer,
   and charge a fee for, acceptance of support, warranty, indemnity,
   or other liability obligations and/or rights consistent with this
   License. However, in accepting such obligations, You may act only
   on Your own behalf and on Your sole responsibility, not on behalf of
   any other Contributor, and only if You agree to indemnify,
   defend, and hold each Contributor harmless for any liability
   incurred by, or claims asserted against, such Contributor by reason
   of your accepting any such warranty or additional liability.

END OF TERMS AND CONDITIONS

APPENDIX: How to apply the Apache License to your work.

   To apply the Apache License to your work, attach the following
   boilerplate notice, with the fields enclosed by brackets "[]"
   replaced with your own identifying information. (Don\'t include
   the brackets!)  The text should be enclosed in the appropriate
   comment syntax for the file format. We also recommend that a
   file or class name and description of purpose be included on the
   same "printed page" as the copyright notice for easier
   identification within third-party archives.

Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

以下为本地来源归档 `C:\Users\82742\AppData\Local\Temp\hatch_feidudu_2qb5i705\NOTICE` 的完整 NOTICE 文本：

```text
HatchPet: Feidudu
Copyright 2026 Feidudu contributors

This repository includes adapted Sprite V2 build and validation tooling from
HatchPet-CapybaraLulu-main. Copyright in that tooling remains with its original
contributors and is used under the repository license.

This is an independent, fan-made project. It is not affiliated with, endorsed by,
or sponsored by OpenAI or Anthropic. Codex, ChatGPT, Claude, and Claude Code are
names and marks of their respective owners.

The Apache License applies to the copyright interests contributed to this
repository. It does not grant rights in third-party names, marks, characters,
visual-development materials, or other external assets. The internal art archive
may contain platform marks or materials with separate authorship. Before a public
or commercial release, maintainers are responsible for confirming that they have
the rights needed to distribute the complete archive and resulting artwork.
```
