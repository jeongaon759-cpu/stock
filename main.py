import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="국내 대형주 주가 분석",
    page_icon="📈",
    layout="wide"
)

st.title("📈 삼성전자 · LG · 한화 · SK하이닉스 주가 분석")
st.caption("최근 1년 주가 데이터 기반")

# 종목 설정
stocks = {
    "삼성전자": "005930.KS",
    "LG": "003550.KS",
    "한화": "000880.KS",
    "SK하이닉스": "000660.KS"
}

end_date = datetime.today()
start_date = end_date - timedelta(days=365)

@st.cache_data
def load_data():
    df = yf.download(
        list(stocks.values()),
        start=start_date,
        end=end_date,
        auto_adjust=True,
        progress=False
    )["Close"]

    df.columns = stocks.keys()
    return df

try:
    data = load_data()

    # 정규화
    normalized = data / data.iloc[0] * 100

    st.subheader("📊 최근 1년 수익률 비교")

    fig = go.Figure()

    for col in normalized.columns:
        fig.add_trace(
            go.Scatter(
                x=normalized.index,
                y=normalized[col],
                mode="lines",
                name=col,
                hovertemplate=
                "<b>%{fullData.name}</b><br>" +
                "날짜: %{x|%Y-%m-%d}<br>" +
                "지수: %{y:.2f}<extra></extra>"
            )
        )

    fig.update_layout(
        height=650,
        hovermode="x unified",
        xaxis_title="날짜",
        yaxis_title="시작일=100",
        legend_title="종목",
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🏆 최근 1년 성과")

    returns = ((data.iloc[-1] / data.iloc[0]) - 1) * 100
    returns = returns.sort_values(ascending=False)

    result_df = pd.DataFrame({
        "종목": returns.index,
        "1년 수익률(%)": returns.values.round(2)
    })

    st.dataframe(
        result_df,
        use_container_width=True,
        hide_index=True
    )

    winner = returns.idxmax()

    st.success(
        f"최근 1년 동안 가장 높은 수익률을 기록한 종목은 **{winner}** "
        f"({returns.max():.2f}%) 입니다."
    )

    st.subheader("📋 최신 종가")

    latest_prices = pd.DataFrame({
        "종목": data.columns,
        "종가(원)": [f"{int(v):,}" for v in data.iloc[-1]]
    })

    st.dataframe(
        latest_prices,
        use_container_width=True,
        hide_index=True
    )

except Exception as e:
    st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")
