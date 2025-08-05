import streamlit as st
import json
import random
import os
from dotenv import load_dotenv
import openai
from PIL import Image, ImageDraw, ImageFont
import io
import base64
from datetime import datetime

# 환경 변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="🌟 어서와~ 타로 점 봐줄께 🔮",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS 스타일 - Purple 테마
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .main-header {
        text-align: center;
        color: white;
        background: linear-gradient(135deg, #4169E1 0%, #1E90FF 100%);
        font-size: 3.5rem;
        margin-bottom: 2rem;
        padding: 1rem 2rem;
        border-radius: 20px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        font-weight: bold;
        box-shadow: 0 8px 25px rgba(65, 105, 225, 0.4);
    }
    
    .api-key-section {
        background: rgba(255, 182, 193, 0.9);
        padding: 2rem;
        border-radius: 20px;
        margin: 2rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        text-align: center;
    }
    
    .fortune-selection {
        background: rgba(255, 182, 193, 0.9);
        padding: 2rem;
        border-radius: 20px;
        margin: 2rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    
    .card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 20px;
        padding: 2rem;
        background: rgba(255,255,255,0.1);
        border-radius: 20px;
        margin: 2rem 0;
    }
    
    .payment-section {
        background: rgba(255, 182, 193, 0.9);
        padding: 2rem;
        border-radius: 20px;
        margin: 2rem 0;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    }
    
    .result-section {
        background: linear-gradient(135deg, #8B5CF6 0%, #A855F7 100%);
        color: white;
        padding: 2rem;
        border-radius: 20px;
        margin: 2rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #FFB6C1 0%, #FFC0CB 100%);
        color: #000000;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(255, 182, 193, 0.4);
        background: linear-gradient(135deg, #FFC0CB 0%, #FFB6C1 100%);
        color: #000000;
    }
</style>
""", unsafe_allow_html=True)

# 타로카드 데이터 로드
@st.cache_data
def load_tarot_data():
    with open('tarot_data.json', 'r', encoding='utf-8') as f:
        return json.load(f)

# 실제 타로카드 PNG 파일 로드
def load_tarot_card_png(card_data):
    """각 타로카드별 실제 PNG 파일을 로드하여 반환"""
    card_file_names = {
        0: "The Fool.PNG",
        1: "The Magician.PNG", 
        2: "The High Priestess.PNG",
        3: "The Empress.PNG",
        4: "The Emperor.PNG",
        5: "The Hierophant.PNG",
        6: "The Lovers.PNG",
        7: "The Chariot.PNG",
        8: "Strength.PNG",
        9: "The Hermit.PNG",
        10: "Wheel of Fortune.PNG",
        11: "Justice.PNG",
        12: "The Hanged Man.PNG",
        13: "Death.PNG",
        14: "Temperance.PNG",
        15: "The Devil.PNG",
        16: "The Tower.PNG",
        17: "The Star.PNG",
        18: "The Moon.PNG",
        19: "The Sun.PNG",
        20: "Judgement.PNG",
        21: "The World.PNG"
    }
    
    card_id = card_data['id']
    file_name = card_file_names.get(card_id, "The Fool.PNG")
    
    try:
        # PNG 파일 로드
        img_path = os.path.join(os.getcwd(), file_name)
        if os.path.exists(img_path):
            img = Image.open(img_path)
            return img
        else:
            # 파일이 없으면 기본 이미지 생성
            return create_default_card_image(card_data)
    except Exception as e:
        print(f"이미지 로드 실패: {e}")
        return create_default_card_image(card_data)

# 기본 카드 이미지 생성 (PNG 파일이 없을 경우)
def create_default_card_image(card_data, size=(200, 330)):
    """PNG 파일이 없을 경우 기본 카드 이미지 생성"""
    width, height = size
    
    # 간단한 색상 매핑 (이모지 없이)
    card_colors = [
        ('#FFE4E1', '#FF69B4'),   # The Fool
        ('#E0E6FF', '#4169E1'),   # The Magician
        ('#F0F8FF', '#6495ED'),   # The High Priestess
        ('#F5FFFA', '#98FB98'),   # The Empress
        ('#FFF8DC', '#DAA520'),   # The Emperor
        ('#F5F5DC', '#D2691E'),   # The Hierophant
        ('#FFB6C1', '#DC143C'),   # The Lovers
        ('#E6E6FA', '#9370DB'),   # The Chariot
        ('#FFEFD5', '#FF8C00'),   # Strength
        ('#F0F0F0', '#696969'),   # The Hermit
        ('#FFFACD', '#FFD700'),   # Wheel of Fortune
        ('#F0FFFF', '#008B8B'),   # Justice
        ('#E0FFFF', '#5F9EA0'),   # The Hanged Man
        ('#2F2F2F', '#8B0000'),   # Death
        ('#F5FFFA', '#90EE90'),   # Temperance
        ('#8B0000', '#FF0000'),   # The Devil
        ('#FFE4B5', '#DEB887'),   # The Tower
        ('#F0F8FF', '#87CEEB'),   # The Star
        ('#E6E6FA', '#9932CC'),   # The Moon
        ('#FFFFE0', '#FFD700'),   # The Sun
        ('#F5F5F5', '#A9A9A9'),   # Judgement
        ('#E0FFFF', '#00CED1')    # The World
    ]
    
    card_id = card_data['id']
    if card_id < len(card_colors):
        bg_color, border_color = card_colors[card_id]
    else:
        bg_color, border_color = ('#FFFFFF', '#000000')
    
    img = Image.new('RGB', size, color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # 외곽 테두리
    draw.rectangle([5, 5, width-5, height-5], outline=border_color, width=4)
    draw.rectangle([10, 10, width-10, height-10], outline='#FFD700', width=2)
    
    # 카드 이름 (한글)
    korean_name = card_data['korean_name']
    name_width = len(korean_name) * 12
    name_x = (width - name_width) // 2
    draw.text((name_x, height//2), korean_name, fill=border_color)
    
    return img

# 타로카드 이미지 생성 (카드 뒷면)
def create_tarot_card_image(card_data, is_back=True, size=(200, 330)):
    width, height = size
    
    if is_back:
        # 카드 뒷면 - 신비로운 디자인
        img = Image.new('RGB', size, color='#2D1B69')
        draw = ImageDraw.Draw(img)
        
        # 외곽 테두리 (금색)
        draw.rectangle([3, 3, width-3, height-3], outline='#FFD700', width=3)
        draw.rectangle([8, 8, width-8, height-8], outline='#DDD6FE', width=2)
        
        # 배경 그라데이션 효과
        for i in range(5):
            color_val = 75 + i * 20
            color = f'#{color_val:02x}{29 + i * 15:02x}{105 + i * 25:02x}'
            draw.ellipse([20 + i*5, 30 + i*10, width-20-i*5, height-30-i*10], fill=color)
        
        # 신비로운 패턴들
        center_x, center_y = width//2, height//2
        
        # 중앙 큰 원
        draw.ellipse([center_x-40, center_y-60, center_x+40, center_y+60], outline='#FFD700', width=3)
        
        # 작은 원들 패턴
        import math
        for angle in range(0, 360, 45):
            x = center_x + 30 * math.cos(math.radians(angle))
            y = center_y + 30 * math.sin(math.radians(angle))
            draw.ellipse([x-5, y-5, x+5, y+5], fill='#8B5CF6')
        
        # 중앙 텍스트
        draw.text((center_x-20, center_y-10), "TAROT", fill='white')
        
        # 상단과 하단 장식
        draw.text((center_x-30, 20), "MYSTIC CARDS", fill='#FFD700')
        
    return img

# 이미지를 base64로 변환
def image_to_base64(img):
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"

# OpenAI를 이용한 타로 해석 (개인 API 키 사용)
def get_tarot_reading(card_data, fortune_type, api_key, user_question=""):
    prompt = f"""
    당신은 경험이 풍부한 타로 마스터입니다. 
    
    선택된 카드: {card_data['korean_name']} ({card_data['name']})
    운세 종류: {fortune_type}
    정방향 의미: {card_data['upright_meaning']}
    역방향 의미: {card_data['reversed_meaning']}
    
    이 카드를 바탕으로 {fortune_type}에 대한 상세하고 개인적인 타로 해석을 해주세요.
    다음 형식으로 답변해주세요:
    
    🔮 **카드 해석**
    [카드의 기본 의미와 현재 상황에 대한 해석]
    
    💫 **{fortune_type} 전망**
    [구체적인 운세 해석]
    
    🌟 **조언**
    [실용적인 조언과 행동 지침]
    
    ⚡ **주의사항**
    [주의해야 할 점이나 피해야 할 것들]
    
    답변은 따뜻하고 희망적이면서도 현실적으로 해주세요. 약 300-400자 정도로 작성해주세요.
    """
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "당신은 전문적이고 친근한 타로 마스터입니다."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            temperature=0.8
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"죄송합니다. 타로 해석 중 오류가 발생했습니다: {str(e)}"

# 메인 애플리케이션
def main():
    # 헤더 - 새로운 타이틀과 이모지
    st.markdown('<h1 class="main-header">✨🔮 어서와~ 타로 점 봐줄께 🌟💫</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.3rem; color: #E6E6FA; text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">🌙 신비로운 운명의 문이 열립니다 🌙</p>', unsafe_allow_html=True)
    
    # 세션 상태 초기화
    if 'api_key_entered' not in st.session_state:
        st.session_state.api_key_entered = False
    if 'user_api_key' not in st.session_state:
        st.session_state.user_api_key = ""
    if 'payment_completed' not in st.session_state:
        st.session_state.payment_completed = False
    if 'selected_fortune' not in st.session_state:
        st.session_state.selected_fortune = None
    if 'selected_card' not in st.session_state:
        st.session_state.selected_card = None
    if 'card_revealed' not in st.session_state:
        st.session_state.card_revealed = False
    if 'card_shuffle_seed' not in st.session_state:
        st.session_state.card_shuffle_seed = random.randint(1, 10000)
    
    # 타로카드 데이터 로드
    tarot_data = load_tarot_data()
    cards = tarot_data['major_arcana']
    
    # 1단계: OpenAI API 키 입력
    if not st.session_state.api_key_entered:
        st.markdown("""
        <div class="api-key-section">
            <h2 style="color: #8B5CF6; margin-bottom: 1.5rem;">🔑 OpenAI API 키를 입력해주세요</h2>
            <p style="color: #666; margin-bottom: 2rem;">개인 OpenAI API 키를 입력하시면 더욱 정확한 타로 해석을 받으실 수 있습니다.</p>
            <p style="color: #999; font-size: 0.9rem; margin-bottom: 1rem;">
                ※ API 키는 안전하게 처리되며 저장되지 않습니다.<br>
                ※ OpenAI API 키가 없으시면 <a href="https://platform.openai.com/api-keys" target="_blank">여기</a>에서 발급받으실 수 있습니다.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # API 키 입력 필드
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            api_key_input = st.text_input(
                "OpenAI API 키",
                type="password",
                placeholder="sk-proj-... 형태의 API 키를 입력하세요",
                help="개인 OpenAI API 키를 입력해주세요"
            )
            
            if st.button("🚀 API 키 확인 및 시작", type="primary"):
                if api_key_input and api_key_input.startswith("sk-"):
                    st.session_state.user_api_key = api_key_input
                    st.session_state.api_key_entered = True
                    st.success("✅ API 키가 확인되었습니다! 타로 점보기를 시작합니다.")
                    st.rerun()
                else:
                    st.error("❌ 올바른 OpenAI API 키를 입력해주세요. (sk-로 시작해야 합니다)")
    
    # 2단계: API 키 입력 완료 후 운세 선택
    elif not st.session_state.payment_completed:
        # 운세 선택 섹션
        st.markdown("""
        <div class="fortune-selection">
            <h2 style="text-align: center; color: #8B5CF6; margin-bottom: 1.5rem;">🎯 어떤 운세를 알고 싶으신가요?</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # 운세 선택 버튼들
        col1, col2, col3, col4 = st.columns(4)
        
        fortune_types = {
            "연애운 💕": "연애운",
            "재물운 💰": "재물운", 
            "건강운 🏥": "건강운",
            "직업운 💼": "직업운"
        }
        
        with col1:
            if st.button("💕 연애운", key="love"):
                st.session_state.selected_fortune = "연애운"
        
        with col2:
            if st.button("💰 재물운", key="money"):
                st.session_state.selected_fortune = "재물운"
        
        with col3:
            if st.button("🏥 건강운", key="health"):
                st.session_state.selected_fortune = "건강운"
        
        with col4:
            if st.button("💼 직업운", key="career"):
                st.session_state.selected_fortune = "직업운"
        
        # 운세가 선택되면 결제 섹션 표시
        if st.session_state.selected_fortune:
            st.markdown(f"""
            <div class="payment-section">
                <h3>🎯 선택하신 운세: {st.session_state.selected_fortune}</h3>
                <h2 style="color: #8B5CF6;">💳 결제 정보</h2>
                <p style="font-size: 1.2rem; font-weight: bold;">한 건당 5,000원</p>
                <ul style="text-align: left; display: inline-block; margin: 1rem 0;">
                    <li>✨ 전문 타로 마스터의 개인 맞춤 해석</li>
                    <li>🔮 22장 메이저 아르카나 카드 중 선택</li>
                    <li>🌟 상세한 운세 분석과 조언</li>
                    <li>💫 아름다운 카드 그래픽과 연출</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            # 결제 버튼 - 왼쪽 정렬
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                if st.button("💳 결제하고 타로 보기 (5,000원)", type="primary", key="payment"):
                    st.session_state.payment_completed = True
                    st.session_state.card_revealed = False
                    st.session_state.selected_card = None
                    st.success("✅ 결제가 완료되었습니다!")
                    st.balloons()
                    st.rerun()
    
    # 3단계: 결제 완료 후 카드 선택
    else:
        # 결제 완료 후 카드 선택
        st.markdown(f"""
        <div style="text-align: center; background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 15px; margin: 1rem 0;">
            <h2 style="color: #E6E6FA;">🎯 선택하신 운세: <span style="color: #DDD6FE;">{st.session_state.selected_fortune}</span></h2>
        </div>
        """, unsafe_allow_html=True)
        
        if not st.session_state.card_revealed:
            st.markdown("""
            <div style="text-align: center; margin: 2rem 0;">
                <h2 style="color: #E6E6FA;">🃏 22장의 타로카드 중 하나를 선택해주세요</h2>
                <p style="color: #DDD6FE; font-size: 1.1rem;">직감을 믿고 마음에 끌리는 카드를 클릭하세요 ✨</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 22장의 카드를 모두 표시
            st.markdown('<div class="card-grid">', unsafe_allow_html=True)
            
            # 카드 위치를 랜덤으로 섞기 (shuffle_seed 사용)
            random.seed(st.session_state.card_shuffle_seed)
            shuffled_cards = cards.copy()
            random.shuffle(shuffled_cards)
            
            # 카드를 6열로 배치 (22장을 적절히 배치)
            rows = [shuffled_cards[i:i+6] for i in range(0, len(shuffled_cards), 6)]
            
            for row_idx, row_cards in enumerate(rows):
                cols = st.columns(len(row_cards))
                for col_idx, card in enumerate(row_cards):
                    with cols[col_idx]:
                        # 카드 뒷면 이미지 생성
                        card_back_img = create_tarot_card_image(card, is_back=True, size=(150, 250))
                        card_back_b64 = image_to_base64(card_back_img)
                        
                        # 카드 버튼 (팝업 제거)
                        if st.button(
                            f"🔮",
                            key=f"card_{card['id']}"
                        ):
                            st.session_state.selected_card = card
                            st.session_state.card_revealed = True
                            st.rerun()
                        
                        # 카드 이미지 표시
                        st.markdown(f"""
                        <div style="text-align: center; margin-top: 0.5rem;">
                            <img src="{card_back_b64}" style="width: 120px; height: 200px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
                        </div>
                        """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # 카드가 선택되었을 때
        if st.session_state.card_revealed and st.session_state.selected_card:
            card = st.session_state.selected_card
            
            # 선택된 카드 표시 - 간격 여유있게 조정
            st.markdown("""
            <div style="text-align: center; margin: 3rem 0;">
                <h2 style="color: #E6E6FA; margin-bottom: 2rem;">✨ 선택하신 카드가 공개됩니다! ✨</h2>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                # 실제 타로카드 PNG 이미지 로드 및 표시
                try:
                    card_img = load_tarot_card_png(card)
                    # 이미지 크기 조정 (더 크게 표시)
                    card_img = card_img.resize((300, 500), Image.Resampling.LANCZOS)
                    card_img_b64 = image_to_base64(card_img)
                    
                    st.markdown(f"""
                    <div style="text-align: center; margin: 2rem 0;">
                        <img src="{card_img_b64}" style="width: 300px; height: 500px; border-radius: 15px; box-shadow: 0 15px 40px rgba(0,0,0,0.4); border: 3px solid #FFD700;">
                        <div style="background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%); 
                                    padding: 1.5rem; border-radius: 15px; color: #2d3436; margin-top: 1rem;">
                            <h2>🃏 {card['korean_name']}</h2>
                            <h4>({card['name']})</h4>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                except Exception as e:
                    # PNG 파일 로드 실패 시 기본 표시
                    st.markdown(f"""
                    <div style="text-align: center; margin: 2rem 0;">
                        <div style="background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%); 
                                    padding: 2rem; border-radius: 15px; color: #2d3436;">
                            <h2>🃏 {card['korean_name']}</h2>
                            <h4>({card['name']})</h4>
                            <p style="color: #666; font-size: 0.9rem;">이미지 로드 중...</p>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            # 카드와 결과 사이 여백 추가
            st.markdown('<div style="margin: 4rem 0;"></div>', unsafe_allow_html=True)
            
            # 타로 해석 생성 (개인 API 키 사용)
            with st.spinner("🔮 카드를 해석하고 있습니다..."):
                reading = get_tarot_reading(card, st.session_state.selected_fortune, st.session_state.user_api_key)
            
            # 결과 표시 - 카드와 충분한 간격 확보
            reading_html = reading.replace('\n', '<br>')
            st.markdown(f"""
            <div class="result-section" style="margin-top: 4rem;">
                <h3 style="margin-bottom: 2rem; font-size: 1.8rem;">🔮 {st.session_state.selected_fortune} 타로 해석</h3>
                <div style="background: rgba(255,255,255,0.15); padding: 2rem; border-radius: 15px; margin-top: 2rem; line-height: 1.8; font-size: 1.1rem;">
                    {reading_html}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 새로운 점보기 버튼 - 왼쪽 정렬
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                if st.button("🔄 새로운 점보기", type="secondary"):
                    st.session_state.payment_completed = False
                    st.session_state.card_revealed = False
                    st.session_state.selected_card = None
                    st.session_state.selected_fortune = None
                    # 카드 위치를 랜덤으로 변경하기 위해 새로운 시드 생성
                    st.session_state.card_shuffle_seed = random.randint(1, 10000)
                    st.rerun()
    
    # 푸터
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #E6E6FA; margin-top: 2rem;">
        <p style="font-size: 1.1rem;">🔮✨ 어서와~ 타로 점 봐줄께 ✨🔮</p>
        <p style="color: #DDD6FE;">🌙 당신의 운명을 밝혀드립니다 🌙</p>
        <p><small style="color: #C4B5FD;">※ 타로는 재미와 참고용입니다. 중요한 결정은 신중히 하세요.</small></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()