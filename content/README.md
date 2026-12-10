# ImageGen 批次记录

## 打工猫：24 张原创替换批次

`ai-batch-01.json` 是 24 条正式表情清单；`ai-batch-01-prompts.json` 保存公共风格提示和逐图场景；`ai-batch-01-generation.json` 记录实际原画文件的尺寸与 SHA256。

本批已通过 ImageGen 官方 CLI 逐张生成真实 PNG。每张使用 `basePrompt` 与对应 `scene` 拼接，模型参数为 `gpt-image-2`、`quality=high`、`size=1024x1024`，实际返回尺寸为 1254×1254，原始文件未经缩放保存在 `assets/source/`。执行方式是先生成一张，再以 `generate-batch --concurrency 1` 顺序生成剩余 23 张。

原画不是 GIF。`scripts/replace_ai_batch.py` 复用动画生成器，加入中文字幕及循环动效，生成 GIF 与 WebP 静态封面。字体、抖动、弹跳等是本地后期处理，不宣称这些动画帧由图像模型直接绘制。

本批未使用 OpenMoji 或私人聊天图片作为参考输入。所有原画也保存在本机 `Pictures/AI` 下的唯一批次目录；密钥不在任何批次文件或仓库内容中。

## 黑帽鸭鸭：12 张参考图衍生追加批次

`duck-office-01.json` 是新表情清单，`duck-office-01-prompts.json` 保存统一外观约束与 12 个职场场景。每次 `edit` 请求均输入用户提供的同一张鸭鸭参考图，串行执行，保留黑帽、大眼睛、白身体与黄鸭嘴；参考图原件和私人路径不发布。

模型请求为 `gpt-image-2`、`high`、`1024x1024`，实际输出尺寸、模式和 SHA256 见 `duck-office-01-generation.json`。原画不冒充动图：GIF 的字幕及动画仍由本地脚本制作。原始 PNG 保持不变；含透明通道的原画在制作 GIF 时先合成白底。

在图库搜索「鸭鸭」或「职场高效」可以找到全部 12 张。本批追加而不替换猫猫，新增流程使用 `scripts/append_ai_batch.py`。有关参考图权利限制见根目录 `ATTRIBUTION.md`。

2026-10-15 增加漫画关键词字幕：彩色重点词、描边阴影与按语气设计的局部动效，后半圈保留阅读停顿。`scripts/caption_effects.py` 配置字体表现；`scripts/restyle_gifs.py --manifest content/duck-office-01.json` 重绘已存在的鸭鸭 GIF/封面并重建 ZIP，保留猫猫、清单与全部源 PNG，不重新请求 ImageGen。

同日新增 `scripts/build_emoji_assets.py`：从完整鸭鸭 GIF 的角色区域生成 128×128 Emoji 专用 GIF，移除字幕与多余留白，控制每张小于 256 KB。网页「下载 Emoji」按钮指向 `assets/emojis/`；完整带字幕 GIF 仍用于网页播放。

## gemini-奶娃：3D 多帧奶娃首批追加批次（3 张，规划 12 张）

`gemini-naiwa-01.json` 是首批正式表情清单，`gemini-naiwa-01-prompts.json` 记录统一 3D 奶娃风格提示、首批 3 张及后续第 2 批 9 张场景规划，`gemini-naiwa-01-generation.json` 记录原画与各规格输出尺寸及 SHA256。

本批原画通过 Gemini Image Generator（Nano Banana）在纯白底上生成：先建立统一 1024×1024 3D 奶娃参考形象，再参考该形象生成 1248×832 的 3×2 六帧连贯动作序列图（每格 416×416，无网格线与文字）。`scripts/build_gemini_naiwa.py` 对序列图执行脚底基准对齐与纯白背景净化，叠加双倍超采样漫画关键词字幕与阅读停顿；对标准单张原画加入落地锚定呼吸、柔顺摇摆和眨眼帧，统一导出 360px 标准 GIF、640px 聊天大图 GIF、256×256 无字幕紧凑 Emoji GIF（严格小于 256 KB）、640px 全彩 AVIF 预览（严格小于 256 KB）及 640px WebP 静态封面。原始无损 PNG 归档于 `assets/source/gemini-naiwa-*.png`。

## 下一批的替换方式

为下一批准备 24 条清单，使用新的 ID 和对应的 `{id}.png`。先预检，再替换：

```powershell
rtk python scripts/replace_ai_batch.py --images-dir "C:/path/to/new-images" --manifest "content/next-batch.json" --check-only
rtk python scripts/replace_ai_batch.py --images-dir "C:/path/to/new-images" --manifest "content/next-batch.json"
```

当前批次已上线后，不要将同一清单作为“新批次”再次执行替换：脚本会拒绝复用已有 ID，防止覆盖或误删。缺少任何原图、重复 PNG、非法路径或不完整构建都会阻止切换。确认新 GIF、封面、下载 ZIP 和来源说明后，再提交推送。

网页能播放 GIF 不等于已经验证所有 Google Chat 客户端的上传行为。Chat 里的实际效果、组织权限和自定义表情入口需要在对应账号上验证。
