import os
import win32com.client as win32
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QLineEdit, QHBoxLayout
from utils.logger import logger

class OfficeProtectorTab(QWidget):
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        
        desc_label = QLabel("중요한 과제나 프로젝트 문서(Excel, Word)를 비밀번호로 보호합니다.\n(로컬에 설치된 Office 앱을 백그라운드 연동하여 안전하게 설정합니다)")
        layout.addWidget(desc_label)
        
        # 1. 파일 선택부 (QLineEdit + Browse 버튼)
        file_layout = QHBoxLayout()
        file_layout.addWidget(QLabel("파일 경로:"))
        
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("보호할 Excel 또는 Word 파일을 선택하세요...")
        self.file_input.setReadOnly(True)  # 직접 입력보다는 Browse 권장
        file_layout.addWidget(self.file_input)
        
        file_btn = QPushButton("파일 선택(Browse)")
        file_btn.clicked.connect(self.select_file)
        file_layout.addWidget(file_btn)
        
        layout.addLayout(file_layout)
        
        # 2. 비밀번호 입력부 (EchoMode.Password)
        pw_layout = QHBoxLayout()
        pw_layout.addWidget(QLabel("설정할 비밀번호:"))
        
        self.pw_input = QLineEdit()
        self.pw_input.setEchoMode(QLineEdit.Password)  # 비밀번호 가리기 (보안 필수)
        self.pw_input.setPlaceholderText("보안을 위해 텍스트가 가려집니다")
        pw_layout.addWidget(self.pw_input)
        
        layout.addLayout(pw_layout)
        
        # 3. 실행 버튼
        run_btn = QPushButton("비밀번호 설정 실행")
        run_btn.clicked.connect(self.run_task)
        run_btn.setFixedHeight(40)
        run_btn.setStyleSheet("font-weight: bold; background-color: #2980b9; color: white;")
        layout.addWidget(run_btn)
        
        layout.addStretch()

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Office 파일 선택", 
            "", 
            "Office Files (*.xlsx *.xls *.docx *.doc)"
        )
        if file_path:
            norm_path = os.path.normpath(file_path)
            self.file_input.setText(norm_path)
            logger.info(f"[문서 보안] 파일 경로가 선택되었습니다: {norm_path}")

    def run_task(self):
        file_path = self.file_input.text()
        if not file_path or not os.path.exists(file_path):
            logger.warning("[문서 보안] 먼저 유효한 파일을 선택해주세요.")
            return
            
        password = self.pw_input.text()
        if not password:
            logger.warning("[문서 보안] 설정할 비밀번호를 입력해주세요.")
            return

        ext = file_path.lower()
        
        # 확장자를 판별하여 적절한 오피스 프로그램 제어
        if ext.endswith('.xlsx') or ext.endswith('.xls'):
            self.protect_excel_file(file_path, password)
        elif ext.endswith('.docx') or ext.endswith('.doc'):
            self.protect_word_file(file_path, password)
        else:
            logger.error("[문서 보안] 지원하지 않는 파일 형식입니다. (Excel, Word만 가능)")

    def protect_excel_file(self, file_path, password):
        logger.info(f"[문서 보안] 백그라운드에서 Excel을 실행하여 암호화를 준비합니다...")
        excel = None
        try:
            excel = win32.Dispatch("Excel.Application")
            excel.Visible = False       # 화면에 엑셀 창 숨기기
            excel.DisplayAlerts = False # 저장할 때 경고창 무시
            
            logger.info(f"[문서 보안] 문서를 여는 중... (이미 열려있는 경우 에러가 발생할 수 있습니다)")
            wb = excel.Workbooks.Open(file_path)
            wb.Password = password      # 비밀번호 속성 설정
            wb.Save()                   # 저장
            wb.Close()
            
            logger.info(f"[문서 보안: 성공] 엑셀 파일에 성공적으로 암호를 설정했습니다: {os.path.basename(file_path)}")
            self.pw_input.clear()
        except Exception as e:
            logger.error(f"[문서 보안: 에러] 엑셀 파일 암호 설정 중 오류 발생 (오피스가 설치되어 있지 않거나 파일이 사용 중일 가능성): {str(e)}")
        finally:
            if excel:
                try:
                    excel.Quit()
                except Exception:
                    pass

    def protect_word_file(self, file_path, password):
        logger.info(f"[문서 보안] 백그라운드에서 Word를 실행하여 암호화를 준비합니다...")
        word = None
        try:
            word = win32.Dispatch("Word.Application")
            word.Visible = False
            word.DisplayAlerts = False
            
            logger.info(f"[문서 보안] 문서를 여는 중... (이미 열려있는 경우 에러가 발생할 수 있습니다)")
            doc = word.Documents.Open(file_path)
            doc.Password = password
            doc.Save()
            doc.Close()
            
            logger.info(f"[문서 보안: 성공] 워드 파일에 성공적으로 암호를 설정했습니다: {os.path.basename(file_path)}")
            self.pw_input.clear()
        except Exception as e:
            logger.error(f"[문서 보안: 에러] 워드 파일 암호 설정 중 오류 발생 (오피스가 설치되어 있지 않거나 파일이 사용 중일 가능성): {str(e)}")
        finally:
            if word:
                try:
                    word.Quit()
                except Exception:
                    pass
