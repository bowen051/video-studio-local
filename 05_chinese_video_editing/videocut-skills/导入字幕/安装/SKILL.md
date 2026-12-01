---
name: videocut:安装
description: 准备 Videocut 的 faster-whisper 离线转录环境，安装依赖并验证模型缓存。
---

# Videocut 环境准备

在包含 `剪口播` 和 `导入字幕` 的 Videocut 根目录执行。推荐 Python 3.12。已有 `.venv` 时直接安装或核对依赖。

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r ".\剪口播\scripts\requirements-asr.txt"
& ".\.venv\Scripts\python.exe" -c "from faster_whisper.utils import download_model; print(download_model('small'))"
node --version
ffmpeg -version
```

## macOS 或 Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r "剪口播/scripts/requirements-asr.txt"
.venv/bin/python -c "from faster_whisper.utils import download_model; print(download_model('small'))"
node --version
ffmpeg -version
```

模型缓存步骤只在本地缺少权重时下载文件。转录入口只读缓存或 `--model` 指定的转换模型目录。Node.js 用于审核页和字幕处理，FFmpeg 用于剪辑。Windows 从审核页执行剪辑时使用 Git for Windows 的 Bash。

用本地中文音视频检查转录是否可用。Windows 运行以下命令，macOS 或 Linux 将 Python 路径换成 `.venv/bin/python`。

```powershell
& ".\.venv\Scripts\python.exe" ".\剪口播\scripts\transcribe_local.py" "D:\素材\口播.mp4" --output "D:\结果\transcript.json"
```

确认 `transcript.json` 中有文本和时间戳。需要其他模型时，在缓存步骤用对应名称替换 `small`，转录时传同名的 `--model`。
