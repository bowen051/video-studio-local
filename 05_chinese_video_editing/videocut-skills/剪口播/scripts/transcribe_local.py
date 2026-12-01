#!/usr/bin/env python3
"""Transcribe a local media file into Videocut's timed JSON formats."""

import argparse
import json
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    temporary = Path(file.name)
    try:
        with file:
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def transcribe(source, model_name, language, hotwords):
    # Load cached weights only. The media decoder receives a local file path.
    os.environ["HF_HUB_OFFLINE"] = "1"
    import av
    from faster_whisper import WhisperModel

    with av.open(str(source)) as media:
        if not media.streams.audio:
            raise ValueError("输入文件没有音轨")
        stream = media.streams.audio[0]
        audio_offset = 0
        if stream.start_time is not None and stream.time_base is not None:
            audio_start = float(stream.start_time * stream.time_base)
            audio_offset = max(0, audio_start - (media.start_time or 0) / av.time_base)

    def timeline_ms(seconds):
        return round((seconds + audio_offset) * 1000)

    model = WhisperModel(
        model_name, device="cpu", compute_type="int8", local_files_only=True
    )
    segments, info = model.transcribe(
        str(source),
        language=None if language == "auto" else language,
        word_timestamps=True,
        vad_filter=True,
        hotwords=hotwords,
    )

    utterances = []
    for segment in segments:
        if not segment.text.strip():
            continue

        words = [
            {
                "text": word.word,
                "start_time": timeline_ms(word.start),
                "end_time": timeline_ms(word.end),
            }
            for word in segment.words or []
            if word.word.strip()
        ]
        utterances.append(
            {
                "text": segment.text.strip(),
                "start_time": timeline_ms(segment.start),
                "end_time": timeline_ms(segment.end),
                "words": words,
            }
        )

    return {
        "engine": "faster-whisper",
        "language": info.language,
        "duration_ms": timeline_ms(info.duration),
        "utterances": utterances,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="local audio or video file")
    parser.add_argument("--output", type=Path, default=Path("transcript.json"))
    parser.add_argument("--subtitles-json", type=Path, help="also write timed subtitle segments")
    parser.add_argument("--model", default="small", help="cached model name or local model directory")
    parser.add_argument("--language", default="zh", help="Whisper language code, or auto")
    parser.add_argument("--hotwords-file", type=Path, help="UTF-8 text file with one term per line")
    args = parser.parse_args()

    if not args.media.is_file():
        parser.error(f"input must be a local audio or video file: {args.media}")

    paths = [args.media, args.output]
    if args.subtitles_json is not None:
        paths.append(args.subtitles_json)
    if len({path.resolve() for path in paths}) != len(paths):
        parser.error("input and output files must have distinct paths")

    try:
        hotwords_file = args.hotwords_file
        if hotwords_file is None:
            legacy_dictionary = Path(__file__).resolve().parent.parent / "字幕" / "词典.txt"
            if legacy_dictionary.is_file():
                hotwords_file = legacy_dictionary
        hotwords = None
        if hotwords_file is not None:
            hotwords = " ".join(hotwords_file.read_text(encoding="utf-8-sig").splitlines()).strip() or None

        transcript = transcribe(args.media.resolve(), args.model, args.language, hotwords)
        write_json(args.output, transcript)
        if args.subtitles_json is not None:
            subtitles = [
                {
                    "id": index,
                    "text": utterance["text"],
                    "start": utterance["start_time"] / 1000,
                    "end": utterance["end_time"] / 1000,
                }
                for index, utterance in enumerate(transcript["utterances"], start=1)
            ]
            write_json(args.subtitles_json, subtitles)
    except (ImportError, OSError, RuntimeError, ValueError) as error:
        print(f"本地转录失败：{error}", file=sys.stderr)
        print("请检查本地音视频、faster-whisper 环境和所选模型缓存。", file=sys.stderr)
        return 1

    print(f"已保存 {len(transcript['utterances'])} 段转录：{args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
