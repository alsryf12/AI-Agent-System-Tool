import psutil
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QProgressBar, QGroupBox, QTextEdit
from PyQt5.QtCore import Qt
from utils.logger import logger

class AIHealthCheckTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        desc_label = QLabel("인공지능기초 최종 모듈: 현재 시스템의 리소스 상태를 인공지능이 분석하고 프로그래밍 환경에 최적화된 조언을 제공합니다.")
        layout.addWidget(desc_label)
        
        # 1. 시스템 정보 프로그레스 바 (CPU, RAM, Disk)
        resource_group = QGroupBox("시스템 실시간 리소스 현황")
        resource_group.setStyleSheet("QGroupBox { font-weight: bold; }")
        res_layout = QVBoxLayout()
        
        # CPU
        cpu_layout = QHBoxLayout()
        cpu_layout.addWidget(QLabel("CPU 사용량:"))
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setTextVisible(True)
        cpu_layout.addWidget(self.cpu_bar)
        res_layout.addLayout(cpu_layout)
        
        # RAM
        ram_layout = QHBoxLayout()
        ram_layout.addWidget(QLabel("RAM 사용량:"))
        self.ram_bar = QProgressBar()
        self.ram_bar.setTextVisible(True)
        ram_layout.addWidget(self.ram_bar)
        res_layout.addLayout(ram_layout)
        
        # Disk
        disk_layout = QHBoxLayout()
        disk_layout.addWidget(QLabel("Disk 사용량:"))
        self.disk_bar = QProgressBar()
        self.disk_bar.setTextVisible(True)
        disk_layout.addWidget(self.disk_bar)
        res_layout.addLayout(disk_layout)
        
        resource_group.setLayout(res_layout)
        layout.addWidget(resource_group)
        
        # 2. AI 조언 리포트 영역
        report_group = QGroupBox("✨ 안티그레비티 에이전트 조언 리포트")
        report_group.setStyleSheet("QGroupBox { font-weight: bold; color: #8e44ad; }")
        rep_layout = QVBoxLayout()
        
        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        # 가독성을 높이기 위해 배경색과 글꼴 조절
        self.report_text.setStyleSheet("background-color: #fef9e7; color: #2c3e50; font-size: 11pt; padding: 10px; font-weight: bold;")
        self.report_text.setPlaceholderText("시스템 정밀 진단을 시작하면 이곳에 AI 에이전트의 맞춤형 조언이 표시됩니다.")
        rep_layout.addWidget(self.report_text)
        
        report_group.setLayout(rep_layout)
        layout.addWidget(report_group, stretch=1)
        
        # 3. 진단 버튼
        self.diag_btn = QPushButton("시스템 정밀 진단 시작")
        self.diag_btn.setFixedHeight(45)
        self.diag_btn.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; font-size: 12pt; border-radius: 5px;")
        self.diag_btn.clicked.connect(self.run_diagnosis)
        layout.addWidget(self.diag_btn)
        
        # 하단 로그창 초기화 메시지 (최종 로드 확인용)
        logger.info("[AI 지능형 시스템 진단] 모듈 로드 완료. 모든 시스템 준비되었습니다.")

    def update_progress_bar_color(self, bar, value):
        # 사용량 수준에 따라 프로그레스 바 색상을 동적으로 변경합니다
        if value < 50:
            color = "#2ecc71" # 녹색 (안전)
        elif value < 80:
            color = "#f1c40f" # 노란색 (주의)
        else:
            color = "#e74c3c" # 빨간색 (위험)
        
        bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {color}; }}")

    def run_diagnosis(self):
        logger.info("[AI 진단] 시스템 리소스 데이터 수집 및 분석 중...")
        self.diag_btn.setText("진단 중...")
        self.diag_btn.setEnabled(False)
        
        # 데이터 수집 (CPU 사용량의 경우 신뢰도를 위해 0.5초 interval 활성화)
        cpu_usage = psutil.cpu_percent(interval=0.5)
        ram_info = psutil.virtual_memory()
        ram_usage = ram_info.percent
        disk_info = psutil.disk_usage('/')
        disk_usage = disk_info.percent
        
        # 프로그레스 바 UI 갱신
        self.cpu_bar.setValue(int(cpu_usage))
        self.update_progress_bar_color(self.cpu_bar, cpu_usage)
        
        self.ram_bar.setValue(int(ram_usage))
        self.update_progress_bar_color(self.ram_bar, ram_usage)
        
        self.disk_bar.setValue(int(disk_usage))
        self.update_progress_bar_color(self.disk_bar, disk_usage)
        
        # Top 3 프로세스 추출 로직
        procs = []
        for proc in psutil.process_iter(['name', 'memory_info']):
            try:
                mem = proc.info.get('memory_info')
                if mem:
                    procs.append((proc.info['name'], mem.rss))
            except Exception:
                pass
        
        procs.sort(key=lambda x: x[1], reverse=True)
        top_procs = procs[:3]
        
        # 리포트 문구 조립
        report_msg = "🔍 [시스템 분석 결과]\n"
        report_msg += f"- CPU 사용량: {cpu_usage}%\n- RAM 사용량: {ram_usage}%\n- Disk 사용량: {disk_usage}%\n\n"
        
        report_msg += "🔥 [상위 메모리 점유 프로세스 Top 3]\n"
        for idx, (pname, mem) in enumerate(top_procs, 1):
            mem_mb = mem / (1024 * 1024)
            report_msg += f"  {idx}. {pname} ({mem_mb:.1f} MB)\n"
        
        report_msg += "\n💡 [안티그레비티 에이전트의 맞춤형 조언]\n"
        
        # 인텔리전스 로직 분기점
        advices = []
        if ram_usage > 80:
            advices.append("👉 현재 메모리 사용량이 80%를 넘었습니다. 원활한 서버 프로그래밍 실습을 위해 사용하지 않는 브라우저 탭이나 무거운 IDE를 종료하는 것을 추천합니다.")
        
        if disk_usage > 90: # 디스크 여유 공간이 10% 미만인 경우
            advices.append("👉 디스크 여유 공간이 10% 미만입니다. '과제 파일 정리' 기능을 이용해 오래된 프로젝트를 정리해보세요.")
            
        if not advices:
            advices.append("👉 시스템 상태가 최적입니다! 오늘도 즐거운 코딩 되세요.")
            
        report_msg += "\n".join(advices)
        
        self.report_text.setText(report_msg)
        
        self.diag_btn.setText("시스템 정밀 진단 시작")
        self.diag_btn.setEnabled(True)
        logger.info("[AI 진단] 정밀 진단 리포트 생성이 성공적으로 완료되었습니다.")
