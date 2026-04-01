from pathlib import Path
from typing import Callable, Optional

from faster_whisper import WhisperModel

from app_config import MODEL_DIR, MODEL_BIN

ProgressCallback = Optional[Callable[[str], None]]


def check_model() -> None:
    if not MODEL_DIR.exists():
        raise FileNotFoundError(f"Model directory not found: {MODEL_DIR}")
    if not MODEL_BIN.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_BIN}")


def transcribe_wav(
    wav_path: Path,
    language: str = "en",
    compute_type: str = "int8",
    device: str = "cpu",
    progress_callback: ProgressCallback = None,
) -> list[dict]:
    check_model()

    if progress_callback:
        progress_callback("Loading model...")

    model = WhisperModel(
        str(MODEL_DIR),
        device=device,
        compute_type=compute_type,
    )

    if progress_callback:
        progress_callback("Running transcription...")

    segments, _info = model.transcribe(
        str(wav_path),
        language=language,
        vad_filter=True,
    )

    results: list[dict] = []
    for seg in segments:
        text = seg.text.strip()
        if text:
            results.append(
                {
                    "start": float(seg.start),
                    "end": float(seg.end),
                    "text": text,
                }
            )
    return results