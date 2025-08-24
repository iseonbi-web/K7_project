# 🚀 재무제표 시각화 서비스 배포 가이드

## 📋 배포 전 체크리스트

### 1. 필수 파일 확인 ✅
- [ ] `requirements.txt` - Python 패키지 의존성
- [ ] `render.yaml` - Render 배포 설정
- [ ] `Procfile` - Heroku 배포 설정
- [ ] `runtime.txt` - Python 버전 명시
- [ ] `.env` 또는 `config.env` - API 키 설정

### 2. API 키 준비 ✅
- [ ] OPENDART API 키
- [ ] Gemini API 키 (선택사항)

## 🌐 배포 방법

### **방법 1: Render (무료, 추천)**

#### 1단계: Render 계정 생성
1. [Render.com](https://render.com) 접속
2. GitHub 계정으로 로그인

#### 2단계: 새 서비스 생성
1. "New +" → "Web Service" 클릭
2. GitHub 저장소 연결
3. 저장소 선택: `K7_project`

#### 3단계: 서비스 설정
```
Name: financial-visualization
Environment: Python
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
```

#### 4단계: 환경 변수 설정
```
OPENDART_API_KEY = your_opendart_api_key
GEMINI_API_KEY = your_gemini_api_key
```

#### 5단계: 배포
- "Create Web Service" 클릭
- 자동으로 빌드 및 배포 시작

### **방법 2: Railway (무료)**

#### 1단계: Railway 계정 생성
1. [Railway.app](https://railway.app) 접속
2. GitHub 계정으로 로그인

#### 2단계: 프로젝트 생성
1. "New Project" → "Deploy from GitHub repo"
2. 저장소 선택

#### 3단계: 환경 변수 설정
```
OPENDART_API_KEY = your_opendart_api_key
GEMINI_API_KEY = your_gemini_api_key
```

### **방법 3: Heroku (유료)**

#### 1단계: Heroku CLI 설치
```bash
# Windows
winget install --id=Heroku.HerokuCLI

# macOS
brew tap heroku/brew && brew install heroku
```

#### 2단계: Heroku 계정 생성 및 로그인
```bash
heroku login
```

#### 3단계: 앱 생성
```bash
heroku create your-app-name
```

#### 4단계: 환경 변수 설정
```bash
heroku config:set OPENDART_API_KEY=your_opendart_api_key
heroku config:set GEMINI_API_KEY=your_gemini_api_key
```

#### 5단계: 배포
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

## 🔧 배포 후 설정

### 1. 도메인 확인
- 배포 완료 후 제공되는 URL 확인
- 예: `https://financial-visualization.onrender.com`

### 2. SSL 인증서 확인
- HTTPS 연결이 정상적으로 작동하는지 확인

### 3. API 키 보안 확인
- 환경 변수가 올바르게 설정되었는지 확인
- API 키가 코드에 하드코딩되지 않았는지 확인

## 🚨 주의사항

### 1. API 키 보안
- 절대 코드에 API 키를 직접 입력하지 마세요
- 환경 변수로 관리하세요
- GitHub에 API 키가 노출되지 않도록 주의하세요

### 2. 무료 플랜 제한
- **Render**: 15분 비활성 시 슬립모드
- **Railway**: 월간 크레딧 제한
- **Heroku**: 무료 플랜 종료

### 3. 데이터베이스
- 현재 SQLite 사용 중 (로컬 파일)
- 배포 시에는 PostgreSQL 등 클라우드 DB 고려

## 💡 최적화 팁

### 1. 성능 향상
- 정적 파일 캐싱 설정
- 이미지 압축
- CDN 사용 고려

### 2. 모니터링
- 로그 모니터링 설정
- 에러 알림 설정
- 성능 메트릭 추적

### 3. 백업
- 정기적인 데이터 백업
- 코드 버전 관리
- 환경 설정 백업

## 🆘 문제 해결

### 1. 빌드 실패
- `requirements.txt` 의존성 확인
- Python 버전 호환성 확인
- 로그 확인

### 2. 런타임 에러
- 환경 변수 설정 확인
- API 키 유효성 확인
- 로그 확인

### 3. 성능 이슈
- 데이터베이스 쿼리 최적화
- 캐싱 전략 수립
- 리소스 사용량 모니터링

## 📞 지원

문제가 발생하면:
1. 배포 플랫폼의 로그 확인
2. GitHub Issues에 문제 보고
3. 공식 문서 참조

---

**🎉 배포 완료 후 서비스 URL을 공유해주세요!**
