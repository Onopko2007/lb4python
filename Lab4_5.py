import sys
import time
from urllib.request import urlopen, Request
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton, QMessageBox)
from PyQt6.QtCore import QObject, QThread, pyqtSignal
import matplotlib.pyplot as plt

class DownloadWorker(QObject):
    progress = pyqtSignal(int, int) # процент, индекс
    finished = pyqtSignal(int, float, int) # индекс, время, байты
    error = pyqtSignal(int, str)

    def __init__(self, index, url):
        super().__init__()
        self.index = index
        self.url = url

    def run(self):
        start_time = time.time()
        downloaded = 0
        try:
            req = Request(self.url, headers={'User-Agent': 'Mozilla/5.0'})
            with urlopen(req) as response:
                total_size = int(response.getheader('Content-Length', 0))
                filename = f"downloaded_slot_{self.index + 1}.bin"
                
                with open(filename, 'wb') as f:
                    while True:
                        chunk = response.read(4096) # Буфер 4 Кб по спецификации
                        if not chunk: break
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = int((downloaded / total_size) * 100)
                            self.progress.emit(percent, self.index)
                
                duration = time.time() - start_time
                self.progress.emit(100, self.index)
                self.finished.emit(self.index, duration, downloaded)
        except Exception as e:
            self.error.emit(self.index, str(e))

class DownloadWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Многопоточный загрузчик")
        self.setMinimumWidth(600)
        
        main_widget = QWidget()
        layout = QVBoxLayout(main_widget)

        self.urls = []
        self.bars = []
        self.lbls = []
        self.results = {}

        for i in range(3):
            h_layout = QHBoxLayout()
            h_layout.addWidget(QLabel(f"URL {i+1}:"))
            edit = QLineEdit()
            # Предзаполненные тестовые ссылки
            if i == 0: edit.setText("https://python.org/static/img/python-logo.png")
            self.urls.append(edit)
            h_layout.addWidget(edit)
            layout.addLayout(h_layout)

            p_layout = QHBoxLayout()
            bar = QProgressBar()
            lbl = QLabel("0%")
            self.bars.append(bar)
            self.lbls.append(lbl)
            p_layout.addWidget(bar)
            p_layout.addWidget(lbl)
            layout.addLayout(p_layout)

        self.btn = QPushButton("Start downloading!")
        self.btn.clicked.connect(self.start)
        layout.addWidget(self.btn)
        self.setCentralWidget(main_widget)
        
        self.active_threads = 0

    def start(self):
        self.btn.setEnabled(False)
        self.results.clear()
        valid_slots = [i for i, edit in enumerate(self.urls) if edit.text().strip()]
        self.active_threads = len(valid_slots)

        if not valid_slots:
            QMessageBox.warning(self, "Внимание", "Введите хотя бы один URL!")
            self.btn.setEnabled(True)
            return

        for idx in valid_slots:
            thread = QThread()
            worker = DownloadWorker(idx, self.urls[idx].text().strip())
            worker.moveToThread(thread)
            
            thread.started.connect(worker.run)
            worker.progress.connect(self.update_ui)
            worker.finished.connect(self.done)
            worker.error.connect(self.handle_err)
            
            worker.finished.connect(thread.quit)
            worker.error.connect(thread.quit)
            
            thread.start()
            # Предотвращаем уничтожение ссылок сборщиком мусора
            setattr(self, f"t_{idx}", thread)
            setattr(self, f"w_{idx}", worker)

    def update_ui(self, percent, idx):
        self.bars[idx].setValue(percent)
        self.lbls[idx].setText(f"{percent}%")

    def handle_err(self, idx, msg):
        QMessageBox.critical(self, "Ошибка", f"Слот {idx+1}: {msg}")
        self.active_threads -= 1
        if self.active_threads == 0: self.show_chart()

    def done(self, idx, duration, size):
        self.results[f"Файл {idx+1}"] = (duration, size)
        self.active_threads -= 1
        if self.active_threads == 0:
            self.btn.setEnabled(True)
            self.show_chart()

    def show_chart(self):
        if not self.results: return
        names = list(self.results.keys())
        times = [v[0] for v in self.results.values()]
        
        plt.figure("Статистика загрузки")
        bars = plt.bar(names, times, color='skyblue')
        plt.ylabel("Время (сек)")
        
        for bar, name in zip(bars, names):
            dur, size = self.results[name]
            s = int(dur)
            ms = int((dur - s) * 1000)
            fmt_time = f"{s}s {ms}ms" # Форматирование по ТЗ
            fmt_size = f"{size / 1024:.1f} KB"
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height(), f"{fmt_time}\n{fmt_size}", ha='center', va='bottom')
            
        plt.tight_layout()
        plt.show()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = DownloadWindow()
    w.show()
    sys.exit(app.exec())
