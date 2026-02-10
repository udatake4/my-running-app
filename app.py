import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

# --- ページ設定 ---
st.set_page_config(page_title="Marathon Training Manager", layout="wide")

# --- ダミーデータの生成 (初期表示用) ---
def generate_dummy_data():
    # 閾値ペースとVO2Maxの推移
    dates = pd.date_range(end=datetime.today(), periods=12, freq='W')
    threshold_paces = [4.30 - (i * 0.01) + random.uniform(-0.02, 0.02) for i in range(12)] # 少しずつ速くなる
    vo2max_values = [48 + (i * 0.2) + random.uniform(-0.5, 0.5) for i in range(12)]
    
    df_metrics = pd.DataFrame({
        "Date": dates,
        "Threshold Pace (min/km)": threshold_paces,
        "VO2 Max": vo2max_values
    })

    # 月間走行距離
    months = pd.date_range(end=datetime.today(), periods=12, freq='ME')
    distances = [random.randint(150, 300) for _ in range(12)]
    df_monthly = pd.DataFrame({"Month": months, "Distance (km)": distances})

    return df_metrics, df_monthly

# --- セッション状態の初期化 ---
if 'user_profile' not in st.session_state:
    st.session_state['user_profile'] = {
        "name": "ランナー",
        "birth_date": datetime(1980, 1, 1),
        "target_race": {"name": "湘南国際マラソン", "date": datetime(2026, 12, 6), "goal_time": "3:15:00"},
        "coros_prediction": "3:25:00"
    }

# --- アプリのメイン構造 ---
st.title("🏃‍♂️ Marathon Training Dashboard")
st.markdown("科学的トレーニングに基づく進捗管理とフィードバック")

# タブの作成
tab1, tab2, tab3, tab4 = st.tabs(["📊 ダッシュボード", "📅 練習スケジュール", "⌚ ランニングデータ", "👤 プロフィール"])

# ==========================================
# 1. ダッシュボード (Dashboard)
# ==========================================
with tab1:
    st.header("Current Status & Goals")
    
    # 目標と予測の比較
    col1, col2, col3 = st.columns(3)
    target = st.session_state['user_profile']['target_race']
    
    with col1:
        st.metric(label="目標大会", value=target["name"], delta=f"開催日: {target['date'].strftime('%Y-%m-%d')}")
    
    with col2:
        # タイム文字列を分に変換して比較する簡易ロジック（本来はもっと厳密にやる）
        st.metric(label="目標タイム", value=target["goal_time"])
        
    with col3:
        st.metric(label="COROS予測タイム", value=st.session_state['user_profile']['coros_prediction'], delta="-10分 (目標まで)", delta_color="inverse")

    st.divider()

    # グラフ描画
    df_metrics, df_monthly = generate_dummy_data()
    
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("VO2Max & 閾値ペース推移 (12週)")
        # 2軸グラフの作成
        fig_dual = go.Figure()
        fig_dual.add_trace(go.Scatter(x=df_metrics["Date"], y=df_metrics["VO2 Max"], name="VO2 Max", line=dict(color='firebrick', width=3)))
        fig_dual.add_trace(go.Scatter(x=df_metrics["Date"], y=df_metrics["Threshold Pace (min/km)"], name="閾値ペース", yaxis="y2", line=dict(color='royalblue', width=3)))
        
        fig_dual.update_layout(
            yaxis=dict(title="VO2 Max"),
            yaxis2=dict(title="ペース (min/km)", overlaying="y", side="right", range=[5.0, 3.5]), # ペースは数値が小さい方が速いので反転気味に
            margin=dict(l=0, r=0, t=30, b=0)
        )
        st.plotly_chart(fig_dual, use_container_width=True)

    with c2:
        st.subheader("月間走行距離 (過去1年)")
        fig_bar = px.bar(df_monthly, x="Month", y="Distance (km)", text_auto=True)
        fig_bar.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # ゾーン分布（円グラフ）
    st.subheader("過去4週間の強度ゾーン分布")
    z_col1, z_col2 = st.columns(2)
    with z_col1:
        pace_zones = pd.DataFrame({'Zone': ['E (Easy)', 'M (Marathon)', 'T (Threshold)', 'I (Interval)', 'R (Rep)'], 'Value': [60, 20, 10, 5, 5]})
        fig_pie1 = px.pie(pace_zones, values='Value', names='Zone', title='ペースゾーン')
        st.plotly_chart(fig_pie1, use_container_width=True)
    with z_col2:
        hr_zones = pd.DataFrame({'Zone': ['Z1', 'Z2', 'Z3', 'Z4', 'Z5'], 'Value': [50, 30, 10, 8, 2]})
        fig_pie2 = px.pie(hr_zones, values='Value', names='Zone', title='心拍ゾーン')
        st.plotly_chart(fig_pie2, use_container_width=True)


