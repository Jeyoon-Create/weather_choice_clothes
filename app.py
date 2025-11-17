import streamlit as st
import requests
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()


class WeatherAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0"
    
    def get_base_time(self):
        """현재 시간 기준으로 가장 최근의 발표 시각 계산"""
        now = datetime.now()
        
        if now.minute < 10:
            now = now - timedelta(hours=1)
        
        base_date = now.strftime("%Y%m%d")
        base_time = now.strftime("%H00")
        
        return base_date, base_time
    
    def get_ultra_short_realtime(self, nx, ny):
        """초단기실황조회 - 현재 날씨 정보"""
        base_date, base_time = self.get_base_time()
        
        url = f"{self.base_url}/getUltraSrtNcst"
        params = {
            'serviceKey': self.api_key,
            'pageNo': '1',
            'numOfRows': '10',
            'dataType': 'JSON',
            'base_date': base_date,
            'base_time': base_time,
            'nx': nx,
            'ny': ny
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # 에러 체크
            if data['response']['header']['resultCode'] != '00':
                return None, data['response']['header']['resultMsg']
            
            # 데이터 파싱
            items = data['response']['body']['items']['item']
            weather_data = self._parse_realtime_data(items, base_date, base_time)
            
            return weather_data, None
            
        except requests.exceptions.RequestException as e:
            return None, f"API 호출 에러: {e}"
        except Exception as e:
            return None, f"데이터 처리 에러: {e}"
    
    def _parse_realtime_data(self, items, base_date, base_time):
        """초단기실황 데이터 파싱"""
        weather = {
            'base_date': base_date,
            'base_time': base_time,
            'temperature': None,
            'rainfall': None,
            'precipitation_type': None,
            'humidity': None,
            'wind_speed': None,
            'wind_direction': None
        }
        
        # 강수형태 코드 매핑
        pty_codes = {
            '0': '없음',
            '1': '비',
            '2': '비/눈',
            '3': '눈',
            '5': '빗방울',
            '6': '빗방울눈날림',
            '7': '눈날림'
        }
        
        for item in items:
            category = item['category']
            value = item['obsrValue']
            
            if category == 'T1H':
                weather['temperature'] = float(value)
            elif category == 'RN1':
                weather['rainfall'] = float(value)
            elif category == 'PTY':
                weather['precipitation_type'] = pty_codes.get(value, '알 수 없음')
            elif category == 'REH':
                weather['humidity'] = float(value)
            elif category == 'WSD':
                weather['wind_speed'] = float(value)
            elif category == 'VEC':
                weather['wind_direction'] = float(value)
        
        return weather


# 전국 상세 지역 좌표 데이터
LOCATION_COORDS = {
    # 서울
    '서울 종로구': (60, 127),
    '서울 중구': (60, 127),
    '서울 용산구': (60, 126),
    '서울 성동구': (61, 127),
    '서울 광진구': (62, 126),
    '서울 동대문구': (61, 127),
    '서울 중랑구': (62, 128),
    '서울 성북구': (61, 127),
    '서울 강북구': (61, 128),
    '서울 도봉구': (61, 129),
    '서울 노원구': (61, 129),
    '서울 은평구': (59, 127),
    '서울 서대문구': (59, 127),
    '서울 마포구': (59, 126),
    '서울 양천구': (58, 126),
    '서울 강서구': (58, 126),
    '서울 구로구': (58, 125),
    '서울 금천구': (59, 124),
    '서울 영등포구': (58, 126),
    '서울 동작구': (59, 125),
    '서울 관악구': (59, 125),
    '서울 서초구': (60, 125),
    '서울 강남구': (61, 126),
    '서울 송파구': (62, 126),
    '서울 강동구': (62, 126),
    
    # 부산
    '부산 중구': (97, 74),
    '부산 서구': (97, 74),
    '부산 동구': (98, 75),
    '부산 영도구': (98, 74),
    '부산 부산진구': (97, 75),
    '부산 동래구': (98, 76),
    '부산 남구': (98, 75),
    '부산 북구': (96, 76),
    '부산 해운대구': (99, 75),
    '부산 사하구': (96, 74),
    '부산 금정구': (98, 77),
    '부산 강서구': (96, 76),
    '부산 연제구': (98, 76),
    '부산 수영구': (99, 75),
    '부산 사상구': (96, 75),
    '부산 기장군': (100, 77),
    
    # 대구
    '대구 중구': (89, 90),
    '대구 동구': (90, 91),
    '대구 서구': (88, 90),
    '대구 남구': (89, 90),
    '대구 북구': (89, 91),
    '대구 수성구': (89, 90),
    '대구 달서구': (88, 90),
    '대구 달성군': (86, 88),
    
    # 인천
    '인천 중구': (54, 124),
    '인천 동구': (54, 125),
    '인천 미추홀구': (54, 124),
    '인천 연수구': (55, 123),
    '인천 남동구': (56, 124),
    '인천 부평구': (55, 125),
    '인천 계양구': (56, 126),
    '인천 서구': (55, 126),
    '인천 강화군': (51, 130),
    '인천 옹진군': (54, 124),
    
    # 광주
    '광주 동구': (60, 74),
    '광주 서구': (59, 74),
    '광주 남구': (59, 73),
    '광주 북구': (59, 75),
    '광주 광산구': (57, 74),
    
    # 대전
    '대전 동구': (68, 100),
    '대전 중구': (68, 100),
    '대전 서구': (67, 100),
    '대전 유성구': (67, 101),
    '대전 대덕구': (68, 100),
    
    # 울산
    '울산 중구': (102, 84),
    '울산 남구': (102, 84),
    '울산 동구': (104, 83),
    '울산 북구': (103, 85),
    '울산 울주군': (101, 84),
    
    # 세종
    '세종시': (66, 103),
    
    # 경기도
    '경기 수원시': (60, 121),
    '경기 수원 장안구': (60, 121),
    '경기 수원 권선구': (60, 120),
    '경기 수원 팔달구': (61, 121),
    '경기 수원 영통구': (61, 120),
    '경기 성남시': (62, 123),
    '경기 성남 수정구': (62, 124),
    '경기 성남 중원구': (63, 124),
    '경기 성남 분당구': (62, 123),
    '경기 의정부시': (61, 130),
    '경기 안양시': (59, 123),
    '경기 부천시': (56, 125),
    '경기 광명시': (58, 125),
    '경기 평택시': (62, 114),
    '경기 동두천시': (61, 134),
    '경기 안산시': (58, 121),
    '경기 고양시': (57, 128),
    '경기 과천시': (60, 124),
    '경기 구리시': (62, 127),
    '경기 남양주시': (64, 128),
    '경기 오산시': (62, 120),
    '경기 시흥시': (57, 123),
    '경기 군포시': (59, 122),
    '경기 의왕시': (60, 122),
    '경기 하남시': (64, 126),
    '경기 용인시': (64, 119),
    '경기 파주시': (56, 131),
    '경기 이천시': (68, 121),
    '경기 안성시': (65, 115),
    '경기 김포시': (55, 128),
    '경기 화성시': (57, 119),
    '경기 광주시': (65, 123),
    '경기 양주시': (61, 131),
    '경기 포천시': (64, 134),
    '경기 여주시': (71, 126),
    '경기 연천군': (61, 138),
    '경기 가평군': (69, 133),
    '경기 양평군': (69, 125),
    
    # 강원도
    '강원 춘천시': (73, 134),
    '강원 원주시': (76, 122),
    '강원 강릉시': (92, 131),
    '강원 동해시': (97, 127),
    '강원 태백시': (95, 119),
    '강원 속초시': (87, 141),
    '강원 삼척시': (98, 120),
    '강원 홍천군': (75, 130),
    '강원 횡성군': (77, 125),
    '강원 영월군': (86, 119),
    '강원 평창군': (84, 123),
    '강원 정선군': (89, 123),
    '강원 철원군': (65, 139),
    '강원 화천군': (72, 139),
    '강원 양구군': (77, 139),
    '강원 인제군': (80, 138),
    '강원 고성군': (85, 145),
    '강원 양양군': (88, 138),
    
    # 충청북도
    '충북 청주시': (69, 106),
    '충북 충주시': (76, 114),
    '충북 제천시': (81, 118),
    '충북 보은군': (73, 103),
    '충북 옥천군': (71, 99),
    '충북 영동군': (74, 97),
    '충북 증평군': (71, 110),
    '충북 진천군': (68, 112),
    '충북 괴산군': (74, 111),
    '충북 음성군': (72, 113),
    '충북 단양군': (84, 115),
    
    # 충청남도
    '충남 천안시': (63, 110),
    '충남 공주시': (60, 103),
    '충남 보령시': (54, 100),
    '충남 아산시': (60, 110),
    '충남 서산시': (51, 110),
    '충남 논산시': (62, 97),
    '충남 계룡시': (65, 99),
    '충남 당진시': (54, 112),
    '충남 금산군': (69, 95),
    '충남 부여군': (59, 99),
    '충남 서천군': (55, 94),
    '충남 청양군': (57, 103),
    '충남 홍성군': (55, 106),
    '충남 예산군': (58, 107),
    '충남 태안군': (48, 109),
    
    # 전라북도
    '전북 전주시': (63, 89),
    '전북 군산시': (56, 92),
    '전북 익산시': (60, 91),
    '전북 정읍시': (58, 83),
    '전북 남원시': (68, 80),
    '전북 김제시': (59, 88),
    '전북 완주군': (63, 89),
    '전북 진안군': (68, 88),
    '전북 무주군': (72, 93),
    '전북 장수군': (70, 85),
    '전북 임실군': (66, 84),
    '전북 순창군': (63, 79),
    '전북 고창군': (56, 85),
    '전북 부안군': (56, 87),
    
    # 전라남도
    '전남 목포시': (50, 67),
    '전남 여수시': (73, 66),
    '전남 순천시': (70, 70),
    '전남 나주시': (56, 71),
    '전남 광양시': (73, 70),
    '전남 담양군': (61, 78),
    '전남 곡성군': (66, 77),
    '전남 구례군': (69, 75),
    '전남 고흥군': (66, 62),
    '전남 보성군': (62, 66),
    '전남 화순군': (61, 72),
    '전남 장흥군': (59, 64),
    '전남 강진군': (57, 63),
    '전남 해남군': (54, 61),
    '전남 영암군': (56, 66),
    '전남 무안군': (52, 71),
    '전남 함평군': (56, 72),
    '전남 영광군': (52, 77),
    '전남 장성군': (57, 77),
    '전남 완도군': (57, 56),
    '전남 진도군': (48, 59),
    '전남 신안군': (50, 66),
    
    # 경상북도
    '경북 포항시': (102, 94),
    '경북 경주시': (100, 91),
    '경북 김천시': (80, 96),
    '경북 안동시': (91, 106),
    '경북 구미시': (84, 96),
    '경북 영주시': (89, 111),
    '경북 영천시': (95, 93),
    '경북 상주시': (81, 102),
    '경북 문경시': (81, 106),
    '경북 경산시': (91, 90),
    '경북 군위군': (88, 99),
    '경북 의성군': (90, 101),
    '경북 청송군': (96, 103),
    '경북 영양군': (97, 108),
    '경북 영덕군': (102, 103),
    '경북 청도군': (91, 86),
    '경북 고령군': (83, 87),
    '경북 성주군': (83, 91),
    '경북 칠곡군': (85, 93),
    '경북 예천군': (86, 107),
    '경북 봉화군': (90, 113),
    '경북 울진군': (102, 115),
    '경북 울릉군': (127, 127),
    
    # 경상남도
    '경남 창원시': (90, 77),
    '경남 진주시': (90, 75),
    '경남 통영시': (87, 68),
    '경남 사천시': (80, 71),
    '경남 김해시': (95, 77),
    '경남 밀양시': (92, 83),
    '경남 거제시': (90, 69),
    '경남 양산시': (97, 79),
    '경남 의령군': (83, 78),
    '경남 함안군': (86, 77),
    '경남 창녕군': (87, 83),
    '경남 고성군': (85, 71),
    '경남 남해군': (77, 68),
    '경남 하동군': (74, 73),
    '경남 산청군': (76, 80),
    '경남 함양군': (74, 82),
    '경남 거창군': (77, 86),
    '경남 합천군': (81, 84),
    
    # 제주도
    '제주 제주시': (52, 38),
    '제주 서귀포시': (52, 33),
}


def search_location(query):
    """지역 검색 함수"""
    if not query:
        return []
    
    query = query.strip().lower()
    results = []
    
    for location in LOCATION_COORDS.keys():
        if query in location.lower():
            results.append(location)
    
    return sorted(results)


def main():
    st.set_page_config(
        page_title="실시간 날씨 정보",
        page_icon="🌤️",
        layout="wide"
    )
    
    st.title("🌤️ 기상청 실시간 날씨 정보")
    st.markdown("---")
    
    # .env에서 API 키 가져오기
    api_key = os.getenv('WEATHER_API_KEY')
    
    # API 키 확인
    if not api_key:
        st.error("⚠️ API 키가 설정되지 않았습니다.")
        st.info("""
        ### 설정 방법
        1. 프로젝트 루트에 `.env` 파일 생성
        2. 다음 내용 추가: `WEATHER_API_KEY=발급받은_API_키`
        3. 앱 재시작
        """)
        return
    
    # 사이드바
    with st.sidebar:
        st.header("📍 지역 검색")
        
        # 검색 입력
        search_query = st.text_input(
            "지역명을 입력하세요",
            placeholder="예: 서울 강남구, 부산 해운대, 제주시"
        )
        
        # 검색 결과
        if search_query:
            results = search_location(search_query)
            
            if results:
                st.write(f"🔍 검색 결과: {len(results)}개")
                selected_location = st.selectbox(
                    "지역을 선택하세요",
                    options=results,
                    label_visibility="collapsed"
                )
            else:
                st.warning("검색 결과가 없습니다.")
                st.info("💡 다른 키워드로 검색해보세요:\n- 시/도 + 구/군 (예: 서울 강남구)\n- 시 이름 (예: 춘천시)")
                selected_location = None
        else:
            st.info("💡 지역명을 입력하고 검색해주세요\n\n예시:\n- 서울 강남구\n- 부산 해운대구\n- 제주시")
            selected_location = None
        
        st.markdown("---")
        
        # 인기 지역 바로가기
        with st.expander("🔥 인기 지역 바로가기"):
            popular_locations = [
                '서울 강남구',
                '서울 종로구',
                '부산 해운대구',
                '경기 성남 분당구',
                '인천 연수구',
                '제주 제주시',
            ]
            for loc in popular_locations:
                if st.button(loc, key=f"popular_{loc}", use_container_width=True):
                    st.session_state['selected_location'] = loc
                    st.rerun()
    
    # 세션 상태에서 선택된 지역 가져오기
    if 'selected_location' in st.session_state and not search_query:
        selected_location = st.session_state['selected_location']
    
    # 날씨 조회
    if selected_location:
        nx, ny = LOCATION_COORDS[selected_location]
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔍 날씨 조회", use_container_width=True, type="primary"):
                with st.spinner(f"{selected_location} 날씨 정보를 가져오는 중..."):
                    weather_api = WeatherAPI(api_key)
                    weather_data, error = weather_api.get_ultra_short_realtime(nx, ny)
                    
                    if error:
                        st.error(f"❌ {error}")
                    elif not weather_data:
                        st.error("날씨 정보를 가져올 수 없습니다.")
                    else:
                        st.session_state['weather_data'] = weather_data
                        st.session_state['location_name'] = selected_location
    
    # 날씨 정보 표시
    if 'weather_data' in st.session_state:
        weather_data = st.session_state['weather_data']
        location_name = st.session_state.get('location_name', '')
        
        st.markdown("---")
        st.subheader(f"📍 {location_name}")
        st.caption(f"🕐 발표시각: {weather_data['base_date']} {weather_data['base_time']}")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            temp = weather_data['temperature']
            if temp is not None:
                st.metric(label="🌡️ 기온", value=f"{temp}°C")
            else:
                st.metric(label="🌡️ 기온", value="데이터 없음")
        
        with col2:
            humidity = weather_data['humidity']
            if humidity is not None:
                st.metric(label="💦 습도", value=f"{humidity}%")
            else:
                st.metric(label="💦 습도", value="데이터 없음")
        
        with col3:
            wind_speed = weather_data['wind_speed']
            if wind_speed is not None:
                st.metric(label="💨 풍속", value=f"{wind_speed} m/s")
            else:
                st.metric(label="💨 풍속", value="데이터 없음")
        
        with col4:
            pty = weather_data['precipitation_type']
            st.metric(label="💧 강수형태", value=pty if pty else "없음")
        
        if weather_data['rainfall'] and weather_data['rainfall'] > 0:
            st.info(f"🌧️ **1시간 강수량:** {weather_data['rainfall']}mm")
        
        with st.expander("📊 상세 정보"):
            detail_col1, detail_col2 = st.columns(2)
            
            with detail_col1:
                st.write("**기본 정보**")
                st.write(f"- 기온: {weather_data['temperature']}°C")
                st.write(f"- 습도: {weather_data['humidity']}%")
                st.write(f"- 강수형태: {weather_data['precipitation_type']}")
            
            with detail_col2:
                st.write("**바람 정보**")
                st.write(f"- 풍속: {weather_data['wind_speed']} m/s")
                st.write(f"- 풍향: {weather_data['wind_direction']}°")
                if weather_data['rainfall']:
                    st.write(f"- 강수량: {weather_data['rainfall']}mm")


if __name__ == "__main__":
    main()