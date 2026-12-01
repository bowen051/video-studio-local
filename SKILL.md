---
name: video-studio-local
description: 统筹本地视频剪辑、口播字幕、代码动效和生成素材。适用于用户要求制作或剪辑视频时，按素材与交付目标选择现有技能，并对实际成片做媒体和画面检查。
---

# 视频制作与自动化剪辑总入口

本技能位于技能包根目录。先判断用户要**剪已有素材**、**从主题制作视频**，还是**只要生成提示词或图片**，再读取对应的子技能。不要为了一个小修改启动整条制作流程。

## 选用现有能力

| 需求 | 读取的入口 | 当前边界 |
|---|---|---|
| 口播去静音、口误审核、字幕 | [Videocut 剪口播](05_chinese_video_editing/videocut-skills/剪口播/SKILL.md)、[导入字幕](05_chinese_video_editing/videocut-skills/导入字幕/SKILL.md) | faster-whisper 已接入本地转录；审核后剪辑。剪映草稿的跨机适配需在目标机检查。 |
| 多素材对话式剪辑、调色、叠加动画 | [video-use](02_video_editing_agent/video-use/SKILL.md) | 原辅助脚本使用 ElevenLabs Scribe。使用前核对依赖和是否允许云端转录，不要把它说成本地 ASR。 |
| 宣传片、讲解片、界面动效 | [HyperFrames](01_motion_video_generation/hyperframes/skills/hyperframes/SKILL.md)、[CLI](01_motion_video_generation/hyperframes/skills/hyperframes-cli/SKILL.md) 或 [Remotion](03_code_video_batch_production/remotion-skills/skills/remotion/SKILL.md) | 选一个适合项目的渲染引擎；本包提供技能指引，运行环境按各引擎要求准备。 |
| 分镜、商品图、封面、改图 | [分镜指引](04_ai_generative_media/generative-media-skills/library/visual/storyboard/SKILL.md) 等相关视觉技能 | 用 Codex 或用户指定的 Grok Bot 出图，同时交付可复制的本地生图提示词、画幅和参考图用途。 |
| 文生视频、图生视频 | [Seedance 提示词](06_seedance_prompt_storyboard/seedance2-skill/zh/SKILL.md) 或相关视频技能 | 默认交付可复制提示词，由用户选平台生成。用户明确要求本机生成时，再检查 ComfyUI 和 MiniMax H3 的实际状态。 |
| 长视频高光、跟人竖裁、批量导出 | [MuAPI AI Clipping](04_ai_generative_media/generative-media-skills/library/edit/ai-clipping/SKILL.md) | 现有一键技能调用 MuAPI 云端；ChatCut→达芬奇本地一键链路尚未端到端验证。不要声称已经本地替代。 |

## 制作流程

1. 读取用户给的素材、文案、参考成片和交付规格。给本地素材做媒体探测。若同目录有用户指定的旧版成片或课件，提取内容与视觉基线，保留明确要求保留的元素。
2. 根据上表只加载必要技能。给宣传或讲解片确定受众、主画幅、信息顺序与视觉方向。可参考 [视觉与动效选择](references/visual_direction.md)。不要把任何样式或动效数量设为与题材无关的强制配额。
3. 在需要用户选择故事、删段或内容取舍时，提供具体可审核的方案。用户已授权的制作步骤直接继续；Videocut 的删段审核依其现有网页流程执行。
4. 产出可编辑工程、分镜或提示词，以及用户要求的媒体文件。文生和图生视频按用户既定偏好先交提示词；图片同时给成图和提示词。
5. 对实际导出的 MP4 运行 `python scripts/qa_video.py --input <成片绝对路径> --out <检查目录> --full-decode`。有固定画幅时加 `--expected-aspect 9:16` 等。逐张查看生成的 PNG，检查遮挡、标题裁切、字幕、安全区、画面连续性和与用户素材的一致性。发现问题后修复并重跑。脚本只验证媒体结构与解码，视觉判断须人工查看截图。
6. HyperFrames 工程按其项目要求先跑 `lint` 和 `validate`，再渲染并执行上一步。交付时给 MP4 与工程的绝对路径，说明实际验证范围和未完成环节。将本次发现的可复用问题记录在项目内，避免自动修改全局规则或无关 Git 仓库。

## 本机与迁移

本包的 Python、FFmpeg、Node.js、HyperFrames、ComfyUI 等运行环境并不包含在源码压缩包中。安装和模型缓存见各子技能说明。Windows 下运行质量检查脚本无需第三方 Python 包，只需 `ffmpeg`、`ffprobe` 在 PATH 上。安装入口见 [README-优化版.md](README-优化版.md)。
