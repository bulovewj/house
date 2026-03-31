import streamlit as st
import anthropic
from datetime import datetime
import json

# 페이지 설정
st.set_page_config(
    page_title="부산 부동산 전문가",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 스타일 설정
st.markdown("""
    <style>
    .main-header {
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .sub-header {
        color: #555;
        font-size: 1.1em;
        margin-bottom: 20px;
    }
    .info-box {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 4px solid #1f77b4;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 4px solid #ffc107;
    }
    </style>
""", unsafe_allow_html=True)

# 제목
st.markdown('<div class="main-header">🏠 부산 부동산 전문가 AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">실거래가 분석 & 구매 전략 상담</div>', unsafe_allow_html=True)

# 사이드바 설정
with st.sidebar:
    st.markdown("### ⚙️ API 설정")
    api_key = st.text_input("Claude API 키 입력", type="password", help="Anthropic API 키를 입력하세요")
    
    st.markdown("---")
    st.markdown("### 📋 기능 안내")
    st.info("""
    **주요 기능:**
    - 🔍 부산 지역 부동산 실거래가 조회
    - 🚀 급매/저가 매물 발견
    - 📊 가격 추세 분석
    - 💡 구매 계획 추천
    - 💬 전문가 상담
    """)
    
    st.markdown("---")
    st.markdown("### 🎯 사용 팁")
    st.markdown("""
    1. API 키를 먼저 입력하세요
    2. 원하는 지역과 조건을 명시해주세요
    3. 구체적인 질문일수록 더 정확한 조언을 받을 수 있습니다
    """)

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.real_estate_data = None

# 부동산 데이터 (실제 DB 또는 API로 대체 가능)
BUSAN_REAL_ESTATE_DATA = {
    "해운대구": {
        "apartment": [
            {"name": "센텀파크", "price": 7500, "size": 84, "floor": 25, "date": "2024-01-15"},
            {"name": "더샤르므", "price": 6200, "size": 74, "floor": 12, "date": "2024-01-10"},
            {"name": "블루시티", "price": 5800, "size": 59, "floor": 8, "date": "2023-12-28"},
            {"name": "센텀그린", "price": 7200, "size": 84, "floor": 18, "date": "2024-01-12"},
            {"name": "해운대 럭스", "price": 8100, "size": 101, "floor": 30, "date": "2024-01-08"},
        ],
        "villa": [
            {"name": "해운대빌라1", "price": 2500, "size": 35, "floor": 2, "date": "2024-01-14"},
            {"name": "센텀빌라", "price": 3100, "size": 40, "floor": 3, "date": "2024-01-11"},
        ],
        "officetel": [
            {"name": "센텀오피스텔", "price": 4200, "size": 45, "floor": 15, "date": "2024-01-09"},
            {"name": "해운대 오피텔", "price": 3800, "size": 40, "floor": 10, "date": "2024-01-07"},
        ]
    },
    "강서구": {
        "apartment": [
            {"name": "녹산신시가지", "price": 3500, "size": 84, "floor": 10, "date": "2024-01-13"},
            {"name": "신호국파크", "price": 4100, "size": 74, "floor": 7, "date": "2024-01-11"},
            {"name": "대사관저", "price": 3200, "size": 59, "floor": 5, "date": "2023-12-25"},
            {"name": "녹산동 대형평", "price": 3800, "size": 84, "floor": 12, "date": "2024-01-10"},
        ],
        "villa": [
            {"name": "강서빌라", "price": 1800, "size": 35, "floor": 2, "date": "2024-01-12"},
            {"name": "신호빌라", "price": 2200, "size": 38, "floor": 2, "date": "2024-01-09"},
        ],
    },
    "남구": {
        "apartment": [
            {"name": "수영아이파크", "price": 6800, "size": 84, "floor": 18, "date": "2024-01-14"},
            {"name": "우동꼬르소", "price": 5900, "size": 74, "floor": 14, "date": "2024-01-12"},
            {"name": "남구 명품", "price": 6200, "size": 84, "floor": 16, "date": "2024-01-10"},
        ],
        "villa": [
            {"name": "수영빌라", "price": 2800, "size": 36, "floor": 2, "date": "2024-01-11"},
        ],
    },
    "부산진구": {
        "apartment": [
            {"name": "부산진역파크", "price": 4900, "size": 84, "floor": 11, "date": "2024-01-13"},
            {"name": "중앙호텔렌시", "price": 5200, "size": 74, "floor": 9, "date": "2024-01-11"},
            {"name": "진구 우이홈", "price": 4500, "size": 59, "floor": 6, "date": "2024-01-09"},
        ],
        "officetel": [
            {"name": "부산진 오피텔", "price": 3200, "size": 35, "floor": 8, "date": "2024-01-10"},
        ],
    },
    "동래구": {
        "apartment": [
            {"name": "온천관광거리", "price": 4300, "size": 84, "floor": 8, "date": "2024-01-12"},
            {"name": "영광한신", "price": 3900, "size": 59, "floor": 6, "date": "2023-12-20"},
            {"name": "온천 명가", "price": 4100, "size": 74, "floor": 7, "date": "2024-01-08"},
        ],
        "villa": [
            {"name": "온천빌라", "price": 2000, "size": 33, "floor": 2, "date": "2024-01-10"},
        ],
    }
}

def crawl_busan_real_estate(district: str, property_type: str = "apartment") -> dict:
    """부산 지역 부동산 정보 조회"""
    
    data = BUSAN_REAL_ESTATE_DATA.get(district, {}).get(property_type, [])
    
    return {
        "district": district,
        "property_type": {"apartment": "아파트", "villa": "빌라/다세대", "officetel": "오피스텔"}[property_type],
        "listings": data,
        "count": len(data),
        "avg_price": sum([p["price"] for p in data]) / len(data) if data else 0,
        "crawl_date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

def analyze_market(data: dict) -> str:
    """시장 분석 리포트 생성"""
    if not data or not data.get("listings"):
        return "데이터 부족으로 분석이 불가능합니다."
    
    listings = data["listings"]
    prices = [p["price"] for p in listings]
    sizes = [p["size"] for p in listings]
    
    avg_price_per_size = data["avg_price"] / (sum(sizes) / len(sizes)) if sizes else 0
    
    analysis = f"""
**📊 {data['district']} - {data['property_type']} 시장 분석**

조회시간: {data['crawl_date']}  
매물 수: {data['count']}개

**💰 가격 현황**
- 평균 가격: {data['avg_price']:.0f}만원
- 최고가: {max(prices):.0f}만원
- 최저가: {min(prices):.0f}만원
- 가격대폭: {max(prices) - min(prices):.0f}만원
- 평당 가격: {avg_price_per_size:.1f}만원/㎡

**🏢 매물 특징**
- 평균 면적: {sum(sizes) / len(sizes):.1f}㎡
- 평균 층수: {sum([p['floor'] for p in listings]) / len(listings):.1f}층
"""
    
    return analysis

def find_good_deals(data: dict, threshold_percent: float = 15) -> list:
    """급매/저가 매물 발견"""
    if not data or not data.get("listings"):
        return []
    
    listings = data["listings"]
    avg_price = data["avg_price"]
    good_deals = []
    
    for listing in listings:
        discount = ((avg_price - listing["price"]) / avg_price) * 100
        if discount >= threshold_percent:
            good_deals.append({
                **listing,
                "discount": discount,
                "recommended": discount >= 20
            })
    
    return sorted(good_deals, key=lambda x: x["discount"], reverse=True)

def chat_with_expert(user_message: str, api_key: str, context: str = "") -> str:
    """Claude AI 전문가 상담"""
    
    if not api_key:
        return "⚠️ API 키를 먼저 입력해주세요."
    
    try:
        client = anthropic.Anthropic(api_key=api_key)
        
        system_prompt = """당신은 부산 지역 부동산 전문가입니다. 다음 역할을 수행합니다:

1. **실거래가 분석**: 부산 지역의 최신 실거래가 정보를 기반으로 시장 분석
2. **급매 발견**: 저가 또는 급매 매물을 식별하고 투자 기회 제시
3. **구매 전략**: 개인의 예산, 조건, 목표에 맞는 구매 계획 수립
4. **지역 정보**: 부산의 주요 지역(해운대, 강서, 남구, 부산진, 동래 등) 특성 설명
5. **세금/법률**: 부동산 취득세, 양도세 등 기본 세무 정보 제공

상담 시 항상:
- 구체적인 수치와 데이터로 설명
- 위험 요소도 함께 언급
- 최신 부산 부동산 시장 동향 반영
- 긍정적이고 전문적인 톤 유지
- 한국어로 정확하게 답변"""
        
        full_context = f"{context}\n\n사용자 질문: {user_message}" if context else user_message
        
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system=system_prompt,
            messages=[
                {"role": "user", "content": full_context}
            ]
        )
        
        return response.content[0].text
    
    except anthropic.APIError as e:
        return f"❌ API 오류: {str(e)}"
    except Exception as e:
        return f"❌ 오류 발생: {str(e)}"

# 메인 레이아웃
col1, col2 = st.columns([2, 1])

with col2:
    st.markdown("### 🔍 지역 검색")
    
    district = st.selectbox(
        "지역 선택",
        ["해운대구", "강서구", "남구", "부산진구", "동래구"],
        key="district_select"
    )
    
    property_type = st.radio(
        "매물 유형",
        ["apartment", "villa", "officetel"],
        format_func=lambda x: {"apartment": "아파트", "villa": "빌라/다세대", "officetel": "오피스텔"}[x],
        key="property_type"
    )
    
    if st.button("🔄 데이터 조회", use_container_width=True):
        with st.spinner("데이터 조회 중..."):
            st.session_state.real_estate_data = crawl_busan_real_estate(district, property_type)
        st.success("✅ 데이터 조회 완료!")

# 조회된 데이터 표시
if st.session_state.real_estate_data:
    with col1:
        st.markdown("### 📈 시장 분석")
        market_analysis = analyze_market(st.session_state.real_estate_data)
        st.markdown(market_analysis)
        
        # 급매 발견
        good_deals = find_good_deals(st.session_state.real_estate_data)
        if good_deals:
            st.markdown("### 🚀 급매/저가 매물")
            for deal in good_deals[:5]:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.markdown(f"""
                    **{deal['name']}**  
                    {deal['price']}만원 | {deal['size']}㎡ | {deal['floor']}층 | {deal['date']}
                    """)
                with col_b:
                    if deal['recommended']:
                        st.success(f"⭐ -{deal['discount']:.1f}%")
                    else:
                        st.warning(f"🔔 -{deal['discount']:.1f}%")
        
        # 매물 목록
        if st.session_state.real_estate_data["listings"]:
            st.markdown("### 📋 전체 매물")
            for listing in st.session_state.real_estate_data["listings"]:
                st.markdown(f"""
                **{listing['name']}** | {listing['price']}만원  
                면적: {listing['size']}㎡ | 층수: {listing['floor']}층 | 거래일: {listing['date']}
                """)

# 채팅 인터페이스
st.markdown("---")
st.markdown("### 💬 전문가 상담")

# 메시지 히스토리 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 사용자 입력
user_input = st.chat_input("부동산 관련 질문을 입력하세요...")

if user_input:
    # 사용자 메시지 추가
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    with st.chat_message("user"):
        st.write(user_input)
    
    # 컨텍스트 생성
    context_text = ""
    if st.session_state.real_estate_data:
        context_text = analyze_market(st.session_state.real_estate_data)
    
    # AI 응답 생성
    with st.spinner("AI 분석 중..."):
        response = chat_with_expert(user_input, api_key, context_text)
    
    # 어시스턴트 메시지 추가
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
    
    with st.chat_message("assistant"):
        st.write(response)

# 푸터
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; font-size: 0.9em;">
    <p>💡 본 서비스는 참고용이며, 실제 투자 결정은 전문가 상담 후 진행하시기 바랍니다.</p>
    <p>© 2024 부산 부동산 전문가 AI | Powered by Claude Haiku</p>
</div>
""", unsafe_allow_html=True)
