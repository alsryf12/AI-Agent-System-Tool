import os
import subprocess
import webbrowser
from utils.logger import logger

class WorkspaceManager:
    """
    사용자가 선택한 과목에 맞춰 특정 폴더(워크스페이스)를 생성 및 열고,
    과목 특성에 맞는 개발 환경(Colab 브라우저 혹은 VS Code)을 자동으로 띄우는 클래스
    """
    def __init__(self):
        # 사용자 홈 디렉토리를 구하고, OneDrive/Desktop 혹은 기본 Desktop 경로로 '컴공3학년' 폴더 지정
        home = os.path.expanduser("~")
        onedrive_desktop = os.path.join(home, "OneDrive", "Desktop")
        default_desktop = os.path.join(home, "Desktop")
        
        if os.path.exists(onedrive_desktop):
            base_desktop = onedrive_desktop
        else:
            base_desktop = default_desktop
            
        self.base_dir = os.path.join(base_desktop, "컴공3학년")
        
        # 베이스 디렉토리가 없다면 생성
        if not os.path.exists(self.base_dir):
            try:
                os.makedirs(self.base_dir)
            except Exception:
                pass # 권한이나 기타 문제 무시

    def run_environment(self, subject):
        logger.info(f"[{subject}] 환경 구성을 시작합니다...")
        
        subject_folder = os.path.join(self.base_dir, subject)
        
        # 과목 폴더가 없을 경우 자동 생성
        if not os.path.exists(subject_folder):
            try:
                os.makedirs(subject_folder)
                logger.info(f"[{subject}] 폴더가 존재하지 않아 새로 생성했습니다: {subject_folder}")
            except Exception as e:
                logger.error(f"[{subject}] 폴더 생성 실패: {str(e)}")
                return
        
        try:
            # 공통: 윈도우 탐색기로 해당 과목 폴더 열기
            os.startfile(subject_folder)
            
            # 과목별 환경실행 분기
            if subject in ["인공지능기초", "파이썬"]:
                # 웹 브라우저에서 Google Colab 실행
                url = "https://colab.research.google.com/"
                webbrowser.open(url)
                logger.info(f"[{subject}] 탐색기 오픈 및 브라우저에서 Google Colab 접속 완료")
                
            elif subject in ["알고리즘기초", "소프트웨어공학", "서버프로그래밍"]:
                # VS Code 실행 ('code' 명령어가 환경 변수에 등록되어 있어야 함)
                # subprocess를 이용해 백그라운드로 실행
                subprocess.Popen(["code", "."], cwd=subject_folder, shell=True)
                logger.info(f"[{subject}] 탐색기 오픈 및 폴더 내 VS Code 실행 완료")
                
            else:
                logger.warning(f"[{subject}] 등록되지 않은 과목 환경입니다.")
                
        except Exception as e:
            logger.error(f"[{subject}] 환경 실행 중 오류 발생: {str(e)}")
