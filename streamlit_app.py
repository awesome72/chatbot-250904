import openai
import streamlit as st
from openai import OpenAI
import os
import pandas as pd
import pydeck as pdk
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

# 페이지 설정
st.set_page_config(
    page_title="LUXE VOYAGE AI | 프리미엄 여행 어드바이저",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "### 🚀 LUXE VOYAGE AI\n프리미엄 AI 여행 어시스턴트"
    }
)

# 커스텀 CSS 스타일
st.markdown("""
<style>
    /* 메인 컨테이너 스타일 */
    .main {
        padding: 2rem 1rem;
    }
    
    /* 제목 스타일 */
    .main-title {
        text-align: center;
        color: #2E86AB;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    /* 채팅 컨테이너 */
    .chat-container {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        border-radius: 15px;
        padding: 20px;
        margin: 20px 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        max-height: 500px;
        overflow-y: auto;
    }
    
    /* 맵 컨테이너 */
    .map-container {
        margin: 20px 0;
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    /* 사용자 메시지 스타일 */
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 5px 18px;
        margin: 8px 0 8px 20%;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        animation: slideInRight 0.3s ease-out;
    }
    
    /* 봇 메시지 스타일 */
    .bot-message {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 18px 5px;
        margin: 8px 20% 8px 0;
        box-shadow: 0 4px 15px rgba(240, 147, 251, 0.3);
        animation: slideInLeft 0.3s ease-out;
    }
    
    /* 애니메이션 */
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideInLeft {
        from { transform: translateX(-100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    /* 사이드바 스타일 */
    .css-1d391kg {
        background: linear-gradient(180deg, #2E86AB 0%, #A23B72 100%);
    }
    
    /* 입력 필드 스타일 */
    .stTextInput > div > div > input {
        border-radius: 25px;
        border: 2px solid #e0e0e0;
        padding: 12px 20px;
        font-size: 16px;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 10px rgba(102, 126, 234, 0.3);
    }
    
    /* 버튼 스타일 */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 12px 30px;
        font-size: 16px;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* 경고 메시지 스타일 */
    .stAlert {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# 헤더
st.markdown("""
<div style="background: linear-gradient(135deg, #1a2980 0%, #26d0ce 100%); padding: 3rem 1rem; margin: -1.5rem -1rem 2rem -1rem; position: relative; overflow: hidden;">
    <div style="position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiPjxkZWZzPjxwYXR0ZXJuIGlkPSJwY0iIHdpZHRoPSI0MCIgaGVpZ2h0PSI0MCIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSIgcGF0dGVyblRyYW5zZm9ybT0icm90YXRlKDQ1KSI+PHJlY3Qgd2lkdGg9IjIwIiBoZWlnaHQ9IjIwIiBmaWxsPSJyZ2JhKDI1NSwyNTUsMjU1LDAuMDUpIi8+PC9wYXR0ZXJuPjwvZGVmcz48cmVjdCBmaWxsPSJ1cmwoI3BjKSIgaGVpZ2h0PSIxMDAlIiB3aWR0aD0iMTAwJSIvPjwvc3ZnPg=='); opacity: 0.3;"></div>
    <h1 style="font-family: 'Playfair Display', serif; text-align: center; color: white; font-size: 3rem; font-weight: 700; margin: 0; position: relative; text-shadow: 2px 2px 4px rgba(0,0,0,0.2); letter-spacing: 1px;">LUXE VOYAGE AI</h1>
    <p style="text-align: center; color: rgba(255,255,255,0.9); font-size: 1.2rem; margin: 0.5rem 0 0; position: relative; font-weight: 300;">당신만을 위한 프리미엄 여행 어드바이저</p>
</div>
""", unsafe_allow_html=True)

# 사이드바 설정
with st.sidebar:
    st.markdown("""
    <div style="padding: 1rem;">
        <h2 style="color: #2d3436; font-family: 'Playfair Display', serif; font-weight: 700; margin-bottom: 1.5rem; font-size: 1.5rem;">
            <span style="color: #4a6cf7;">LUXE</span> VOYAGE
        </h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    with st.expander("🔑 API 설정", expanded=True):
        openai_api_key = st.text_input(
            "OpenAI API 키",
            type="password",
            help="OpenAI API 키를 입력하시면 프리미엄 AI 서비스를 이용하실 수 있습니다.",
            placeholder="sk-..."
        )
    
    st.markdown("---")
    
    with st.expander("💎 프리미엄 기능", expanded=True):
        st.markdown("""
        <div style="color: #2d3436;">
            <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                <span style="background: #4a6cf7; color: white; width: 24px; height: 24px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; margin-right: 10px;">✓</span>
                <span>AI 여행 일정 플래너</span>
            </div>
            <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                <span style="background: #4a6cf7; color: white; width: 24px; height: 24px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; margin-right: 10px;">✓</span>
                <span>맞춤형 여행지 추천</span>
            </div>
            <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                <span style="background: #4a6cf7; color: white; width: 24px; height: 24px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; margin-right: 10px;">✓</span>
                <span>실시간 날씨 정보</span>
            </div>
            <div style="display: flex; align-items: center;">
                <span style="background: #4a6cf7; color: white; width: 24px; height: 24px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; margin-right: 10px;">✓</span>
                <span>24/7 AI 어시스턴트</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0; color: #7f8c8d; font-size: 0.85rem;">
        <p>© 2023 LUXE VOYAGE AI</p>
        <p style="margin-top: 0.5rem;">Premium Travel Experience</p>
    </div>
    """, unsafe_allow_html=True)

if not openai_api_key:
    st.warning("🔑 OpenAI API 키를 입력해주세요!")
    st.info("👈 왼쪽 사이드바에서 API 키를 입력하세요.")
    st.stop()

client = OpenAI(api_key=openai_api_key)

# 위치 정보 가져오기 함수
def get_location_coordinates(location_name):
    try:
        geolocator = Nominatim(user_agent="luxe_voyage_ai", timeout=10)
        geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
        location = geocode(location_name + ", 대한민국")
        
        if location:
            return {
                "latitude": location.latitude, 
                "longitude": location.longitude, 
                "address": location.address
            }
        else:
            # 첫 시도가 실패하면 '대한민국'을 빼고 다시 시도
            location = geocode(location_name)
            if location:
                return {
                    "latitude": location.latitude,
                    "longitude": location.longitude,
                    "address": location.address
                }
    except Exception as e:
        st.error(f"위치 정보를 가져오는 중 오류가 발생했습니다: {str(e)}")
    return None

# 위치 정보가 포함된 메시지인지 확인하는 함수
def is_location_message(message):
    location_keywords = ['위치', '지도', '어디에', '어디야', '어디있', '가볼만한 곳', '관광지', '명소']
    return any(keyword in message.lower() for keyword in location_keywords)

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system",
            "content": """
            당신은 LUXE VOYAGE AI의 여행 전문가 어시스턴트입니다. 
            사용자에게 친절하고 전문적인 조언을 제공해주세요.
            한국어로 대화하되, 필요한 경우 영어로도 답변할 수 있습니다.
            위치 정보가 포함된 질문을 받으면, 해당 위치의 지도를 표시해주세요.
            """
        }
    ]

