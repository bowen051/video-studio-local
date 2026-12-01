# 自动化剪辑技能包优化版

入口为根目录 [SKILL.md](SKILL.md)。它根据任务调用原有的六组技能，并用 `scripts/qa_video.py` 检查实际 MP4、抽取画面供逐张查看。原有技能内容保留。

## 在 Codex 中启用

Windows PowerShell 在解压目录运行 `./install.ps1`。脚本只把当前目录作为 `video-studio-local` 技能链接到当前用户的 Codex skills 目录，不复制模型或修改其他技能。若同名目标已存在，脚本停止并报告路径。

也可直接阅读根目录 SKILL.md，在现有项目中手动使用。安装后若客户端未立即显示新技能，重新打开 Codex。

## 运行依赖

- 质量检查脚本：Python 3.10+、FFmpeg 与 FFprobe。
- 口播本地转录：按 `05_chinese_video_editing/videocut-skills/导入字幕/安装/SKILL.md` 安装 Python 依赖并准备 faster-whisper 模型缓存。
- HyperFrames 与 Remotion：按各自技能准备 Node.js 和渲染环境。压缩包保留 HyperFrames 技能文件及其他子技能需要的脚本，不包含 HyperFrames 引擎源码、Node.js 依赖或渲染运行时。
- ComfyUI、MiniMax H3、Grok Bot、ChatCut 和 DaVinci Resolve 均需在目标机单独安装或连接。本包不假定它们已接通。

## 验证成片

```powershell
python .\scripts\qa_video.py --input 'D:\成片\示例.mp4' --out 'D:\成片\示例-检查' --expected-aspect 9:16 --full-decode
```

脚本输出 `report.json` 和抽样 PNG。媒体解码通过后仍需逐张查看画面，并检查配音、字幕和实际时间线。`--full-decode` 会完整解码视频及音频，长片耗时更长。
