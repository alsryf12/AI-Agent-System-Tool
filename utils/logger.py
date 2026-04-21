import logging
import sys

# 다른 모듈에서 'from utils.logger import logger' 방식으로 간편히 쓸 수 있도록 전역 객체 생성
logger = logging.getLogger("AI_System_Utility")

def setup_logger(log_callback=None):
    """
    모든 모듈에서 출력하는 로그들을 수집하고, 
    터미널 및 GUI 로그창(log_widget)으로 전달하는 설정
    """
    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s', datefmt='%H:%M:%S')
    
    # 중복 핸들러 방지
    if logger.hasHandlers():
        logger.handlers.clear()
        
    # 기본 콘솔 출력
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # GUI 콜백이 있으면 GUI 연결 핸들러 추가
    if log_callback:
        class GuiHandler(logging.Handler):
            def emit(self, record):
                msg = self.format(record)
                log_callback(msg)
                
        gui_handler = GuiHandler()
        gui_handler.setFormatter(formatter)
        logger.addHandler(gui_handler)
        
    return logger