# 사용자 입력 영역
input_container = st.container()

with input_container:
    st.markdown("<div style='max-width: 1000px; margin: 0 auto; padding: 0 1rem;'>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            " ",  # 라벨 제거
            key="user_input",
            placeholder="✈️  여행지 추천, 일정 문의, 여행 팁 등을 물어보세요...",
            label_visibility="collapsed"
        )
    
    with col2:
        st.markdown("<div style='display: flex; align-items: center; height: 100%;'>", unsafe_allow_html=True)
        send_button = st.button("전송하기", use_container_width=True, key="send_button")
        st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

def show_map_section():
    """지도 섹션을 표시하는 함수"""
    if 'map_data' not in st.session_state or not st.session_state.map_data:
        return
        
    st.markdown("---")
    st.markdown("## 🗺️ 위치 정보")
    
    try:
        latest_query = list(st.session_state.map_data.keys())[-1]
        loc_data = st.session_state.map_data[latest_query]
        
        # 위치 데이터를 데이터프레임으로 변환
        map_data = pd.DataFrame({
            'lat': [loc_data["latitude"]],
            'lon': [loc_data["longitude"]],
            'name': [latest_query],
            'address': [loc_data["address"]]
        })
        
        # 지도 컨테이너
        map_container = st.container()
        
        with map_container:
            # 지도 표시: pydeck 사용 가능 시 pydeck, 아니면 st.map으로 폴백
            if PDK_AVAILABLE:
                initial_view_state = pdk.ViewState(
                    latitude=loc_data["latitude"],
                    longitude=loc_data["longitude"],
                    zoom=14,
                    pitch=0,
                )

                layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=map_data,
                    get_position='[lon, lat]',
                    get_fill_color=[255, 75, 75, 200],  # 빨간색 마커
                    get_radius=100,
                    pickable=True,
                )

                tooltip = {"text": "📍 {name}\n{address}"}

                deck = pdk.Deck(
                    layers=[layer],
                    initial_view_state=initial_view_state,
                    tooltip=tooltip,
                    map_provider="carto",
                    map_style="light",
                )

                st.pydeck_chart(deck, use_container_width=True)
            else:
                st.map(
                    map_data,
                    latitude='lat',
                    longitude='lon',
                    zoom=14,
                    use_container_width=True,
                )
            
            # 위치 정보 표시
            st.markdown("### 📍 위치 상세 정보")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("위치", latest_query)
                st.metric("주소", loc_data["address"])
            
            with col2:
                st.metric("위도", f"{loc_data['latitude']:.6f}°")
                st.metric("경도", f"{loc_data['longitude']:.6f}°")
            
            # 구글맵 링크
            # 공식 권장 포맷(Universal Link): 검색 API 사용
            # 참고: https://developers.google.com/maps/documentation/urls/get-started
            google_maps_url = (
                f"https://www.google.com/maps/search/?api=1&query={loc_data['latitude']},{loc_data['longitude']}"
            )
            # 최신 Streamlit: 링크 버튼 사용 (HTML 대신)
            st.link_button("구글 지도에서 보기", google_maps_url, type="primary")
        
    except Exception as e:
        st.error(f"지도를 표시하는 중 오류가 발생했습니다: {str(e)}")
        if 'loc_data' in locals():
            st.warning("지도 데이터:")
            st.json(loc_data)

