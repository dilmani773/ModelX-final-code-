import streamlit as st
import pandas as pd
import plotly.express as px
import time
from datetime import datetime

# Import your custom modules
from src.data_fusion import create_labeled_dataset
from src.news_classifier import NewsRiskMonitor
from src.live_feed import fetch_live_news

# --- 1. APP CONFIGURATION (Industrial Dark Mode) ---
st.set_page_config(
    page_title="ModelX | Risk Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. CUSTOM CSS (FIXED FOR DARK THEME & LAYOUT) ---
st.markdown("""
    <style>
    /* Metric Cards - Dark Theme Fix */
    div[data-testid="stMetric"] {
        background-color: #262730;
        border: 1px solid #464b59;
        padding: 15px;
        border-radius: 8px;
        color: white;
    }
    div[data-testid="stMetricValue"] { color: white !important; }
    div[data-testid="stMetricLabel"] { color: #d0d0d0 !important; }
    
    /* Top padding fix */
    .block-container {padding-top: 2rem;}
    
    /* Progress bar color in table */
    div[data-testid="stColumnConfig"] { color: white; }
    
    /* Center charts */
    div[data-testid="stPlotlyChart"] {
        display: flex;
        justify-content: center;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. BACKEND ENGINE (Hidden & Cached) ---
@st.cache_resource(show_spinner=False)
def get_engine():
    labeled_data = create_labeled_dataset()
    bot = NewsRiskMonitor()
    bot.train(labeled_data)
    return bot

# Initialize Engine
try:
    model_engine = get_engine()
    system_status = "ONLINE"
    status_color = "green"
except Exception as e:
    model_engine = None
    system_status = "OFFLINE"
    status_color = "red"

# --- 4. SIDEBAR ---
with st.sidebar:
    st.title("🛡️ ModelX Intelligence")
    st.markdown("---")
    st.markdown(f"**System Status:** :{status_color}[{system_status}]")
    st.markdown(f"**Model:** v1.0.4 (Hybrid/LogReg)")
    st.markdown(f"**Data Source:** Live RSS Stream")
    st.markdown("---")
    st.markdown(f"**Last Updated:**\n`{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`")
    st.markdown("---")
    auto_refresh = st.toggle("Enable Auto-Refresh (60s)", value=False)
    if st.button("🔄 Force Refresh Data", type="primary"):
        st.rerun()

# --- 5. MAIN DASHBOARD ---

# A. Header
st.title("🇱🇰 National Economic Risk Monitor")
st.caption("Real-time NLP analysis of incoming market signals & disaster indicators.")
st.markdown("---")

# B. Data Processing
try:
    live_df = fetch_live_news()
    
    if not live_df.empty:
        # Prediction
        headlines = live_df['headline'].tolist()
        preds_df = model_engine.predict_live_news(headlines)
        full_df = pd.merge(live_df, preds_df, left_on='headline', right_on='Headline')
        
        # KPIs
        total_news = len(full_df)
        risk_news = full_df[full_df['Prediction'] == 'HIGH RISK'].shape[0]
        risk_percentage = int((risk_news / total_news) * 100) if total_news > 0 else 0
        
        if risk_percentage > 50:
            threat_label = "CRITICAL"
            delta_color = "inverse"
        elif risk_percentage > 20:
            threat_label = "ELEVATED"
            delta_color = "off"
        else:
            threat_label = "STABLE"
            delta_color = "normal"

        # --- C. METRIC CARDS ---
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Overall Threat Level", threat_label, f"{risk_percentage}% Risk Density", delta_color=delta_color)
        kpi2.metric("Signals Processed", f"{total_news}", "+5 New")
        kpi3.metric("High Risk Alerts", f"{risk_news}", "Requires Attention" if risk_news > 0 else "Normal", delta_color="inverse")
        kpi4.metric("API Latency", "120ms", "Optimal")

        st.markdown("---") # Separator

        # --- D. LIVE FEED (FULL WIDTH) ---
        # Moving the table to the main section allows it to expand fully
        st.subheader("📰 Live Intelligence Feed")
        
        # Prepare Table
        view_df = full_df[['timestamp', 'Headline', 'Prediction', 'Risk Score']].copy()
        
        # 1. Float Conversion Fix
        try:
            view_df['Risk Score'] = view_df['Risk Score'].astype(str).str.rstrip('%').astype(float)
        except:
            view_df['Risk Score'] = 0.0

        # 2. Add Icons
        view_df['Prediction'] = view_df['Prediction'].apply(
            lambda x: "🔴 HIGH RISK" if x == 'HIGH RISK' else "🟢 NORMAL"
        )

        # Styled Table - Full Width
        st.dataframe(
            view_df,
            column_config={
                "timestamp": st.column_config.TimeColumn("Time", format="HH:mm"),
                # Large width helps with long headlines
                "Headline": st.column_config.TextColumn("Headline", width="large"), 
                "Prediction": st.column_config.TextColumn("AI Assessment", width="medium"),
                "Risk Score": st.column_config.ProgressColumn(
                    "Confidence", 
                    format="%.1f%%", 
                    min_value=0, 
                    max_value=100
                )
            },
            use_container_width=True, # THIS IS KEY: Stretches table to fill screen
            hide_index=True
        )

        # --- E. VISUALIZATION (BOTTOM SECTION) ---
        st.markdown("---")
        col_chart, col_context = st.columns(2)

        with col_chart:
            st.subheader("📊 Signal Distribution")
            if total_news > 0:
                fig = px.pie(full_df, names='Prediction', 
                             color='Prediction',
                             color_discrete_map={'HIGH RISK':'#FF4B4B', 'NORMAL':'#00CC96'},
                             hole=0.5)
                
                fig.update_traces(textposition='inside', textinfo='percent+label', textfont_color="white")
                fig.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0), height=250)
                
                st.plotly_chart(fig, use_container_width=True)

        with col_context:
            st.subheader("💡 Analyst Context")
            st.info(f"""
            **Current Status: {threat_label}**
            
            The AI model has detected **{risk_news} high-risk signals** out of {total_news} total reports.
            
            **Risk Factors Monitored:**
            - 🌊 Flood / Reservoir Overflow (Physical Risk)
            - 📉 Currency / Inflation Shocks (Financial Risk)
            - 🤝 Foreign Aid Requests (Sovereign Stability)
            """)

    else:
        st.warning("No data received from feed.")

except Exception as e:
    st.error(f"System Error: {e}")

if auto_refresh:
    time.sleep(60)
    st.experimental_rerun()