# 🔍 Ref-Engine: AI-Powered Reference Searcher

사용자의 상황(Context)을 이해하고 최적의 기술 레퍼런스를 찾아주는 지능형 검색 엔진입니다.

## 1. 주요 기능

- Hybrid Ranking System: 
  - 상위 검색 결과(Top 2)는 Google Gemini API를 사용하여 본문 내용을 정밀 분석하고 사용자 맥락과의 일치도를 점수로 환산합니다.
  - 나머지 결과는 자체 개발한 백업 엔진(도메인 가중치, 키워드 매칭, 코드 블록 수 기반)을 통해 빠르게 점수를 매깁니다.
  - API 사용량 제한 문제로 limit를 작게 설정한 상태이므로, API 사용량이 확보될 경우 값을 조절하여 전부 AI를 사용한 점수 계산으로 하여도 무관합니다.
- Context-Aware Scoring: 사용자가 입력한 배경 상황(예: "Pintos 프로젝트 수행 중")을 분석에 반영하여 실질적인 구현 코드가 담긴 사이트를 우선순위에 둡니다.
- Modern & Responsive UI: AI 분석 대기 시간을 시각화한 로딩 UX와 점수별 색상 배지 시스템을 제공합니다.

## 2. Tech Stack

- Backend: Python, Flask
- AI Engine: Google Gemini API (Flash Model)
- Scraping: BeautifulSoup4, Requests
- Frontend: HTML5, CSS3

## 3. 시작하기

### (1) 환경 설정
프로젝트 루트 폴더에 .env 파일을 생성하고 아래 내용을 입력하세요.
RANKER_MODEL_KEY=본인의_Gemini_API_key

### (2) 라이브러리 설치
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

### (3) 실행
python app.py

## 4. 프로젝트 구조

- app.py: Flask 서버 및 메인 컨트롤 로직
- engine/ranker.py: AI 및 백업 스코어링 로직
- engine/scraper.py: 웹페이지 콘텐츠 추출 로직
- templates/index.html: 메인 검색 화면 (Modern UI)
- templates/results.html: 분석 결과 표시 화면