import sys
import os
import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QFileDialog,
    QVBoxLayout, QWidget, QLabel, QProgressBar
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from moviepy import VideoFileClip

class VideoProcessor(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    use_gpu = cv2.cuda.getCudaEnabledDeviceCount() > 0

    def __init__(self, input_path, output_path):
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path

    def run(self):
        cap = cv2.VideoCapture(self.input_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        original_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        original_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        output_size = (1080, 1920)
        scale = min(output_size[0] / original_w, output_size[1] / original_h)
        new_w, new_h = int(original_w * scale), int(original_h * scale)

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        temp_video_path = "temp_blurred_video.mp4"
        out = cv2.VideoWriter(temp_video_path, fourcc, fps, output_size)

        frame_idx = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if self.use_gpu:
                gpu_frame = cv2.cuda_GpuMat()
                gpu_frame.upload(frame)
                resized_bg = cv2.resize(frame, output_size)
                gpu_bg = cv2.cuda_GpuMat()
                gpu_bg.upload(resized_bg)
                blurred = cv2.cuda.createGaussianFilter(gpu_bg.type(), -1, (51, 51), 30).apply(gpu_bg)
                bg = blurred.download()
            else:
                bg = cv2.resize(frame, output_size)
                bg = cv2.GaussianBlur(bg, (51, 51), 30)

            fg = cv2.resize(frame, (new_w, new_h))
            top = (output_size[1] - new_h) // 2
            left = (output_size[0] - new_w) // 2
            bg[top:top+new_h, left:left+new_w] = fg
            out.write(bg)

            frame_idx += 1
            self.progress.emit(int((frame_idx / frame_count) * 100))

        cap.release()
        out.release()

        # Add original audio back
        video = VideoFileClip(temp_video_path)
        original = VideoFileClip(self.input_path)
        final = video.with_audio(original.audio)
        final.write_videofile(self.output_path, codec="libx264", audio_codec="aac")

        os.remove(temp_video_path)
        self.finished.emit(self.output_path)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video Blurring App")
        self.setFixedSize(400, 300)

        self.label = QLabel("Upload a video to start processing.", self)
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
