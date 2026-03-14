import os
import json
import requests
import time
import random
import sys
import io

# 윈도우 터미널 유니코드(UTF-8) 지원 강제 활성화
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')

# 부모 디렉토리를 PYTHONPATH에 추가
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from google import genai
from google.genai import types
from execution.cloudinary_exporter import upload_and_optimize_image
from dotenv import load_dotenv

# ==========================================
# 🛡️ [사령관님 전용] V26.1 Antigravity 무중단 마스터 엔진
# ==========================================
load_dotenv(dotenv_path=os.path.join(parent_dir, ".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MAKE_URL = os.getenv("MAKE_TELEGRAM_WEBHOOK_URL")

# 이미지 엔진 초기화
client = genai.Client(api_key=GEMINI_API_KEY, http_options={'api_version': 'v1beta'})

def post_to_threads(text, image_url=None, access_token=None, reply_to_id=None):
    """
    [최종 타격 모듈] 스레드 API를 통한 실전 자동 업로드 (본문 & 댓글 지원)
    """
    if not access_token:
        print("❌ [에러] 스레드 액세스 토큰이 없습니다.")
        return False

    # 500자 제한 가드레일 (UTF-16 기준, 보수적 절단)
    safe_text = text[:490] + "..." if len(text) > 490 else text

    create_url = "https://graph.threads.net/v1.0/me/threads"
    payload = {
        "text": safe_text,
        "access_token": access_token
    }
    
    if reply_to_id:
        payload["reply_to_id"] = reply_to_id
        payload["media_type"] = "TEXT" # 댓글은 텍스트 위주
    elif image_url:
        payload["media_type"] = "IMAGE"
        payload["image_url"] = image_url
    else:
        payload["media_type"] = "TEXT"
        
    try:
        res = requests.post(create_url, data=payload).json()
        creation_id = res.get("id")
        if not creation_id:
            print(f"❌ [에러] 컨테이너 생성 실패: {res}")
            return False
        
        # 메타 서버 처리 대기
        time.sleep(3)
        
        publish_url = "https://graph.threads.net/v1.0/me/threads_publish"
        pub_res = requests.post(publish_url, data={"creation_id": creation_id, "access_token": access_token}).json()
        if "id" in pub_res:
            print(f"🎯 [명중] 포스팅 완료! ID: {pub_res['id']}")
            return pub_res['id']
    except Exception as e:
        print(f"❌ [에러] API 통신 실패: {e}")
    return False

def generate_visual_v26_1(prompt, track_type="국내_핫플"):
    """[High-End Visual Engine] 15+ Category Mapping"""
    THEME_FALLBACKS = {
        "맛집": "https://images.pexels.com/photos/1031244/pexels-photo-1031244.jpeg",
        "순례": "https://images.pexels.com/photos/1739748/pexels-photo-1739748.jpeg",
        "카페": "https://images.pexels.com/photos/302899/pexels-photo-302899.jpeg",
        "야경": "https://images.pexels.com/photos/1632790/pexels-photo-1632790.jpeg",
        "펫": "https://images.pexels.com/photos/1108099/pexels-photo-1108099.jpeg",
        "트래블": "https://images.pexels.com/photos/2362433/pexels-photo-2362433.jpeg",
        "럭셔리": "https://images.pexels.com/photos/1643383/pexels-photo-1643383.jpeg",
        "호텔": "https://images.pexels.com/photos/258154/pexels-photo-258154.jpeg"
    }
    selected_url = THEME_FALLBACKS.get("명소", "https://images.pexels.com/photos/1008155/pexels-photo-1008155.jpeg")
    track_str = str(track_type).lower()
    for key, val in THEME_FALLBACKS.items():
        if key in track_str or key in prompt.lower():
            selected_url = val
            break
    try:
        res = requests.get(selected_url, timeout=10)
        if res.status_code == 200:
            temp_path = os.path.join(os.getcwd(), f"v26_1_asset_{int(time.time())}.jpg")
            with open(temp_path, "wb") as f: f.write(res.content)
            return temp_path
    except: pass
    return None

def orchestrate_kim_v26_1(title, link):
    print(f"🧠 [V26.1] Antigravity 엔진 시동: {title}")
    directive_path = os.path.join(os.path.dirname(__file__), "KIM_DIRECTIVE.md")
    with open(directive_path, "r", encoding="utf-8") as f:
        directive = f.read()
    prompt = f"{directive}\n\n[Data]\nTitle: {title}\nLink: {link}\n\n(주의: 본문 길이는 공백 포함 400자 이내로 엄격히 제한하라)"
    
    content = None
    # 🎯 가용 모델 로테이션 (사령관님 하달 최신 라인업 반영)
    models_to_try = [
        'gemini-3.1-pro-high', 
        'gemini-3.1-pro-low',
        'gemini-3-flash',
        'gemini-2.0-flash',
        'gemini-1.5-flash'
    ]
    for model_name in models_to_try:
        try:
            print(f"🧠 [V26.1] {model_name} 모델 시도 중...")
            res = client.models.generate_content(model=model_name, contents=prompt, config=types.GenerateContentConfig(response_mime_type='application/json'))
            content = json.loads(res.text)
            break
        except: continue
    
    if not content: raise Exception("All Gemini models exhausted.")
    local_img = generate_visual_v26_1(content.get('visual_prompt', title), track_type=content.get('track_type', ''))
    cdn_url = upload_and_optimize_image(local_img) if local_img else None
    return content, cdn_url

def humanize_delay():
    delay = random.randint(350, 400)
    print(f"🕒 [Shadowban Defense] {delay}초 동안 인간처럼 행동하는 중...")
    time.sleep(delay)

def fire_mission_v26_1(title, link, profile="KINSIGHT"):
    """[V26.1 Final Strike] Multi-Step Shooting Archive"""
    try:
        token_var = f"THREADS_{profile.upper()}_ACCESS_TOKEN"
        token = os.getenv(token_var)
        if not token:
            print(f"❌ [에러] {token_var} 토큰을 찾을 수 없습니다.")
            return

        content, cdn_url = orchestrate_kim_v26_1(title, link)
        
        # 1. 본문 사격
        post_id = post_to_threads(content['threads_body'], cdn_url, token)
        if not post_id: return
        
        # 지연 (인간화 1)
        humanize_delay()
        
        # 2. 첫 댓글 (수익화) 사격
        comment_id = post_to_threads(content['first_comment'], access_token=token, reply_to_id=post_id)
        
        # 지연 (인간화 2)
        humanize_delay()
        
        # 3. 심층 답글 (인게이지먼트) 사격
        for reply in content.get('deep_replies', []):
            post_to_threads(reply, access_token=token, reply_to_id=post_id)
            humanize_delay()
            
        report_msg = f"✅ [Antigravity V26.1 육군/해군 통합 성공]\n\n📌 프로필: {profile}\n🧠 {content['thought_process']}\n📝 본문: {content['threads_body'][:50]}...\n💰 수익링크: {content['first_comment'][:30]}...\n📸 {cdn_url}"
        requests.post(MAKE_URL, json={"text": report_msg, "image_url": cdn_url})
        print(f"✅ MISSION COMPLETE: {title}")
        
    except Exception as e:
        print(f"🚨 MISSION ABORTED: {e}")
        requests.post(MAKE_URL, json={"text": f"❌ [긴급] V26.1 에러: {e}"})

if __name__ == "__main__":
    fire_mission_v26_1("강원도 속초에서만 맛보는 '웨이팅 지옥' 맛집 TOP 3", "https://im.newspic.kr/D7tev39p")