# 컨테이너 설정
chat_container = st.container()

if send_button and user_input:
    # 위치 정보가 포함된 메시지인 경우
    if is_location_message(user_input):
        location_data = get_location_coordinates(user_input)
        if location_data:
            # 세션 상태에 지도 정보 저장
            if 'map_data' not in st.session_state:
                st.session_state.map_data = {}
            st.session_state.map_data[user_input] = location_data
    
    # 사용자 메시지 추가
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # OpenAI API 호출
    with st.spinner('답변을 생성 중입니다...'):
        response = client.chat.completions.create(
            model="gpt-4",
            messages=st.session_state.messages
        )
    
    # OpenAI 응답 추가
    response_message = response.choices[0].message.content
    st.session_state.messages.append({
        "role": "assistant",
        "content": response_message
    })
    
    # 페이지 새로고침
    st.rerun()

# 지도 섹션 표시
show_map_section()

with chat_container:
    if len([msg for msg in st.session_state.messages if msg["role"] != "system"]) > 0:
        st.markdown("""
        <style>
            .chat-message {
                padding: 1.2rem 1.5rem;
                margin: 1rem 0;
                border-radius: 16px;
                line-height: 1.6;
                position: relative;
                max-width: 80%;
                word-wrap: break-word;
                box-shadow: 0 4px 15px rgba(0,0,0,0.05);
                animation-duration: 0.4s;
                animation-timing-function: cubic-bezier(0.16, 1, 0.3, 1);
            }
            
            .user-message {
                background: linear-gradient(135deg, #4a6cf7 0%, #2541b2 100%);
                color: white;
                border-radius: 20px 20px 4px 20px;
                margin-left: auto;
                animation-name: slideInRight;
                position: relative;
                border: 1px solid rgba(255,255,255,0.2);
            }
            
            .bot-message {
                background: #ffffff;
                color: #2d3436;
                border-radius: 20px 20px 20px 4px;
                margin-right: auto;
                border: 1px solid #f0f0f0;
                animation-name: slideInLeft;
                position: relative;
            }
            
            .bot-message::before {
                content: '';
                position: absolute;
                top: 20px;
                left: -10px;
                width: 20px;
                height: 20px;
                background: white;
                transform: rotate(45deg);
                z-index: 1;
                border-left: 1px solid #f0f0f0;
                border-bottom: 1px solid #f0f0f0;
            }
            
            @keyframes slideInRight {
                from { 
                    transform: translateX(30px);
                    opacity: 0;
                }
                to { 
                    transform: translateX(0);
                    opacity: 1;
                }
            }
            
            @keyframes slideInLeft {
                from { 
                    transform: translateX(-30px);
                    opacity: 0;
                }
                to { 
                    transform: translateX(0);
                    opacity: 1;
                }
            }
            
            .chat-container {
                background: white;
                border-radius: 16px;
                padding: 2rem;
                margin: 2rem auto;
                box-shadow: 0 10px 30px rgba(0,0,0,0.08);
                max-width: 1000px;
                max-height: 600px;
                overflow-y: auto;
                border: 1px solid rgba(0,0,0,0.05);
            }
            
            .chat-container::-webkit-scrollbar {
                width: 8px;
            }
            
            .chat-container::-webkit-scrollbar-track {
                background: #f1f1f1;
                border-radius: 10px;
            }
            
            .chat-container::-webkit-scrollbar-thumb {
                background: #888;
                border-radius: 10px;
            }
            
            .chat-container::-webkit-scrollbar-thumb:hover {
                background: #555;
            }
        </style>
        
        <div class="chat-container">
        """, unsafe_allow_html=True)
        
        for message in st.session_state.messages:
            if message["role"] != "system":  # 시스템 메시지는 화면에 표시하지 않음
                if message["role"] == "user":
                    st.markdown(
                        f'<div class="chat-message user-message">'
                        f'<div style="font-weight: 500; margin-bottom: 5px; font-size: 0.9em; opacity: 0.9;">나</div>'
                        f'<div>{message["content"]}</div>'
                        f'</div>', 
                        unsafe_allow_html=True
                    )
                
                elif message["role"] == "assistant":
                    st.markdown(
                        f'<div class="chat-message bot-message">'
                        f'<div style="display: flex; align-items: center; margin-bottom: 5px;">'
                        f'<div style="width: 28px; height: 28px; background: linear-gradient(135deg, #4a6cf7 0%, #2541b2 100%); border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; margin-right: 10px; z-index: 2;">'
                        f'<span style="color: white; font-size: 12px; font-weight: bold;">LV</span>'
                        f'</div>'
                        f'<div style="font-weight: 600; font-size: 0.9em; color: #4a6cf7;">LUXE VOYAGE AI</div>'
                        f'</div>'
                        f'<div style="line-height: 1.7; position: relative; z-index: 2;">{message["content"]}</div>'
                        f'</div>', 
                        unsafe_allow_html=True
                    )
        
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align: center; padding: 4rem 2rem; color: #636e72;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">✈️</div>
            <h2 style="font-family: 'Playfair Display', serif; font-weight: 700; color: #2d3436; margin-bottom: 1rem;">LUXE VOYAGE AI에 오신 것을 환영합니다</h2>
            <p style="max-width: 600px; margin: 0 auto 2rem; line-height: 1.7; color: #636e72;">
                프리미엄 AI 여행 어시스턴트가 당신만을 위한 맞춤형 여행 정보를 제공해 드립니다.
                여행지 추천부터 일정 계획까지 모든 것을 도와드립니다.
            </p>
            <div style="display: flex; justify-content: center; gap: 1rem; flex-wrap: wrap; margin-top: 2rem;">
                <div style="background: white; border-radius: 12px; padding: 1rem 1.5rem; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border: 1px solid #f0f0f0; cursor: pointer; transition: all 0.3s ease;" 
                     onclick="document.querySelector('input[data-testid=stTextInput]').focus()">
                    <div style="font-size: 0.9em; color: #7f8c8d; margin-bottom: 0.5rem;">예시 1</div>
                    <div style="font-weight: 500;">제주도 3박 4일 여행 코스 추천해줘</div>
                </div>
                <div style="background: white; border-radius: 12px; padding: 1rem 1.5rem; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border: 1px solid #f0f0f0; cursor: pointer; transition: all 0.3s ease;"
                     onclick="document.querySelector('input[data-testid=stTextInput]').focus()">
                    <div style="font-size: 0.9em; color: #7f8c8d; margin-bottom: 0.5rem;">예시 2</div>
                    <div style="font-weight: 500;">유럽 2주일 일정으로 추천해줄래?</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# 푸터
