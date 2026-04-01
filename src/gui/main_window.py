from pathlib import Path

from PySide6.QtCore import QThread
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app_config import APP_NAME, OUTPUT_DIR, FFMPEG_EXE, MODEL_BIN
from gui.worker import TranscriptionWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(900, 620)

        self.thread: QThread | None = None
        self.worker: TranscriptionWorker | None = None

        self.video_edit = QLineEdit()
        self.srt_edit = QLineEdit()
        self.language_combo = QComboBox()
        self.language_combo.addItems(["en"])

        self.status_label = QLabel("Ready")
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)

        self.log_box = QPlainTextEdit()
        self.log_box.setReadOnly(True)

        self.browse_video_btn = QPushButton("Browse video...")
        self.browse_output_btn = QPushButton("Choose output...")
        self.start_btn = QPushButton("Start")
        self.clear_btn = QPushButton("Clear log")

        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        form = QGridLayout()
        form.addWidget(QLabel("Video file"), 0, 0)
        form.addWidget(self.video_edit, 1, 0)
        form.addWidget(self.browse_video_btn, 1, 1)

        form.addWidget(QLabel("Output SRT"), 2, 0)
        form.addWidget(self.srt_edit, 3, 0)
        form.addWidget(self.browse_output_btn, 3, 1)

        form.addWidget(QLabel("Language"), 4, 0)
        form.addWidget(self.language_combo, 5, 0)

        self.video_edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.srt_edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout.addLayout(form)

        row = QHBoxLayout()
        row.addWidget(self.start_btn)
        row.addWidget(self.clear_btn)
        layout.addLayout(row)

        layout.addWidget(QLabel("Status"))
        layout.addWidget(self.status_label)
        layout.addWidget(self.progress)

        layout.addWidget(QLabel("Log"))
        layout.addWidget(self.log_box, stretch=1)

    def _connect_signals(self) -> None:
        self.browse_video_btn.clicked.connect(self.select_video)
        self.browse_output_btn.clicked.connect(self.select_output)
        self.start_btn.clicked.connect(self.start_transcription)
        self.clear_btn.clicked.connect(self.log_box.clear)

    def select_video(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select video file",
            "",
            "Video Files (*.mp4 *.mkv *.avi *.mov *.m4v *.wmv);;All Files (*)",
        )
        if file_path:
            self.video_edit.setText(file_path)
            if not self.srt_edit.text().strip():
                self.srt_edit.setText(str(OUTPUT_DIR / f"{Path(file_path).stem}.srt"))

    def select_output(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Choose output SRT",
            "",
            "SRT Files (*.srt)",
        )
        if file_path:
            self.srt_edit.setText(file_path)

    def append_log(self, message: str) -> None:
        self.log_box.appendPlainText(message)

    def set_running(self, running: bool) -> None:
        self.start_btn.setEnabled(not running)
        self.browse_video_btn.setEnabled(not running)
        self.browse_output_btn.setEnabled(not running)
        self.progress.setVisible(running)

    def validate_inputs(self) -> bool:
        video_path = Path(self.video_edit.text().strip())
        srt_path = Path(self.srt_edit.text().strip())

        if not video_path.exists():
            QMessageBox.critical(self, "Error", "Please select a valid video file.")
            return False
        if not self.srt_edit.text().strip():
            QMessageBox.critical(self, "Error", "Please select an output SRT file.")
            return False
        if not FFMPEG_EXE.exists():
            QMessageBox.critical(self, "Error", f"FFmpeg not found:\n{FFMPEG_EXE}")
            return False
        if not MODEL_BIN.exists():
            QMessageBox.critical(self, "Error", f"Model file not found:\n{MODEL_BIN}")
            return False

        srt_path.parent.mkdir(parents=True, exist_ok=True)
        return True

    def start_transcription(self) -> None:
        if not self.validate_inputs():
            return

        self.set_running(True)
        self.status_label.setText("Starting...")
        self.append_log("[INFO] Starting job...")

        self.thread = QThread()
        self.worker = TranscriptionWorker(
            video_path=self.video_edit.text().strip(),
            srt_path=self.srt_edit.text().strip(),
            language=self.language_combo.currentText(),
        )
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.log.connect(self.append_log)
        self.worker.status.connect(self.status_label.setText)
        self.worker.finished.connect(self.on_finished)
        self.worker.failed.connect(self.on_failed)

        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def on_finished(self, srt_path: str, json_path: str) -> None:
        self.set_running(False)
        self.append_log(f"[DONE] SRT saved: {srt_path}")
        self.append_log(f"[DONE] JSON saved: {json_path}")
        QMessageBox.information(self, "Success", f"SRT created successfully:\n{srt_path}")

    def on_failed(self, error_message: str) -> None:
        self.set_running(False)
        self.append_log(f"[ERROR] {error_message}")
        QMessageBox.critical(self, "Error", error_message)