#!/usr/bin/env python3
"""Inspect a rendered video, decode it, and extract frames for visual review."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def fail(message: str) -> None:
    raise RuntimeError(message)


def duration_of(probe: dict) -> float:
    candidates = [probe.get("format", {}).get("duration")]
    candidates += [stream.get("duration") for stream in probe.get("streams", [])]
    for value in candidates:
        try:
            duration = float(value)
            if duration > 0:
                return duration
        except (TypeError, ValueError):
            pass
    fail("ffprobe 未提供有效时长")


def sample_times(duration: float) -> list[float]:
    candidates = [min(0.2, duration / 2), duration * 0.25, duration * 0.5,
                  duration * 0.75, max(0.0, duration - min(0.2, duration / 2))]
    return sorted({round(min(max(t, 0), max(0, duration - 0.001)), 3) for t in candidates})


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="已导出的本地视频")
    parser.add_argument("--out", required=True, type=Path, help="检查报告和截图目录")
    parser.add_argument("--expected-aspect", help="预期画幅，例如 9:16 或 16:9")
    parser.add_argument("--full-decode", action="store_true", help="用 FFmpeg 完整解码视频与音频")
    args = parser.parse_args()

    video = args.input.expanduser().resolve()
    if not video.is_file():
        parser.error(f"文件不存在：{video}")
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            parser.error(f"找不到 {tool}，请将其加入 PATH")

    out = args.out.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    report: dict = {"input": str(video), "size_bytes": video.stat().st_size,
                    "sha256": sha256(video), "checks": {}, "frames": [], "errors": []}
    try:
        probe_call = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video)])
        if probe_call.returncode:
            fail("ffprobe 失败：" + probe_call.stderr[-1000:])
        probe = json.loads(probe_call.stdout)
        streams = probe.get("streams", [])
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
        if not video_stream:
            fail("文件中没有视频轨道")
        width, height = int(video_stream["width"]), int(video_stream["height"])
        duration = duration_of(probe)
        report.update({"duration_seconds": duration, "width": width, "height": height,
                       "video_codec": video_stream.get("codec_name"),
                       "audio_streams": sum(s.get("codec_type") == "audio" for s in streams)})
        if args.expected_aspect:
            try:
                ratio_width, ratio_height = args.expected_aspect.split(":", 1)
                expected = float(ratio_width) / float(ratio_height)
            except (ValueError, ZeroDivisionError):
                fail("--expected-aspect 应为 9:16 这样的正数比例")
            if expected <= 0:
                fail("--expected-aspect 必须为正数")
            actual = width / height
            report["checks"]["aspect"] = abs(actual / expected - 1) <= 0.02
            if not report["checks"]["aspect"]:
                fail(f"画幅不符：实际 {width}:{height}，预期 {args.expected_aspect}")

        if args.full_decode:
            decoded = run(["ffmpeg", "-hide_banner", "-v", "error", "-xerror", "-i", str(video),
                           "-map", "0:v:0", "-map", "0:a?", "-f", "null", "-"])
            report["checks"]["full_decode"] = decoded.returncode == 0
            if decoded.returncode:
                fail("完整解码失败：" + decoded.stderr[-1000:])

        for index, when in enumerate(sample_times(duration)):
            frame = out / f"frame_{index:02d}_{when:.3f}s.png"
            captured = run(["ffmpeg", "-hide_banner", "-v", "error", "-ss", f"{when:.3f}",
                            "-i", str(video), "-map", "0:v:0", "-frames:v", "1", "-y", str(frame)])
            if captured.returncode or not frame.is_file() or frame.stat().st_size == 0:
                fail(f"在 {when:.3f} 秒截帧失败：{captured.stderr[-1000:]}")
            report["frames"].append({"seconds": when, "path": str(frame)})
        report["checks"]["frames_extracted"] = True
    except (RuntimeError, OSError, KeyError, json.JSONDecodeError) as exc:
        report["errors"].append(str(exc))
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"report": str(out / "report.json"), "frames": len(report["frames"]),
                      "errors": report["errors"]}, ensure_ascii=False))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
