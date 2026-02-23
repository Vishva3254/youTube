import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QFileDialog,
    QVBoxLayout, QWidget, QLabel, QProgressBar
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from moviepy import VideoFileClip, TextClip, CompositeVideoClip


# ==== USER-CONTROLLED TEXT CONFIGURATION ====
TIMELINE_TEXT = "Late Cretaceous — 75 to 71 million years ago"
FACT_TEXT = "Velociraptors were fast, feathered hunters with deadly clawed feet!"

# Timing for text overlays (in seconds)
TIMELINE_START = 6.0
FACT_START = 7.0
TEXT_DURATION = 1.0  # each text shows for 1 second
# ============================================


class VideoProcessor(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)

    def __init__(self, input_path, output_path):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path

    def run(self):
        # Load original video
        clip = VideoFileClip(self.input_path)
        w, h = clip.size

        # Create text clips
        timeline_text = TextClip(
            TIMELINE_TEXT,
            fontsize=48,
            color='white',
            size=(clip.w - 100, None),
            method='caption'
        ).set_position(("center", clip.h - 150)).set_start(TIMELINE_START).set_duration(TEXT_DURATION)

        fact_text = TextClip(
            FACT_TEXT,
            fontsize=42,
            color='white',
            size=(clip.w - 100, None),
            method='caption'
        ).set_position(("center", clip.h - 80)).set_start(FACT_START).set_duration(TEXT_DURATION)
        # Combine original video with text
        final = CompositeVideoClip([clip, timeline_text, fact_text])
        final = final.set_audio(clip.audio)

        # Write final video
        final.write_videofile(self.output_path, codec="libx264", audio_codec="aac", preset="ultrafast")

        self.finished.emit(self.output_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add Dinosaur Facts to Video")
        self.setFixedSize(400, 300)

        self.label = QLabel("Upload a video to add text.", self)
        self.label.setAlignment(Qt.AlignCenter)

        self.button = QPushButton("Upload Video")
        self.button.clicked.connect(self.upload_video)

        self.progress = QProgressBar()
        self.progress.setValue(0)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        layout.addWidget(self.progress)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.processor = None

    def upload_video(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Video File", "", "Videos (*.mp4 *.mov *.avi)")
        if not file_path:
            return

        save_path, _ = QFileDialog.getSaveFileName(self, "Save Processed Video", "", "MP4 Video (*.mp4)")
        if not save_path:
            return

        self.label.setText("Processing...")
        self.button.setEnabled(False)

        self.processor = VideoProcessor(file_path, save_path)
        self.processor.progress.connect(self.progress.setValue)
        self.processor.finished.connect(self.processing_done)
        self.processor.start()

    def processing_done(self, output_path):
        self.label.setText(f"Done! Video saved at:\n{output_path}")
        self.button.setEnabled(True)
        self.progress.setValue(100)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

