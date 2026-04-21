import psutil
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt5.QtCore import Qt, QTimer
from utils.logger import logger

class ProcessMonitorTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        desc_label = QLabel("시스템 리소스를 모니터링하고 좀비 프로세스나 과부하 프로세스를 강제 종료합니다.")
        layout.addWidget(desc_label)
        
        # 1. 상단 버튼 레이아웃
        btn_layout = QHBoxLayout()
        self.refresh_btn = QPushButton("새로고침(Refresh)")
        self.refresh_btn.setFixedWidth(150)
        self.refresh_btn.clicked.connect(self.load_processes)
        
        self.kill_btn = QPushButton("프로세스 종료(End Task)")
        self.kill_btn.setFixedWidth(200)
        self.kill_btn.clicked.connect(self.kill_selected_process)
        self.kill_btn.setStyleSheet("background-color: #c0392b; color: white; font-weight: bold;")
        
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.kill_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 2. 메인 프로세스 테이블
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "PID", "CPU (%)", "Memory (MB)"])
        # Name 필드를 늘려서 보기 좋게 구성
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)  # 전체 행 선택
        layout.addWidget(self.table)
        
        # 프로세스 상태 관리 및 CPU 최적화를 위한 딕셔너리
        self.proc_cache = {}
        
        # 3. 3초마다 자동 갱신 (QTimer)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.load_processes)
        self.timer.start(3000)
        
        # 초기 실행
        self.load_processes()

    def get_process_list(self):
        proc_list = []
        
        for proc in psutil.process_iter(['name', 'pid', 'cpu_percent', 'memory_info']):
            try:
                info = proc.info
                name = info['name']
                pid = info['pid']
                
                # psutil cpu_percent의 상태값을 유지하기 위해 프로세스 객체를 활용 (Non-blocking)
                cpu = info['cpu_percent'] if info['cpu_percent'] is not None else 0.0
                mem = info['memory_info'].rss / (1024 * 1024) if info['memory_info'] else 0.0
                
                # 공백이나 유휴(Idle) 시스템 프로세스 제외
                if name and "Idle" not in name:
                    proc_list.append({"name": name, "pid": pid, "cpu": cpu, "mem": mem})
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
                
        # 요구사항: 메모리 속도를 기준으로 내림차순 정렬 (가장 많이 잡아먹는 프로세스 순)
        proc_list.sort(key=lambda x: x["mem"], reverse=True)
        
        # UI 가시성을 위해 상위 250개 프로세스만 표시
        return proc_list[:250]

    def load_processes(self):
        # 갱신 시 화면이 튀는 것을 방지하기 위해 사용자가 선택한 행과 스크롤 위치 기록
        v_scroll = self.table.verticalScrollBar().value()
        selected_pid = None
        current_row = self.table.currentRow()
        if current_row >= 0:
            pid_item = self.table.item(current_row, 1)
            if pid_item:
                selected_pid = pid_item.text()
                
        proc_list = self.get_process_list()
        
        # 화면 데이터 재입력
        self.table.setRowCount(len(proc_list))
        new_selection_row = -1
        
        for row, proc in enumerate(proc_list):
            name_item = QTableWidgetItem(proc["name"])
            
            p_val = str(proc["pid"])
            pid_item = QTableWidgetItem(p_val)
            pid_item.setTextAlignment(Qt.AlignCenter)
            if p_val == selected_pid:
                new_selection_row = row
            
            cpu_item = QTableWidgetItem(f"{proc['cpu']:.1f} %")
            cpu_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            mem_item = QTableWidgetItem(f"{proc['mem']:.1f} MB")
            mem_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, pid_item)
            self.table.setItem(row, 2, cpu_item)
            self.table.setItem(row, 3, mem_item)
            
        # 스크롤 및 선택 복원
        self.table.verticalScrollBar().setValue(v_scroll)
        if new_selection_row != -1:
            self.table.selectRow(new_selection_row)

    def kill_selected_process(self):
        row = self.table.currentRow()
        if row < 0:
            logger.warning("[프로세스 관리] 종료할 프로세스를 선택해주세요.")
            return
            
        name_item = self.table.item(row, 0)
        pid_item = self.table.item(row, 1)
        if not name_item or not pid_item:
            return
            
        proc_name = name_item.text()
        try:
            pid = int(pid_item.text())
        except ValueError:
            return
            
        # 종료 로직
        try:
            p = psutil.Process(pid)
            p.terminate()
            logger.info(f"[프로세스 관리] 스캔 결과: '{proc_name}' (PID: {pid}) 프로세스를 성공적으로 종료했습니다.")
            self.load_processes() # 갱신
        except psutil.NoSuchProcess:
            logger.warning(f"[프로세스 관리] 실패: '{proc_name}' 프로세스는 이미 종료되었거나 찾을 수 없습니다.")
        except psutil.AccessDenied:
            logger.error(f"[프로세스 관리] 권한 거부: '{proc_name}' (PID: {pid}) 프로세스는 시스템 중요 프로세스이거나 관리자 권한이 필요합니다.")
        except Exception as e:
            logger.error(f"[프로세스 관리] 알 수 없는 시스템 오류: {str(e)}")
