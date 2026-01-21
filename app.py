from flask import Flask, render_template, request
from engine.searcher import fetch_search_results
from engine.scraper import scrape_content
from engine.ranker import calculate_ai_score
from engine.ranker import calculate_backup_score

app = Flask(__name__)

@app.route('/')
def index():
    # 주소창에 아무것도 안 쳤을 때 templates/index.html을 보여줌
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    query = request.form.get('query')
    context = request.form.get('context')

    # [엔진 가동 시작]
    # 검색 결과 가져오기 (예: 상위 5개)
    urls = fetch_search_results(query, limit=10)

    ai_results = []    # AI 분석 결과 (상위 2개)
    basic_results = [] # 일반 검색 결과 (나머지)

    results = []
    for i, url in enumerate(urls):
        data = scrape_content(url)
        if not data: continue
        
        if i < 2:  # 0, 1번 결과는 AI가 분석
            print(f"   > [{i+1}] AI 정밀 분석 중...")
            score = calculate_ai_score(query, data, context)
            data['score'] = score
            ai_results.append(data)
        else:      # 나머지는 이미 만들어둔 백업 엔진 사용
            print(f"   > [{i+1}] 백업 엔진으로 점수 계산 중...")
            score = calculate_backup_score(query, data, context) # 여기!
            data['score'] = score
            basic_results.append(data)

    ai_results.sort(key=lambda x: x['score'], reverse=True)

    # 결과를 담아서 results.html로 이동
    return render_template('results.html', query=query, context=context, ai_results=ai_results, basic_results=basic_results)

if __name__ == '__main__':
    app.run(debug=True)