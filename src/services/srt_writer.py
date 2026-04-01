import json
from pathlib import Path


def format_srt_time(seconds: float) -> str:
    ms_total = int(round(seconds * 1000))
    hours = ms_total // 3_600_000
    ms_total %= 3_600_000
    minutes = ms_total // 60_000
    ms_total %= 60_000
    seconds_part = ms_total // 1000
    millis = ms_total % 1000
    return f"{hours:02}:{minutes:02}:{seconds_part:02},{millis:03}"


def write_srt(segments: list[dict], srt_path: Path) -> None:
    lines: list[str] = []
    idx = 1

    for seg in segments:
        text = seg["text"].strip()
        if not text:
            continue

        start = format_srt_time(seg["start"])
        end = format_srt_time(seg["end"])

        lines.append(str(idx))
        lines.append(f"{start} --> {end}")
        lines.append(text)
        lines.append("")
        idx += 1

    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def write_json(segments: list[dict], json_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps(segments, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )