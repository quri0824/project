import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# --- 페이지 설정 ---
st.set_page_config(page_title="공공데이터 분석 대시보드", layout="wide")

# 한글 폰트 설정 (Windows/Mac 공용 - 기본 폰트 사용 시 깨짐 방지)
plt.rcParams['font.family'] = 'Malgun Gothic' # Windows 기준
plt.rcParams['axes.unicode_minus'] = False

# --- DB 연결 함수 ---
def get_query_result(query):
    conn = sqlite3.connect('project.db')
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# --- 사이드바 네비게이션 ---
st.sidebar.title("📊 분석 리포트")
page = st.sidebar.radio("페이지 이동", ["축제 현황", "젠트리피케이션 문제", "세금 효율성 분석"])

# --- 페이지 1: 축제 현황 ---
if page == "축제 현황":
    st.title("🎡 축제 현황 및 관광 패턴 분석")
    
    # 1. 산점도 및 요약 카드 데이터 쿼리
    query1 = """
    SELECT year, festival_name, visitor_inflow_rate, consumption_index, concentration_rate
    FROM festival_data
    WHERE year BETWEEN 2022 AND 2024
    """
    df_fest = get_query_result(query1)
    df_2024 = df_fest[df_fest['year'] == 2024]
    
    # 사분면 구분을 위한 중앙값 계산
    mx = df_2024['visitor_inflow_rate'].median()
    my = df_2024['consumption_index'].median()

    # 색상 분류 함수
    def get_color(row):
        if row['visitor_inflow_rate'] >= mx and row['consumption_index'] < my:
            return '당일치기형'
        elif row['visitor_inflow_rate'] >= mx and row['consumption_index'] >= my:
            return '체류형'
        else:
            return '외부유입 낮음'

    df_2024['type'] = df_2024.apply(get_color, axis=1)
    color_map = {'당일치기형': '#D85A30', '체류형': '#1D9E75', '외부유입 낮음': '#378ADD'}

    # 시각화 1: 산점도 + 요약 카드 통합
    fig, (ax_cards, ax_scatter) = plt.subplots(2, 1, figsize=(10, 12), gridspec_kw={'height_ratios': [1, 5]})
    plt.subplots_adjust(hspace=0.3)

    # 차트 1-1: 요약 카드 (상단)
    ax_cards.axis('off')
    years = [2022, 2023, 2024]
    for i, year in enumerate(years):
        # 각 연도별 당일치기형 개수 계산 로직 (예시)
        count = len(df_fest[(df_fest['year'] == year) & (df_fest['visitor_inflow_rate'] >= mx)]) # 실제 조건에 맞춰 수정 가능
        rect = plt.Rectangle((i*0.3, 0.1), 0.25, 0.8, facecolor='#f5f5f5', edgecolor='#D85A30' if year == 2024 else '#cccccc', linewidth=2 if year == 2024 else 1)
        ax_cards.add_patch(rect)
        ax_cards.text(i*0.3 + 0.125, 0.6, f"{year}년 당일치기형", ha='center', fontsize=10, color='gray')
        ax_cards.text(i*0.3 + 0.125, 0.3, f"{count}개", ha='center', fontsize=18, fontweight='bold')

    # 차트 1-2: 산점도
    for t in df_2024['type'].unique():
        subset = df_2024[df_2024['type'] == t]
        ax_scatter.scatter(subset['visitor_inflow_rate'], subset['consumption_index'], 
                           s=subset['concentration_rate']*10, c=color_map[t], label=t, alpha=0.7)
    
    ax_scatter.axvline(mx, color='gray', linestyle='--', linewidth=1)
    ax_scatter.axhline(my, color='gray', linestyle='--', linewidth=1)
    ax_scatter.set_title("2024년 축제기간 기준 · 점 크기 = 축제지 집중률", loc='left', pad=15, fontsize=10)
    ax_scatter.set_xlabel("외부방문자 유입률 (%)")
    ax_scatter.set_ylabel("관광소비 지수 (%)")
    ax_scatter.legend(loc='upper right')
    
    st.subheader("차트 1. 관광 패턴 산점도")
    st.pyplot(fig)
    
    with st.expander("사용한 SQL 및 인사이트"):
        st.code(query1)
        st.write("① 인사이트: (이곳에 내용을 입력하세요)")

    # 2. 업종별 소비액 가로 막대 차트
    query2 = "SELECT industry, amount FROM spending_data WHERE year = 2024 ORDER BY amount DESC"
    df_spend = get_query_result(query2)
    
    fig2, ax2 = plt.subplots(figsize=(10, 6))
    colors = ['#D85A30' if x == '숙박업' else '#cccccc' for x in df_spend['industry']]
    sns.barplot(data=df_spend, x='industry', y='amount', palette=colors, ax=ax2)
    ax2.set_title("업종별 소비액 구성 (2024년, 단위: 천원)", loc='left', fontsize=10)
    
    st.subheader("차트 2. 업종별 소비액")
    st.pyplot(fig2)
    
    with st.expander("사용한 SQL 및 인사이트"):
        st.code(query2)
        st.write("② 인사이트: (이곳에 내용을 입력하세요)")

