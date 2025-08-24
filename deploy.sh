#!/bin/bash

# 🚀 재무제표 시각화 서비스 배포 스크립트

echo "🚀 재무제표 시각화 서비스 배포를 시작합니다..."

# 1. Git 상태 확인
echo "📋 Git 상태 확인 중..."
if [ -n "$(git status --porcelain)" ]; then
    echo "⚠️  커밋되지 않은 변경사항이 있습니다."
    echo "변경사항을 커밋한 후 다시 시도해주세요."
    exit 1
fi

# 2. 필수 파일 확인
echo "📁 필수 파일 확인 중..."
required_files=("requirements.txt" "app.py" "config.py")
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ 필수 파일이 없습니다: $file"
        exit 1
    fi
done

# 3. 환경 변수 파일 확인
echo "🔑 환경 변수 파일 확인 중..."
if [ ! -f ".env" ] && [ ! -f "config.env" ]; then
    echo "⚠️  .env 또는 config.env 파일이 없습니다."
    echo "API 키를 설정해주세요."
fi

# 4. 배포 방법 선택
echo ""
echo "🌐 배포 방법을 선택해주세요:"
echo "1) Render (무료, 추천)"
echo "2) Railway (무료)"
echo "3) Heroku (유료)"
echo "4) 로컬 테스트"
read -p "선택 (1-4): " choice

case $choice in
    1)
        echo "🎯 Render 배포를 선택했습니다."
        echo "1. https://render.com 접속"
        echo "2. GitHub 계정으로 로그인"
        echo "3. 'New +' → 'Web Service' 클릭"
        echo "4. 저장소 연결 후 배포"
        ;;
    2)
        echo "🎯 Railway 배포를 선택했습니다."
        echo "1. https://railway.app 접속"
        echo "2. GitHub 계정으로 로그인"
        echo "3. 'New Project' → 'Deploy from GitHub repo'"
        echo "4. 저장소 선택 후 배포"
        ;;
    3)
        echo "🎯 Heroku 배포를 선택했습니다."
        echo "Heroku CLI가 설치되어 있는지 확인해주세요."
        echo "설치 명령어: winget install --id=Heroku.HerokuCLI"
        ;;
    4)
        echo "🎯 로컬 테스트를 선택했습니다."
        echo "로컬에서 서비스를 실행합니다..."
        python app.py
        ;;
    *)
        echo "❌ 잘못된 선택입니다."
        exit 1
        ;;
esac

echo ""
echo "✅ 배포 준비가 완료되었습니다!"
echo "📖 자세한 배포 방법은 DEPLOYMENT_GUIDE.md를 참조하세요."
echo ""
echo "🚨 주의사항:"
echo "- API 키가 코드에 하드코딩되지 않았는지 확인"
echo "- 환경 변수로 API 키 관리"
echo "- .env 파일이 .gitignore에 포함되어 있는지 확인"