st.markdown("""
<footer style="text-align: center; padding: 2rem; margin-top: 2rem; border-top: 1px solid #f0f0f0;">
    <div style="margin-bottom: 1rem;">
        <span style="color: #4a6cf7; font-weight: 600;">LUXE VOYAGE AI</span> - 당신의 완벽한 여행을 위한 AI 어시스턴트
    </div>
    <div style="display: flex; justify-content: center; gap: 1.5rem; margin-bottom: 1rem;">
        <a href="#" style="color: #7f8c8d; text-decoration: none; transition: color 0.3s;" onmouseover="this.style.color='#4a6cf7'" onmouseout="this.style.color='#7f8c8d'">이용약관</a>
        <a href="#" style="color: #7f8c8d; text-decoration: none; transition: color 0.3s;" onmouseover="this.style.color='#4a6cf7'" onmouseout="this.style.color='#7f8c8d'">개인정보처리방침</a>
        <a href="#" style="color: #7f8c8d; text-decoration: none; transition: color 0.3s;" onmouseover="this.style.color='#4a6cf7'" onmouseout="this.style.color='#7f8c8d'">문의하기</a>
    </div>
    <div style="color: #b2bec3; font-size: 0.8em;">
        © 2023 LUXE VOYAGE AI. All rights reserved.
    </div>
</footer>

<!-- 폰트 로드 -->
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&family=Playfair+Display:wght@400;500;700&display=swap" rel="stylesheet">

<!-- 스크롤을 하단으로 자동 이동하는 JavaScript -->
<script>
// 채팅창이 업데이트될 때마다 스크롤을 하단으로 이동
const chatContainer = window.parent.document.querySelector('.chat-container');
if (chatContainer) {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// 예시 클릭 시 입력 필드에 텍스트 추가
function setExampleText(text) {
    const input = window.parent.document.querySelector('input[data-testid=stTextInput] input');
    if (input) {
        input.value = text;
        input.dispatchEvent(new Event('input', {bubbles: true}));
        input.focus();
    }
}
</script>
""", unsafe_allow_html=True)



