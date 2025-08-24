"""
OPENDART API 설정을 관리하는 모듈
.env 파일에서 환경 변수를 로드합니다.
"""

import os
from dotenv import load_dotenv

# config.env 파일 로드 (없으면 .env 파일 로드)
if os.path.exists('config.env'):
    load_dotenv('config.env')
    print("config.env 파일을 로드했습니다.")
else:
    load_dotenv()
    print(".env 파일을 로드했습니다.")

class Config:
    """환경 설정 클래스"""
    
    # OPENDART API 설정
    OPENDART_API_KEY = os.getenv('OPENDART_API_KEY')
    OPENDART_BASE_URL = os.getenv('OPENDART_BASE_URL', 'https://opendart.fss.or.kr/api')
    
    # Gemini API 설정
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    @classmethod
    def validate(cls):
        """필수 환경 변수 검증"""
        if not cls.OPENDART_API_KEY:
            raise ValueError("OPENDART_API_KEY가 설정되지 않았습니다. .env 파일을 확인해주세요.")
        
        if cls.OPENDART_API_KEY == "여기에_실제_API_키를_입력하세요":
            raise ValueError("실제 OPENDART API 키를 .env 파일에 입력해주세요.")
        
        if not cls.GEMINI_API_KEY:
            print("⚠️ GEMINI_API_KEY가 설정되지 않았습니다. AI 분석 기능이 제한될 수 있습니다.")
    
    @classmethod
    def get_api_key(cls):
        """API 키 반환"""
        cls.validate()
        return cls.OPENDART_API_KEY
    
    @classmethod
    def get_gemini_api_key(cls):
        """Gemini API 키 반환"""
        return cls.GEMINI_API_KEY
    
    @classmethod
    def get_base_url(cls):
        """기본 URL 반환"""
        return cls.OPENDART_BASE_URL

# 설정 인스턴스
config = Config()
