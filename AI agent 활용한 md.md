# AI 개발 환경 매니저 (CS Workspace Manager)

## 📌 개요
**과목명:** 인공지능기초 (중간고사 프로젝트)
**학과:** 컴퓨터정보공학과
**학번:** 202208107
**이름:** 김민교

본 프로젝트는 컴퓨터공학 전공생을 위한 **통합 개발 환경 시스템 유틸리티**입니다.
이 프로젝트의 가장 큰 특징은 **AI 에이전트(Antigravity)와의 협업 구조(Pair Programming)**를 기반으로 완성되었다는 점입니다. 개발자의 명령어 기획 및 설계 프롬프트를 뼈대로, AI가 시스템 제어(OS, 서브프로세스, 레지스트리 등)의 실제 구현 세부 사항을 처리하고 즉각적인 피드백을 적용하며 애자일하게 구축되었습니다.

## 🛠 기술 스택
- **Language**: Python 3.10+
- **GUI Framework**: PyQt5
- **System Analysis & Automation**: psutil, win32com (pywin32), os/subprocess, winreg

## 📂 폴더 구조 및 모듈 안내
```text
📦 AI_System_Utility
 ┣ 📂 gui/
 ┃ ┣ 📜 main_window.py       # 멀티 탭 및 레이아웃 메인 화면
 ┃ ┗ 📜 log_widget.py        # 동기/비동기 쓰레드-세이프 기반 실시간 시스템 로그
 ┣ 📂 skills/
 ┃ ┣ 📜 workspace_manager.py # 과목별 폴더 연동 및 VS Code / Colab 실행
 ┃ ┣ 📜 file_manager.py      # 과제 템플릿용 확장자 일괄 변환(오류 방어 로직 포함)
 ┃ ┣ 📜 app_lister.py        # 서브프로세스 및 레지스트리를 통한 필수 Dev Tool 감지
 ┃ ┣ 📜 process_monitor.py   # 상위 메모리 점유 프로세스 추출 및 킬러 컨트롤
 ┃ ┣ 📜 office_protector.py  # pywin32 COM 모듈을 이용한 로컬 오피스 자동 암호화
 ┃ ┗ 📜 ai_health_check.py   # 현재 시스템 상태를 분석한 후 피드백을 던지는 도달 과제
 ┣ 📂 utils/
 ┃ ┗ 📜 logger.py            # 글로벌 로그 인터셉트 및 파이프라이닝
 ┣ 📜 main.py                # 프로그램 시작 진입점 (Entry Point)
 ┗ 📜 requirements.txt       # 의존성 정리
```

## ✨ 핵심 파트 설명
1. **과제 파일 정리 (Assignment Organizer)**
   - 제출해야 할 수십 개의 소스 코드 파일을 지정한 포맷 속성으로 강제 병합 및 확장자 단일 변경을 안전하게 처리합니다.
2. **개발 도구 점검 (Dev Inventory)**
   - CS 전공자가 주로 다루는 Python, Git, JDK 등의 런타임 환경설정과 충돌 여부를 한눈에 점검합니다.
3. **AI 지능형 진단 엔진 (Health Check)**
   - 서버 작업 등 고부하 프로세스를 앞둔 시점에 하드웨어 리소스를 분석해, 어떤 애플리케이션을 꺼야 최적 상태가 되는지 AI가 사용자에게 맞춤 추천을 내립니다.

## 🚀 설치 및 실행 방법

1. 핵심 패키지 설치
```bash
pip install -r requirements.txt
```

2. 프로그램 구동 
```bash
python main.py
```
