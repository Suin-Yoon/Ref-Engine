# main.py
from engine.searcher import fetch_search_results
from engine.scraper import scrape_content
from engine.ranker import calculate_ai_score

def main() :
    print("=== Search Reference Engine ===")

    user_query = input("검색할 내용을 입력하세요. : ")
    user_context = input("추가적인 상황이나 목표를 알려주세요 (엔터 시 건너뜀): ")

    # 1. URL 수집 (Searcher)
    raw_urls = fetch_search_results(user_query, limit = 10)
    raw_urls += fetch_search_results(f"{user_query} tistory", limit=5)
    raw_urls += fetch_search_results(f"{user_query} velog", limit=5)

    if not raw_urls:
        print("검색 결과가 없습니다.")
        return
    
    # URL 정규화 및 중복 제거
    seen_urls = set()
    unique_urls = []
    for url in raw_urls:
        # 끝의 /를 제거하고 소문자로 통일하여 중복 체크
        clean_url = url.rstrip('/').lower()
        if clean_url not in seen_urls:
            unique_urls.append(url)
            seen_urls.add(clean_url)

    # 2. 본문 긁어오기 (Scraper)
    all_pages_data = []
    print("\n 각 페이지의 내용을 분석하는 중...")
    for url in unique_urls:
        data = scrape_content(url)
        if data:
            score = calculate_ai_score(user_query, data, user_context)
            data['score'] = score
            all_pages_data.append(data)
            print(f"   [완료] {score:3d}점 | {data['title'][:30]}...")

    # 3. 점수 기준 내림차순 정렬 및 출력
    all_pages_data.sort(key = lambda x: x['score'], reverse=True)

    print("\n" + "="*60)
    print(f"'{user_query}' 검색어 관련 AI 추천 실용성 높은 사이트")
    print("="*60)

    for i, page in enumerate(all_pages_data, 1):
        print(f"{i}위. [{page['score']}점] {page['title']}")
        print(f"   - URL: {page['url']}")
        # 미리보기를 150자 정도로 깔끔하게 출력
        summary = page['content'][:150].replace('\n', ' ')
        print(f"   - 요약: {summary}...")
        print("-" * 60)

if __name__ == "__main__":
    main()