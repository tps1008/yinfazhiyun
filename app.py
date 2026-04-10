import streamlit as st
import pandas as pd
import plotly.express as px
import random
from datetime import datetime, timedelta

st.set_page_config(page_title="银发智云数据平台", layout="wide")
st.title("📊 银发智云 - 设备数据智能分析平台")
st.markdown("**实时设备使用监控 · 故障预警 · 效果评估**")

# 初始化数据
if "df" not in st.session_state:
    dates = [datetime.now() - timedelta(days=i) for i in range(7, -1, -1)]
    devices = ["中频治疗仪", "智能康复训练器", "红外理疗仪"]
    data = []
    for d in dates:
        for dev in devices:
            duration = random.randint(30, 180)
            gear = random.randint(1, 5)
            fault = 1 if random.random() < 0.05 else 0
            score = random.randint(60, 95)
            data.append([dev, d.strftime("%Y-%m-%d"), duration, gear, fault, score])
    st.session_state.df = pd.DataFrame(data, columns=["设备", "日期", "使用时长(分钟)", "档位", "是否故障", "恢复评分"])

st.sidebar.header("➕ 模拟设备上报")
device = st.sidebar.selectbox("设备", ["中频治疗仪", "智能康复训练器", "红外理疗仪"])
duration = st.sidebar.slider("使用时长(分钟)", 10, 240, 60)
gear = st.sidebar.slider("档位", 1, 5, 3)
fault = st.sidebar.checkbox("发生故障")
score = st.sidebar.slider("恢复评分", 0, 100, 75)

if st.sidebar.button("📤 上报新数据"):
    new_row = pd.DataFrame({
        "设备": [device],
        "日期": [datetime.now().strftime("%Y-%m-%d")],
        "使用时长(分钟)": [duration],
        "档位": [gear],
        "是否故障": [1 if fault else 0],
        "恢复评分": [score]
    })
    st.session_state.df = pd.concat([st.session_state.df, new_row], ignore_index=True)
    st.sidebar.success("数据已上报，图表已更新")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 使用时长趋势")
    daily = st.session_state.df.groupby("日期")["使用时长(分钟)"].sum().reset_index()
    fig1 = px.line(daily, x="日期", y="使用时长(分钟)", markers=True)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("⚠️ 故障预警")
    fault_data = st.session_state.df[st.session_state.df["是否故障"] == 1]
    if len(fault_data) > 0:
        st.warning(f"发现 {len(fault_data)} 条故障记录")
        st.dataframe(fault_data[["设备", "日期", "档位"]])
    else:
        st.success("当前无故障")

with col2:
    st.subheader("📊 设备使用排行")
    usage = st.session_state.df.groupby("设备")["使用时长(分钟)"].sum().sort_values(ascending=False)
    fig2 = px.bar(x=usage.index, y=usage.values, labels={"x": "设备", "y": "总时长"})
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("💚 平均恢复评分")
    avg_score = st.session_state.df["恢复评分"].mean()
    st.metric("综合评分", f"{avg_score:.1f} 分")

st.subheader("📋 最新设备日志")
st.dataframe(st.session_state.df.tail(10))