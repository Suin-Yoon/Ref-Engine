# engine/ranker.py
from google.genai import Client
import os
import time
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("RANKER_MODEL_KEY")

if not API_KEY:
    print("경고: RANKER_MODEL_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")
else:
    client = Client(api_key=API_KEY)

"""
print("=== 사용 가능한 모델 목록 ===")
# 사용 가능한 모델 리스트 가져오기
for model in client.models.list():
    print(f"Model Name: {model.name}")
    print(f"Supported Methods: {model.supported_actions}")
    print("-" * 30)
"""

def calculate_backup_score(user_query, page_data, user_context=""):
    """
    AI를 사용할 수 없을 때, 규칙 기반으로 점수를 산출합니다.
    """
    score = 20  # 기본 점수 시작
    url = page_data.get('url', '').lower()
    title = page_data.get('title', '').lower()
    content = page_data.get('content', '').lower()

    # 1. 도메인 가중치 (개발자 친화적인 사이트 우선)
    trusted_domains = {
        'github.com': 40,      # 깃허브는 코드가 있을 확률이 매우 높음
        'stackoverflow.com': 35,
        'tistory.com': 40,     # 국내 기술 블로그
        'velog.io': 40,
        'medium.com': 25
    }

    for domain, bonus in trusted_domains.items():
        if domain in url:
            score += bonus
            break
    
    # 2. 키워드 매칭 (사용자 상황 및 쿼리 반영)
    # 쿼리와 상황에서 핵심 키워드 추출
    keywords = set(user_query.lower().split())
    if user_context:
        keywords.update(user_context.lower().split())

    match_count = 0
    for kw in keywords:
        if len(kw) < 2: continue # 너무 짧은 키워드 제외
        if kw in title: match_count += 5  # 제목에 있으면 중요
        if kw in url: match_count += 3    # URL에 과목번호(csed342) 등이 있는 경우
    score += match_count
    
    # 3. 코드 블록 가중치
    code_count = page_data.get('code_count', 0)
    score += (code_count * 8) # 코드 블록 하나당 8점 (최대 30점 제한)

    # 4. 노이즈 사이트 감점 (대학교 순위, 일반 홍보 사이트 등)
    noise_keywords = ['ranking', 'fees', 'admission', 'screw piles', 'location']
    if any(nk in title or nk in url for nk in noise_keywords):
        score -= 40

    return max(0, min(95, score)) # 백업 점수는 최대 95점까지만


def calculate_ai_score(user_query, page_data, user_context=""):
    """
    AI를 이용해 검색어와 문서의 기술적 연관성 및 실용성 점수를 산출합니다.
    """
    if not API_KEY:
        # 키가 없을 경우 코드 블록 수 기반으로 기본 점수 부여
        return 50 + (page_data.get('code_count', 0) * 5)
    
    try:
        time.sleep(5)   # RPM 제한을 위해 넉넉히 대기

        # AI에게 전달할 페르소나와 정교한 채점 기준
        context_instruction = f"The user's situation: {user_context}" if user_context else "The user is looking for general technical information."

        prompt = f"""
        You are an expert Senior Software Engineer. 
        Evaluate how helpful this webpage is for the user.

        [User's Goal]
        - Main Query (Search Keyword): {user_query}
        - Background Context: {context_instruction}

        [Webpage to Evaluate]
        - Title: {page_data['title']}
        - Code Blocks: {page_data.get('code_count', 0)}
        - Content: {page_data['content'][:1500]}

        [Scoring Rules]
        1. If the user is doing an assignment, give much higher scores to pages containing actual source code or implementation logic.
        2. Give low scores to generic university introduction pages or commercial sites.
        3. Prioritize technical depth and practicality for the given 'Background Context'.
        Be very strict. Give 100 points only if the page contains a complete and perfect solution for the given context. If it's just a partial guide, keep it in the 70-80 range.

        Return ONLY the numerical score (0-100).
        """

        response = client.models.generate_content(
            model="gemini-flash-latest", 
            contents=prompt
        )

        # 숫자만 추출
        score_text = "".join(filter(str.isdigit, response.text.strip()))

        if not score_text:
            return 0
        
        score = int(score_text)
        return max(0, min(100, score))

    except Exception as e:
        if "429" in str(e):
            print(f"    ! [Quota] 사용량 초과로 백업 점수를 계산합니다.")
        else:
            print(f"    ! AI Scoring Error: {e}")
        # 에러 시 기본적인 '코드 밀도 기반 점수' 반환
        return calculate_backup_score(user_query, page_data, user_context)