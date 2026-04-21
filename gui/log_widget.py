from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit
from PyQt5.QtCore import pyqtSignal, QObject

class SignalHandler(QObject):
    """쓰레드 안전(Thread-safe)한 로그 출력을 위한 시그널 핸들러"""
    log_signal = pyqtSignal(str)

class LogWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 텍스트 에디터를 로그 창으로 활용
        self.text_edit = QTextEdit(self)
        self.text_edit.setReadOnly(True)
        # 터미널 느낌이 나는 스타일 적용
        self.text_edit.setStyleSheet("background-color: #1e1e1e; color: #a9b7c6; font-family: Consolas, monospace; font-size: 10pt;")
        layout.addWidget(self.text_edit)
        
        self.signal_handler = SignalHandler()
        self.signal_handler.log_signal.connect(self.append_log)
        
    def append_log(self, msg):
        self.text_edit.append(msg)
        # 새로운 로그가 추가되면 스크롤을 맨 아래로 내림
        scrollbar = self.text_edit.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def log_callback(self, msg):
        """외부 로거에서 호출할 콜백 함수. 시그널을 발생시켜 안전하게 GUI를 업데이트함"""
        self.signal_handler.log_signal.emit(msg)