# --- 페이지 2: 젠트리피케이션 문제 ---
elif page == "젠트리피케이션 문제":
    st.title("🏚️ 젠트리피케이션 및 상권 변화 분석")

    # 데이터 매핑 및 계산 (실제 구현 시 join 쿼리 사용)
    query3 = """
    SELECT market_name, 
           MAX(CASE WHEN year_quarter = '2024 Q2' THEN vacancy_rate END) - MAX(CASE WHEN year_quarter = '2022 Q1' THEN vacancy_rate END) as vacancy_diff,
           MAX(CASE WHEN year_quarter = '2024 Q2' THEN rent_per_sqm END) - MAX(CASE WHEN year_quarter = '2022 Q1' THEN rent_per_sqm END) as rent_diff,
           AVG(visitor_inflow) as avg_inflow
    FROM gentrification_data
    GROUP BY market_name
    """
    df_gent = get_query_result(query3)
    
    # 실험군/대조군 분류
    exp_group = ['춘천명동', '보령문화의전당', '서산터미널', '천안역', '천안종합버스터미널', '김제시장', '목포구도심', '하당신도심', '문경점촌흥덕', '안동구도심', '영주중앙', '김해시청/동상시장', '밀양원도심/삼문동', '활천동', '광양사거리', '노형오거리', '중앙사거리']
    df_gent['group'] = df_gent['market_name'].apply(lambda x: '축제 상권' if x in exp_group else '일반 상권')
    
    # 요약 카드 (평균값 계산)
    avg_v = df_gent[df_gent['group']=='축제 상권']['vacancy_diff'].mean()
    avg_r = df_gent[df_gent['group']=='축제 상권']['rent_diff'].mean()

    # 시각화 1: 산점도 및 카드
    fig3, (ax_c, ax_s) = plt.subplots(2, 1, figsize=(10, 10), gridspec_kw={'height_ratios': [1, 5]})
    ax_c.axis('off')
    for i, (label, val, unit) in enumerate([("공실률 변화량(평균)", avg_v, "%p"), ("임대료 변화량(평균)", avg_r, "천원/㎡")]):
        rect = plt.Rectangle((i*0.5, 0.1), 0.4, 0.8, facecolor='#f5f5f5', edgecolor='#D85A30', linewidth=1)
        ax_c.add_patch(rect)
        ax_c.text(i*0.5 + 0.2, 0.6, label, ha='center', color='gray')
        ax_c.text(i*0.5 + 0.2, 0.3, f"{val:+.2f}{unit}", ha='center', fontsize=18, fontweight='bold')

    sns.scatterplot(data=df_gent, x='vacancy_diff', y='rent_diff', hue='group', size='avg_inflow', 
                    palette={'축제 상권': '#D85A30', '일반 상권': '#1D9E75'}, ax=ax_s)
    ax_s.axvline(df_gent['vacancy_diff'].median(), linestyle='--', color='gray')
    ax_s.axhline(df_gent['rent_diff'].median(), linestyle='--', color='gray')
    ax_s.set_title("2024년 축제기간 기준 · 점 크기 = 외부방문자 유입", loc='left', fontsize=10)
    
    st.subheader("차트 1. 상권 변화 산점도")
    st.pyplot(fig3)

    # 시각화 2: 예산 통제 분석 (Subplots)
    # (예산 데이터가 포함된 쿼리 가정)
    query4 = "SELECT market_name, budget_avg, vacancy_diff, rent_diff, group_type FROM budget_analysis_view"
    # 실제 환경에서는 복잡한 JOIN 쿼리가 들어갑니다.
    
    fig4, (ax4_1, ax4_2) = plt.subplots(1, 2, figsize=(12, 5))
    for ax, y_col, y_label in zip([ax4_1, ax4_2], ['vacancy_diff', 'rent_diff'], ['공실률 변화량 (%p)', '임대료 변화량 (천원/㎡)']):
        sns.scatterplot(data=df_gent, x='avg_inflow', y=y_col, hue='group', 
                        palette={'축제 상권': '#D85A30', '일반 상권': '#1D9E75'}, ax=ax)
        for i in range(len(df_gent)):
            ax.text(df_gent['avg_inflow'][i], df_gent[y_col][i], df_gent['market_name'][i], fontsize=8)
        ax.set_ylabel(y_label)
        ax.set_xlabel("지자체 예산 규모 (억원)")
    
    st.subheader("차트 2. 지자체 예산 통제 시 상권 변화 검증")
    st.pyplot(fig4)

