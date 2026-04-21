import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog, QLineEdit
from utils.logger import logger

class FileManagerTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        
        desc_label = QLabel("과제 제출 양식에 맞춰 파일 확장자를 일괄 수 단위로 변경합니다.")
        layout.addWidget(desc_label)
        
        # 1. Target Directory (폴더 경로 및 Browse 버튼)
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("Target Directory:"))
        self.dir_input = QLineEdit()
        self.dir_input.setPlaceholderText("작업할 폴더를 선택하세요...")
        dir_layout.addWidget(self.dir_input)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_directory)
        dir_layout.addWidget(browse_btn)
        
        layout.addLayout(dir_layout)
        
        # 2. From & To Extensions
        ext_layout = QHBoxLayout()
        
        ext_layout.addWidget(QLabel("From:"))
        self.from_input = QLineEdit()
        self.from_input.setPlaceholderText("e.g., .py")
        ext_layout.addWidget(self.from_input)
        
        ext_layout.addWidget(QLabel("To:"))
        self.to_input = QLineEdit()
        self.to_input.setPlaceholderText("e.g., .txt")
        ext_layout.addWidget(self.to_input)
        
        layout.addLayout(ext_layout)
        
        # 3. Run Batch Change (실행 버튼)
        run_btn = QPushButton("Run Batch Change")
        run_btn.clicked.connect(self.run_task)
        run_btn.setFixedHeight(40)
        layout.addWidget(run_btn)
        
        layout.addStretch()

    def browse_directory(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Target Directory")
        if folder_path:
            # 윈도우 경로를 표준화하여 QLineEdit에 표시
            self.dir_input.setText(os.path.normpath(folder_path))

    def run_task(self):
        target_dir = self.dir_input.text().strip()
        from_ext = self.from_input.text().strip()
        to_ext = self.to_input.text().strip()
        
        if not target_dir or not os.path.isdir(target_dir):
            logger.error("[입력 오류] 유효한 폴더 경로를 선택하거나 Browse 버튼을 누르세요.")
            return
            
        if not from_ext or not to_ext:
            logger.error("[입력 오류] 변경할 타겟(From) 확장자와 결과(To) 확장자를 모두 입력해주세요.")
            return
            
        # 확장자에 '.'이 생략되어 입력된 경우를 대비한 자동 수정 방어코드
        if not from_ext.startswith('.'):
            from_ext = '.' + from_ext
        if not to_ext.startswith('.'):
            to_ext = '.' + to_ext
            
        success_count = 0
        error_count = 0
        
        logger.info(f"[확장자 변경] '{from_ext}' -> '{to_ext}' 작업 시작... ({target_dir})")
        
        try:
            for filename in os.listdir(target_dir):
                if filename.endswith(from_ext):
                    old_path = os.path.join(target_dir, filename)
                    # 새 파일명 및 경로 생성
                    new_filename = filename[:-len(from_ext)] + to_ext
                    new_path = os.path.join(target_dir, new_filename)
                    
                    # 파일명 중복 체크
                    if os.path.exists(new_path):
                        logger.warning(f"[중복 오류] '{new_filename}' 파일이 이미 존재하여 건너뜁니다.")
                        error_count += 1
                        continue
                        
                    try:
                        os.rename(old_path, new_path)
                        success_count += 1
                    except PermissionError:
                        logger.error(f"[권한 오류] '{filename}' 파일에 접근 권한이 없습니다 (읽기 전용이거나 사용 중).")
                        error_count += 1
                    except Exception as e:
                        logger.error(f"[오류 발생] '{filename}' 처리 중 문제 발생: {str(e)}")
                        error_count += 1
            
            # 최종 결과 로깅
            if success_count > 0 or error_count > 0:
                logger.info(f"Total {success_count} files changed successfully. (Errors: {error_count})")
            else:
                logger.info(f"선택한 폴더에 '{from_ext}' 확장자를 가진 파일이 존재하지 않습니다.")
                
        except Exception as e:
            logger.error(f"[시스템 오류] 폴더 스캔 중 예상치 못한 치명적인 오류 발생: {str(e)}")
