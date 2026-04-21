import os
import subprocess
import sys

def check_pyinstaller():
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller가 설치되어 있지 않습니다. 설치를 진행합니다...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("설치 완료!")

def build_exe():
    check_pyinstaller()
    
    import PyInstaller.__main__
    
    print("🚀 단일 실행 파일(.exe) 빌드를 시작합니다... (이 작업은 1~3분 정도 소요될 수 있습니다)")
    
    # PyInstaller 파라미터 세팅
    PyInstaller.__main__.run([
        'main.py',                           # 빌드 진입점 파일
        '--name=AI_Workspace_Manager',       # 생성될 exe 파일 이름
        '--onefile',                         # 하나의 단일 .exe 파일로 압축
        '--noconsole',                       # 백그라운드 콘솔(검은 창) 표시 안함 설정
        '--clean',                           # 빌드 전 임시 데이터 초기화
        # 필요한 하위 폴더들을 포함시키는 모듈 인식 플래그 (일반적으로 main.py 임포트 트리를 자동 추적하지만 명시 가능)
        '--hidden-import=gui',
        '--hidden-import=skills',
        '--hidden-import=utils',
    ])
    
    print("\n✅ 빌드가 모두 완료되었습니다!")
    print("👉 현재 폴더 안에 생성된 'dist' 폴더를 열어보시면 'AI_Workspace_Manager.exe' 단일 실행 파일이 있습니다.")

if __name__ == '__main__':
    build_exe()
