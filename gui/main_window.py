from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QComboBox, QPushButton
from PyQt5.QtCore import Qt
from gui.log_widget import LogWidget
from utils.logger import setup_logger, logger

# 각 기능 모듈들 (Skill) 불러오기
from skills.file_manager import FileManagerTab
from skills.app_lister import AppListerTab
from skills.process_monitor import ProcessMonitorTab
from skills.office_protector import OfficeProtectorTab
from skills.ai_health_check import AIHealthCheckTab
from skills.workspace_manager import WorkspaceManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI 지능형 시스템 유틸리티")
        self.resize(850, 650)
        
        # 메인 위젯 및 레이아웃 설정
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # --- 워크스페이스 매니저 UI (최상단) ---
        self.workspace_mgr = WorkspaceManager()
        
        workspace_layout = QHBoxLayout()
        workspace_layout.setContentsMargins(5, 5, 5, 10)
        
        workspace_label = QLabel("과목별 워크스페이스:")
        workspace_label.setStyleSheet("font-weight: bold; font-size: 11pt;")
        
        self.subject_combo = QComboBox()
        self.subjects = ["인공지능기초", "알고리즘기초", "파이썬", "소프트웨어공학", "서버프로그래밍"]
        self.subject_combo.addItems(self.subjects)
        self.subject_combo.setStyleSheet("font-size: 10pt; padding: 2px;")
        
        workspace_btn = QPushButton("환경 실행")
        workspace_btn.setStyleSheet("font-size: 10pt; padding: 4px 15px; font-weight: bold;")
        workspace_btn.clicked.connect(self.run_workspace)
        
        workspace_layout.addWidget(workspace_label)
        workspace_layout.addWidget(self.subject_combo)
        workspace_layout.addWidget(workspace_btn)
        workspace_layout.addStretch()
        
        main_layout.addLayout(workspace_layout)
        
        # 중간: 기능별 탭 (Tabs)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs, stretch=7) # 탭 부분이 화면의 7할을 차지
        
        # 탭 초기화
        self.init_tabs()
        
        # 하단: 실시간 작업 로그 창 지정
        self.log_widget = LogWidget()
        log_label = QLabel("실시간 작업 로그:")
        log_label.setStyleSheet("font-weight: bold; margin-top: 5px;")
        main_layout.addWidget(log_label, stretch=0)
        main_layout.addWidget(self.log_widget, stretch=3) # 로그창이 화면의 3할을 차지
        
        # 전역 로거 설정 (로그 텍스트가 GUI로 전달되도록 콜백 연결)
        setup_logger(self.log_widget.log_callback)
        logger.info("AI 지능형 시스템 유틸리티 메인 화면이 성공적으로 로드되었습니다.")

    def init_tabs(self):
        self.tabs.addTab(FileManagerTab(), "과제 파일 정리")
        self.tabs.addTab(AppListerTab(), "개발 도구 점검")
        self.tabs.addTab(ProcessMonitorTab(), "시스템 프로세스 관리")
        self.tabs.addTab(OfficeProtectorTab(), "문서 보안 관리")
        self.tabs.addTab(AIHealthCheckTab(), "AI 지능형 시스템 진단")

    def run_workspace(self):
        subject = self.subject_combo.currentText()
        self.workspace_mgr.run_environment(subject)