# --- 페이지 3: 세금 효율성 분석 ---
elif page == "세금 효율성 분석":
    st.title("💰 세금 효율성 및 재무 건전성 분석")

    # 차트 1: 세금 회수율
    query5 = """
    SELECT festival_name, 
           CASE WHEN total_cost > 0 THEN (revenue * 1.0 / total_cost) * 100 ELSE 0 END as recovery_rate
    FROM tax_data
    WHERE year = 2024 AND total_cost > 0
    ORDER BY recovery_rate DESC
    """
    df_tax = get_query_result(query5)
    
    def get_bar_color(val):
        if val >= 20: return '#1D9E75'
        elif val >= 10: return '#378ADD'
        elif val >= 1: return '#F9AD12'
        else: return '#D85A30'

    df_tax['color'] = df_tax['recovery_rate'].apply(get_bar_color)
    
    fig5, ax5 = plt.subplots(figsize=(10, 8))
    ax5.barh(df_tax['festival_name'], df_tax['recovery_rate'], color=df_tax['color'])
    ax5.set_title("축제별 세금 회수율 (2024)", loc='left')
    
    st.subheader("차트 1. 축제별 세금 회수율")
    st.pyplot(fig5)

    # 차트 2: 순원가 추이
    query6 = """
    SELECT festival_name, year, net_cost
    FROM tax_data
    WHERE festival_name IN (SELECT festival_name FROM tax_data GROUP BY festival_name HAVING COUNT(DISTINCT year) = 3)
    AND total_cost > 0
    ORDER BY festival_name, year
    """
    df_trend = get_query_result(query6)
    
    fig6, ax6 = plt.subplots(figsize=(10, 6))
    for name in df_trend['festival_name'].unique():
        subset = df_trend[df_trend['festival_name'] == name]
        costs = subset['net_cost'].values
        
        if all(x < y for x, y in zip(costs, costs[1:])): # 연속 증가
            color, ls, lw = 'red', '-', 2
        elif all(x > y for x, y in zip(costs, costs[1:])): # 연속 감소
            color, ls, lw = 'green', '-', 2
        else: # 혼재
            color, ls, lw = 'grey', '--', 1
            
        ax6.plot(subset['year'].astype(str), subset['net_cost'], label=name, color=color, linestyle=ls, linewidth=lw)
    
    ax6.set_ylabel("순원가 (백만원)")
    # 범례가 너무 많으면 그래프를 가리므로 상위 몇 개만 표시하거나 밖으로 뺍니다.
    ax6.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
    
    st.subheader("차트 2. 축제별 순원가 추이 (2022-2024)")
    st.pyplot(fig6)