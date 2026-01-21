# engine/scraper.py
import requests
from bs4 import BeautifulSoup

def scrape_content(url):
    """
    URL에 접속하여 페이지의 제목과 본문 텍스트를 정제하여 추출.
    PDF는 메타데이터만 추출하여 효율화.
    """
    try:
        # 접속 차단을 막기 위해 브라우저인 척 하는 헤더 설정
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        is_pdf = url.lower().endswith('.pdf')

        # 웹페이지 가져오기 (timeout 20초 - 무한 대기 방지)
        response = requests.get(url, headers = headers, timeout = 20)
        response.encoding = response.apparent_encoding  # 한글 깨짐 방지

        if response.status_code != 200:
            return None
        
        if is_pdf or 'application/pdf' in response.headers.get('Content-Type', ''):
            filename = url.split('/')[-1] or "Document.pdf"
            return {
                "title": f"[PDF] {filename}",
                "content": "이 파일은 PDF 문서입니다. 본문 분석을 생략하고 URL을 제공합니다.",
                "url": url,
                "code_count": 0  # PDF는 코드를 세지 않지만, 신뢰도 점수는 나중에 Ranker가 줍니다.
            }

        # HTML Parsing
        soup = BeautifulSoup(response.text, 'html.parser')

        # 분석에 방해되는 불필요한 태그 제거
        for trash in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            trash.decompose()
        
        # article 본문만 targeting (없으면 전체)
        body = soup.find('article') or soup.find('main') or soup

        code_blocks = body.find_all(['pre', 'code'])
        code_count = len(code_blocks)

        # 제목 추출 및 본문 텍스트 정리
        title = soup.title.string.strip() if soup.title and soup.title.string else ""
        if not title or title.lower() == "no title":
            # 제목이 없으면 URL의 마지막 조각을 제목으로 사용
            title = url.split('/')[-1] if url.split('/')[-1] else "Unknown Page"
        lines = (line.strip() for line in body.get_text().splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        content = '\n'.join(chunk for chunk in chunks if chunk)

        return {
            "title": title,
            "content": content,
            "url": url,
            "code_count": code_count
        }

    except Exception as e:
        print(f"   ! 스크래핑 실패 ({url}): {e}")
        return None
