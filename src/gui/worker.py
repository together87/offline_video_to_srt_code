from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot

from app_config import OUTPUT_DIR
from services.ffmpeg_service import extract_audio_to_wav
from services.transcription_service import transcribe_wav
from services.srt_writer import write_srt, write_json


class TranscriptionWorker(QObject):
    log = Signal(str)
    status = Signal(str)
    finished = Signal(str, str)
    failed = Signal(str)

    def __init__(self, video_path: str, srt_path: str, language: str = "en") -> None:
        super().__init__()
        self.video_path = Path(video_path)
        self.srt_path = Path(srt_path)
        self.language = language

    @Slot()
    def run(self) -> None:
        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            wav_path = OUTPUT_DIR / f"{self.video_path.stem}.wav"
            json_path = OUTPUT_DIR / f"{self.video_path.stem}.json"

            self.status.emit("Extracting audio...")
            self.log.emit(f"[INFO] Video: {self.video_path}")
            extract_audio_to_wav(self.video_path, wav_path)

            self.status.emit("Transcribing audio...")
            segments = transcribe_wav(
                wav_path=wav_path,
                language=self.language,
                progress_callback=lambda msg: self.log.emit(f"[INFO] {msg}"),
            )

            if not segments:
                raise RuntimeError("No speech segments detected.")

            self.status.emit("Writing files...")
            write_srt(segments, self.srt_path)
            write_json(segments, json_path)

            self.status.emit("Done")
            self.finished.emit(str(self.srt_path), str(json_path))

        except Exception as exc:
            self.status.emit("Failed")
            self.failed.emit(str(exc))