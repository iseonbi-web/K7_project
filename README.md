# OPENDART API 프로젝트

전자공시 OPENDART API를 사용하여 기업 정보를 조회하는 프로젝트입니다.

## 설정 방법

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정

1. `.env.example` 파일을 참고하여 `.env` 파일을 생성합니다:
   ```bash
   cp .env.example .env
   ```

2. `.env` 파일을 열고 실제 OPENDART API 키를 입력합니다:
   ```
   OPENDART_API_KEY=실제_API_키를_여기에_입력
   OPENDART_BASE_URL=https://opendart.fss.or.kr/api
   ```

### 3. OPENDART API 키 발급 방법

1. [OPENDART 홈페이지](https://opendart.fss.or.kr/) 접속
2. 회원가입 후 로그인
3. API 신청 메뉴에서 API 키 발급 신청
4. 승인 후 발급받은 API 키를 `.env` 파일에 입력

## 사용 방법

### 기본 사용법

```python
from opendart_client import OpenDartClient

# 클라이언트 생성
client = OpenDartClient()

# 회사 정보 조회 (예: 삼성전자)
corp_info = client.get_company_info("00126380")
print(corp_info)

# 재무제표 조회
financial_data = client.get_financial_statement("00126380", "2023")
print(financial_data)
```

### 주요 메서드

- `get_corp_code(corp_name)`: 기업명으로 고유번호 조회
- `get_company_info(corp_code)`: 회사 개요 조회  
- `get_financial_statement(corp_code, bsns_year, reprt_code)`: 재무제표 조회

### 보고서 코드

- `11011`: 사업보고서
- `11012`: 반기보고서  
- `11013`: 1분기보고서
- `11014`: 3분기보고서

## 파일 구조

```
├── .env                 # 환경 변수 파일 (실제 API 키 포함)
├── .env.example        # 환경 변수 예시 파일
├── .gitignore          # Git 무시 파일 목록
├── config.py           # 환경 설정 관리 모듈
├── opendart_client.py  # OPENDART API 클라이언트
├── requirements.txt    # Python 의존성 목록
└── README.md          # 프로젝트 설명서
```

## 보안 주의사항

- `.env` 파일은 절대 Git에 커밋하지 마세요
- API 키는 외부에 노출되지 않도록 주의하세요
- `.gitignore`에 `.env` 파일이 포함되어 있는지 확인하세요

## 오류 해결

### API 키 관련 오류
```
ValueError: OPENDART_API_KEY가 설정되지 않았습니다.
```
→ `.env` 파일에 올바른 API 키가 설정되어 있는지 확인하세요.

### 네트워크 오류
```
API 요청 중 오류 발생: ...
```
→ 인터넷 연결 상태와 API 서버 상태를 확인하세요.

## 참고 자료

- [OPENDART API 공식 문서](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019018)
- [전자공시시스템](https://dart.fss.or.kr/)

