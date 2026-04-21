import sys
import subprocess
import winreg
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtCore import Qt
from utils.logger import logger

class AppListerTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        desc_label = QLabel("CS 전공자 필수 개발 도구 설치 현황을 즉시 스캔합니다 (Developer Tool Inventory).")
        layout.addWidget(desc_label)
        
        # Scan Button Layout
        btn_layout = QHBoxLayout()
        self.scan_btn = QPushButton("Refresh / Scan Now")
        self.scan_btn.clicked.connect(self.run_scan)
        self.scan_btn.setFixedWidth(200)
        self.scan_btn.setFixedHeight(40)
        btn_layout.addWidget(self.scan_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Table UI
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Tool", "Status", "Version"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers) # 읽기 전용
        layout.addWidget(self.table)
        
        # Detection Target Tools
        self.target_tools = [
            {"name": "Python", "cmd": "python --version"},
            {"name": "Git", "cmd": "git --version"},
            {"name": "Java (JDK)", "cmd": "java -version"},
            {"name": "Node.js", "cmd": "node -v"},
            {"name": "C++ Compiler (gcc)", "cmd": "gcc --version"}
        ]
        
    def check_registry(self, tool_name):
        """명령어 실행 실패 시 레지스트리를 스캔하여 우회적으로 설치 여부를 파악합니다."""
        paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
        ]
        # 검색 키워드 정제
        search_term = tool_name.split()[0].lower()
        if search_term == "c++":
            search_term = "visual studio"

        for hkey, dpath in paths:
            try:
                key = winreg.OpenKey(hkey, dpath)
                for i in range(0, winreg.QueryInfoKey(key)[0]):
                    try:
                        skey_name = winreg.EnumKey(key, i)
                        skey = winreg.OpenKey(key, skey_name)
                        display_name, _ = winreg.QueryValueEx(skey, "DisplayName")
                        if display_name and search_term in str(display_name).lower():
                            version = "Unknown (found in registry)"
                            try:
                                version, _ = winreg.QueryValueEx(skey, "DisplayVersion")
                            except Exception:
                                pass
                            return {"Status": "Installed", "Version": str(version)}
                    except Exception:
                        pass
            except Exception:
                pass
        return {"Status": "Not Found", "Version": "N/A"}

    def run_scan(self):
        logger.info("[Dev Inventory] 개발 도구 환경 설치 내역 스캐닝을 시작합니다...")
        self.table.setRowCount(0)
        
        results = []
        for tool in self.target_tools:
            name = tool["name"]
            cmd = tool["cmd"]
            installed = False
            version_info = "N/A"
            
            try:
                # subprocess 콜 실행 (콘솔창 깜빡임 방지 플래그 적용)
                kwargs = {}
                if sys.platform == "win32":
                    kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
                process = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, 
                    shell=True, text=True, **kwargs
                )
                stdout, _ = process.communicate()
                
                # 정상 코드 반환 시 출력문에서 버전 추출 (성공 시)
                if process.returncode == 0 and stdout and stdout.strip():
                    installed = True
                    # 첫 번째 라인만 추출하여 깔끔하게 요약
                    version_info = stdout.strip().split('\n')[0][:50]
            except Exception:
                pass
                
            # 1차 체크 실패 (환경변수 누락 등)시 레지스트리 2차 체크
            if not installed:
                reg_result = self.check_registry(name)
                if reg_result["Status"] == "Installed":
                    installed = True
                    version_info = reg_result["Version"]
            
            status_text = "Installed" if installed else "Not Found"
            results.append({
                "Tool": name,
                "Status": status_text,
                "Version": version_info
            })
            
            # Python Not Found 일 경우 강력한 Warning 로깅 (요구사항)
            if name == "Python" and not installed:
                logger.warning("[Dev Inventory] 경고: 핵심 도구인 Python이 감지되지 않았습니다. 설치 경로를 확인하세요.")
            
        # UI Table 갱신
        self.table.setRowCount(len(results))
        for row, item in enumerate(results):
            tool_item = QTableWidgetItem(item["Tool"])
            status_item = QTableWidgetItem(item["Status"])
            version_item = QTableWidgetItem(item["Version"])
            
            status_item.setTextAlignment(Qt.AlignCenter)
            version_item.setTextAlignment(Qt.AlignCenter)
            
            # Color and bold style updates
            font = QFont()
            font.setBold(True)
            status_item.setFont(font)
            
            if item["Status"] == "Installed":
                status_item.setForeground(QColor("#27ae60")) # Darker Green
            else:
                status_item.setForeground(QColor("#e74c3c")) # Red
                
            self.table.setItem(row, 0, tool_item)
            self.table.setItem(row, 1, status_item)
            self.table.setItem(row, 2, version_item)
            
        logger.info(f"[Dev Inventory] 스캐닝이 성공적으로 완료되었습니다. (스캔된 갯수: {len(results)}개)")
