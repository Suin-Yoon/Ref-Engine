# engine/searcher.py
from ddgs import DDGS

def fetch_search_results(query, limit = 10):
    """ 사용자의 검색어를 받아 관련 있는 웹페이지 URL들을 리스트로 반환 """
    print(f"\n '{query}' 키워드로 검색 결과 수집 중")

    url_list = []
    exclude_list = [
        'dictionary', 'wikipedia', 'merriam-webster', 'cambridge', 
        'baidu.com', 'zhidao', 'reference', 'thefreedictionary',
        '.cn', 'wiktionary', 'glosbe'  # 중국 도메인 및 기타 사전류 추가
    ]
    try:
        # DDGS 객체를 사용하여 검색을 수행
        with DDGS() as ddgs:
            # text() 함수가 구글 검색과 같은 역할
            results = ddgs.text(query, region='kr-kr', max_results=100)
            
            for r in results:
                url = r['href'].lower()  # DuckDuckGo는 결과를 딕셔너리 형태로 반환하므로 처리 필요

                if any(ex in url for ex in exclude_list):   # 제외 키워드가 url에 포함된 경우 배제
                    continue

                url_list.append(r['href'])
                print(f"   > 발견: {r['href']}")

                if len(url_list) >= limit:
                    break
                
    except Exception as e:
        print(f"검색 도중 오류 발생: {e}")
    
    return url_list