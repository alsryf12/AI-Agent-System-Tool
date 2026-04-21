import platform

def get_os_info():
    """운영체제 기본 정보를 반환합니다. (추후 로깅 및 분석에서 공통 활용 가능)"""
    return f"{platform.system()} {platform.release()} ({platform.architecture()[0]})"
