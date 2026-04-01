import subprocess
from pathlib import Path

from app_config import FFMPEG_EXE


def check_ffmpeg() -> None:
    if not FFMPEG_EXE.exists():
        raise FileNotFoundError(f"FFmpeg not found: {FFMPEG_EXE}")


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


def extract_audio_to_wav(video_path: Path, wav_path: Path) -> None:
    check_ffmpeg()
    wav_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        str(FFMPEG_EXE),
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(wav_path),
    ]
    result = run_cmd(cmd)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{result.stderr}")