# ==========================================
# 2. 練習スケジュール (Schedule)
# ==========================================
with tab2:
    st.header("Training Schedule")
    
    # 期分けのロジック（簡易版）
    days_to_race = (target['date'] - datetime.today()).days
    current_phase = "基礎構築期" if days_to_race > 120 else "強化期" if days_to_race > 30 else "調整期"
    
    st.info(f"現在は **{current_phase}** です。本番まであと {days_to_race} 日。")

    # 週間スケジュールの生成
    st.subheader("今週のメニュー")
    
    # 編集可能なデータフレームを作成
    today = datetime.today()
    week_dates = [today + timedelta(days=i) for i in range(7)]
    week_days = ["月", "火", "水", "木", "金", "土", "日"]
    
    schedule_data = {
        "日付": [d.strftime('%m/%d') for d in week_dates],
        "曜日": [week_days[d.weekday()] for d in week_dates],
        "メニュー": ["Jog 60min", "インターバル 1km x 5", "Jog 40min", "完全休養", "ペース走 10km", "LSD 120min", "完全休養"],
        "設定ペース": ["6:00/km", "4:15/km", "6:30/km", "-", "4:50/km", "6:30/km", "-"],
        "完了": [False] * 7
    }
    df_schedule = pd.DataFrame(schedule_data)
    
    # データエディタでユーザーが編集可能にする
    edited_df = st.data_editor(
        df_schedule,
        column_config={
            "完了": st.column_config.CheckboxColumn("完了", help="練習が終わったらチェック"),
            "メニュー": st.column_config.SelectboxColumn(
                "メニュー",
                options=["完全休養", "Jog", "LSD", "ペース走", "インターバル", "レペティション"],
                required=True
            )
        },
        hide_index=True,
        num_rows="fixed"
    )
    
    st.caption("※メニューをクリックすると編集できます。")

# ==========================================
# 3. ランニングデータ (Running Data)
# ==========================================
with tab3:
    st.header("Import Data")
    
    upload_col, manual_col = st.columns(2)
    
    with upload_col:
        st.subheader("COROSデータ取り込み")
        uploaded_file = st.file_uploader("COROSアプリのスクリーンショットまたはCSV", type=['png', 'jpg', 'csv'])
        if uploaded_file:
            st.success("ファイルをアップロードしました（※プロトタイプのため解析機能は未実装です）")
            
    with manual_col:
        st.subheader("手動入力")
        with st.form("manual_input"):
            d_date = st.date_input("日付", datetime.today())
            d_dist = st.number_input("距離 (km)", min_value=0.0, step=0.1)
            d_time = st.text_input("時間 (hh:mm:ss)")
            d_hr = st.number_input("平均心拍数", min_value=0)
            submitted = st.form_submit_button("データ追加")
            if submitted:
                st.success(f"{d_date} のデータを追加しました。")

# ==========================================
# 4. プロフィール (Profile)
# ==========================================
with tab4:
    st.header("Runner Profile")
    
    p_col1, p_col2 = st.columns(2)
    
    with p_col1:
        st.text_input("名前", value=st.session_state['user_profile']['name'])
        st.date_input("生年月日", value=st.session_state['user_profile']['birth_date'])
        st.radio("性別", ["男性", "女性"], horizontal=True)
        st.number_input("最大心拍数", value=185)
    
    with p_col2:
        st.subheader("Personal Bests")
        st.text_input("フルマラソン PB", value="3:52:03")
        st.text_input("ハーフマラソン PB", value="1:44:58")
        st.text_input("5000m PB", value="21:45")