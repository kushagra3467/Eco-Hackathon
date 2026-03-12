"""
AirSentinel — Hyper-Local Predictive Air Quality Intelligence Engine
"Know the air before you breathe it."
"""

import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import st_folium
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import json
import warnings
warnings.filterwarnings('ignore')

from utils.aqi_engine import AQIEngine
from utils.health_advisor import HealthAdvisor
from utils.govt_guidelines import GovtGuidelines
from utils.data_fetcher import DataFetcher
from utils.district_data import INDIA_DISTRICTS

st.set_page_config(
    page_title="AirSentinel — Air Quality Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== GLOBAL CSS =====
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
    --bg-primary: #0a0f1e;
    --bg-card: #0f1729;
    --bg-glass: rgba(255,255,255,0.04);
    --accent-cyan: #00d4ff;
    --accent-green: #00ff88;
    --accent-red: #ff3860;
    --accent-orange: #ff9f43;
    --accent-purple: #a855f7;
    --text-primary: #e8f4fd;
    --text-muted: #7a8fa6;
    --border: rgba(0, 212, 255, 0.15);
}

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: var(--bg-primary);
    color: var(--text-primary);
}

.stApp { background: linear-gradient(135deg, #0a0f1e 0%, #0d1b2a 50%, #0a0f1e 100%); }

.sentinel-header {
    background: linear-gradient(135deg, rgba(0,212,255,0.1), rgba(168,85,247,0.1));
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}

.sentinel-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(0,212,255,0.05) 0%, transparent 70%);
    animation: pulse 4s ease-in-out infinite;
}

@keyframes pulse {
    0%, 100% { transform: scale(1); opacity: 0.5; }
    50% { transform: scale(1.1); opacity: 1; }
}

.aqi-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin: 0.5rem 0;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.aqi-card:hover {
    border-color: var(--accent-cyan);
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0,212,255,0.15);
}

.aqi-value-display {
    font-family: 'JetBrains Mono', monospace;
    font-size: 3.5rem;
    font-weight: 600;
    line-height: 1;
}

.status-good { color: #00ff88; }
.status-satisfactory { color: #a8ff3e; }
.status-moderate { color: #ffd700; }
.status-poor { color: #ff9f43; }
.status-very-poor { color: #ff6b6b; }
.status-severe { color: #ff3860; }
.status-hazardous { color: #c0392b; }

.metric-chip {
    display: inline-block;
    background: rgba(0,212,255,0.1);
    border: 1px solid rgba(0,212,255,0.3);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--accent-cyan);
    margin: 2px;
}

.alert-critical {
    background: rgba(255, 56, 96, 0.1);
    border-left: 4px solid #ff3860;
    border-radius: 8px;
    padding: 1rem;
    margin: 0.5rem 0;
}

.alert-warning {
    background: rgba(255, 159, 67, 0.1);
    border-left: 4px solid #ff9f43;
    border-radius: 8px;
    padding: 1rem;
    margin: 0.5rem 0;
}

.alert-safe {
    background: rgba(0, 255, 136, 0.1);
    border-left: 4px solid #00ff88;
    border-radius: 8px;
    padding: 1rem;
    margin: 0.5rem 0;
}

.measure-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 1rem;
    margin: 0.4rem 0;
    font-size: 0.9rem;
}

.govt-badge {
    background: linear-gradient(135deg, #1a3a4a, #0d2233);
    border: 1px solid rgba(0,212,255,0.3);
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin: 0.3rem 0;
    font-size: 0.85rem;
}

.live-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(0,255,136,0.15);
    border: 1px solid rgba(0,255,136,0.4);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.75rem;
    color: #00ff88;
    font-family: 'JetBrains Mono', monospace;
}

.live-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #00ff88;
    animation: blink 1.5s ease-in-out infinite;
}

@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.2; }
}

.forecast-bar {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}

.pollutant-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin: 1rem 0;
}

.pollutant-item {
    background: rgba(255,255,255,0.03);
    border-radius: 8px;
    padding: 10px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.06);
}

div[data-testid="stSidebarNav"] { display: none; }

.stSelectbox label, .stSlider label, .stRadio label {
    color: var(--text-muted) !important;
    font-size: 0.85rem !important;
}

.stMetric {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem;
}

footer { display: none; }
</style>
""", unsafe_allow_html=True)


# ===== INIT =====
@st.cache_resource
def init_engine():
    engine = AQIEngine()
    engine.train()
    return engine

@st.cache_resource
def init_fetcher():
    return DataFetcher()

engine = init_engine()
fetcher = init_fetcher()
advisor = HealthAdvisor()
guidelines = GovtGuidelines()


# ===== SIDEBAR =====
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0;'>
        <div style='font-size:2rem;'>🛡️</div>
        <div style='font-size:1.3rem; font-weight:700; color:#00d4ff;'>AirSentinel</div>
        <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px;'>AIR QUALITY INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio("Navigate", [
        "🏠 Dashboard",
        "🗺️ District Map",
        "🔮 Predict & Forecast",
        "⚕️ Health Advisor",
        "📋 Govt Guidelines",
        "📊 Analytics",
        "⚠️ Alert Center"
    ], label_visibility="collapsed")

    st.markdown("---")

    st.markdown("### 📍 Set Location")
    state = st.selectbox("State", sorted(list(INDIA_DISTRICTS.keys())), index=10)
    district = st.selectbox("District", sorted(INDIA_DISTRICTS[state]))

    st.markdown("---")
    st.markdown(f"""
    <div class='live-badge'>
        <div class='live-dot'></div>
        LIVE DATA ACTIVE
    </div>
    <div style='margin-top:8px; font-size:0.7rem; color:#7a8fa6;'>
        Updated: {datetime.now().strftime('%H:%M:%S')}
    </div>
    """, unsafe_allow_html=True)


# ===== PAGE: DASHBOARD =====
if page == "🏠 Dashboard":
    # Header
    st.markdown(f"""
    <div class='sentinel-header'>
        <div style='display:flex; justify-content:space-between; align-items:center;'>
            <div>
                <div style='font-size:0.75rem; letter-spacing:3px; color:#7a8fa6; text-transform:uppercase;'>AirSentinel Intelligence Engine</div>
                <div style='font-size:2rem; font-weight:700; color:#00d4ff; margin:4px 0;'>Air Quality Dashboard</div>
                <div style='font-size:0.9rem; color:#7a8fa6;'>{district}, {state} · India</div>
            </div>
            <div class='live-badge'>
                <div class='live-dot'></div>
                LIVE
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Fetch current AQI data
    current_data = fetcher.get_current_aqi(district, state)
    aqi_val = current_data['aqi']
    category = engine.categorize(aqi_val)
    color_class = engine.get_color_class(category)

    # Top metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class='aqi-card'>
            <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px; text-transform:uppercase;'>Current AQI</div>
            <div class='aqi-value-display {color_class}' style='margin:8px 0;'>{aqi_val}</div>
            <div style='font-size:0.9rem; font-weight:600;'>{category}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        pm25 = current_data['pm25']
        pm_status = "🟢" if pm25 < 25 else ("🟡" if pm25 < 60 else "🔴")
        st.markdown(f"""
        <div class='aqi-card'>
            <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px; text-transform:uppercase;'>PM2.5</div>
            <div class='aqi-value-display' style='font-size:2.5rem; color:#a855f7; margin:8px 0;'>{pm25:.1f}</div>
            <div style='font-size:0.85rem; color:#7a8fa6;'>{pm_status} µg/m³ · WHO Limit: 15</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        aqi_24h_change = current_data.get('change_24h', np.random.uniform(-15, 20))
        arrow = "↑" if aqi_24h_change > 0 else "↓"
        change_color = "#ff3860" if aqi_24h_change > 0 else "#00ff88"
        st.markdown(f"""
        <div class='aqi-card'>
            <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px; text-transform:uppercase;'>24h Change</div>
            <div class='aqi-value-display' style='font-size:2.5rem; color:{change_color}; margin:8px 0;'>{arrow}{abs(aqi_24h_change):.0f}</div>
            <div style='font-size:0.85rem; color:#7a8fa6;'>AQI units since yesterday</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        forecast_aqi = engine.predict_next_24h(current_data)
        f_category = engine.categorize(forecast_aqi)
        f_color = engine.get_color_class(f_category)
        st.markdown(f"""
        <div class='aqi-card'>
            <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px; text-transform:uppercase;'>24h Forecast</div>
            <div class='aqi-value-display {f_color}' style='font-size:2.5rem; margin:8px 0;'>{forecast_aqi:.0f}</div>
            <div style='font-size:0.85rem; color:#7a8fa6;'>Predicted · {f_category}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("#### 📈 AQI Trend — Last 7 Days")
        trend_data = fetcher.get_7day_trend(district, state)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=trend_data['dates'],
            y=trend_data['aqi'],
            mode='lines+markers',
            line=dict(color='#00d4ff', width=2.5),
            marker=dict(size=6, color='#00d4ff'),
            fill='tozeroy',
            fillcolor='rgba(0,212,255,0.08)',
            name='AQI'
        ))
        # AQI threshold lines
        for threshold, label, color in [(50,'Good','#00ff88'), (100,'Moderate','#ffd700'), (200,'Poor','#ff9f43'), (300,'Very Poor','#ff3860')]:
            fig.add_hline(y=threshold, line_dash="dot", line_color=color, opacity=0.4,
                         annotation_text=label, annotation_font_color=color, annotation_font_size=10)
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#7a8fa6', family='Space Grotesk'),
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)', showgrid=True),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)', showgrid=True),
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

        # Pollutant breakdown
        st.markdown("#### 🧪 Pollutant Breakdown")
        cols = st.columns(6)
        pollutants = [
            ('PM2.5', current_data['pm25'], 25, 'µg/m³'),
            ('PM10', current_data['pm10'], 50, 'µg/m³'),
            ('NO₂', current_data['no2'], 40, 'µg/m³'),
            ('SO₂', current_data['so2'], 20, 'µg/m³'),
            ('CO', current_data['co'], 4, 'mg/m³'),
            ('O₃', current_data['o3'], 100, 'µg/m³'),
        ]
        for i, (name, val, limit, unit) in enumerate(pollutants):
            pct = min(100, (val / (limit * 3)) * 100)
            color = '#00ff88' if val < limit else ('#ff9f43' if val < limit * 2 else '#ff3860')
            with cols[i]:
                st.markdown(f"""
                <div style='text-align:center; padding:10px 5px; background:rgba(255,255,255,0.03); border-radius:8px; border:1px solid rgba(255,255,255,0.06);'>
                    <div style='font-size:0.65rem; color:#7a8fa6; margin-bottom:4px;'>{name}</div>
                    <div style='font-size:1.2rem; font-weight:700; color:{color}; font-family:JetBrains Mono,monospace;'>{val:.1f}</div>
                    <div style='font-size:0.6rem; color:#7a8fa6;'>{unit}</div>
                </div>
                """, unsafe_allow_html=True)

    with col_right:
        st.markdown("#### 🚨 Health Alert")
        health = advisor.get_alert(aqi_val, category)

        alert_class = "alert-critical" if health['level'] == 'critical' else ("alert-warning" if health['level'] == 'warning' else "alert-safe")
        st.markdown(f"""
        <div class='{alert_class}'>
            <div style='font-weight:700; font-size:1rem; margin-bottom:8px;'>{health['icon']} {health['headline']}</div>
            <div style='font-size:0.85rem; color:#bcc8d4;'>{health['summary']}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**Affected Groups**")
        for group in health['affected_groups']:
            st.markdown(f"<div class='metric-chip'>{group}</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### ⏱️ 7-Day Forecast")
        forecast = engine.get_7day_forecast(current_data)
        for day_data in forecast:
            cat = engine.categorize(day_data['aqi'])
            clr = engine.get_hex_color(cat)
            st.markdown(f"""
            <div class='forecast-bar'>
                <div style='width:70px; font-size:0.78rem; color:#7a8fa6;'>{day_data['day']}</div>
                <div style='flex:1; background:rgba(255,255,255,0.05); border-radius:4px; height:8px;'>
                    <div style='width:{min(100, day_data['aqi']/5)}%; height:100%; border-radius:4px; background:{clr};'></div>
                </div>
                <div style='width:40px; text-align:right; font-family:JetBrains Mono,monospace; font-size:0.78rem; color:{clr};'>{day_data['aqi']:.0f}</div>
            </div>
            """, unsafe_allow_html=True)


# ===== PAGE: DISTRICT MAP =====
elif page == "🗺️ District Map":
    st.markdown("## 🗺️ District-Wise AQI Live Map")
    st.markdown(f"*Showing real-time air quality across Indian districts · {datetime.now().strftime('%d %b %Y, %H:%M')}*")

    col1, col2 = st.columns([1, 3])

    with col1:
        map_state = st.selectbox("Filter by State", ["All India"] + sorted(list(INDIA_DISTRICTS.keys())))
        color_by = st.selectbox("Color by", ["AQI", "PM2.5", "PM10", "NO₂"])
        show_labels = st.checkbox("Show labels", value=True)

        st.markdown("#### Legend")
        legend_items = [
            ("#00ff88", "Good (0–50)"),
            ("#a8ff3e", "Satisfactory (51–100)"),
            ("#ffd700", "Moderate (101–150)"),
            ("#ff9f43", "Poor (151–200)"),
            ("#ff6b6b", "Very Poor (201–300)"),
            ("#ff3860", "Severe (301+)"),
        ]
        for color, label in legend_items:
            st.markdown(f"<span style='color:{color};'>●</span> {label}", unsafe_allow_html=True)

    with col2:
        # Generate district map data
        map_data = fetcher.get_all_districts_aqi()

        m = folium.Map(
            location=[22.5, 80.0],
            zoom_start=5,
            tiles="CartoDB dark_matter"
        )

        for district_info in map_data:
            aqi = district_info['aqi']
            cat = engine.categorize(aqi)
            color = engine.get_hex_color(cat)

            folium.CircleMarker(
                location=[district_info['lat'], district_info['lon']],
                radius=max(6, min(18, aqi / 20)),
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                popup=folium.Popup(
                    f"""
                    <div style='font-family:monospace; background:#0a0f1e; color:white; padding:10px; border-radius:8px; min-width:200px;'>
                        <b style='color:{color};'>{district_info['district']}</b><br>
                        <span style='color:#888;'>{district_info['state']}</span><br><br>
                        <b>AQI: {aqi}</b> · {cat}<br>
                        PM2.5: {district_info['pm25']:.1f} µg/m³<br>
                        PM10: {district_info['pm10']:.1f} µg/m³<br>
                        NO₂: {district_info['no2']:.1f} µg/m³
                    </div>
                    """,
                    max_width=220
                ),
                tooltip=f"{district_info['district']}: AQI {aqi}"
            ).add_to(m)

        st_folium(m, height=600, use_container_width=True)


# ===== PAGE: PREDICT & FORECAST =====
elif page == "🔮 Predict & Forecast":
    st.markdown("## 🔮 AQI Prediction Engine")
    st.markdown("*Enter environmental parameters to predict AQI using our Random Forest + LSTM ensemble model*")

    tab1, tab2 = st.tabs(["🎛️ Custom Input", "🏙️ City Lookup"])

    with tab1:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("**🧪 Pollutant Levels**")
            pm25 = st.slider("PM2.5 (µg/m³)", 0.0, 500.0, 55.0, step=0.5)
            pm10 = st.slider("PM10 (µg/m³)", 0.0, 600.0, 90.0, step=0.5)
            no2 = st.slider("NO₂ (µg/m³)", 0.0, 200.0, 40.0, step=0.5)
            so2 = st.slider("SO₂ (µg/m³)", 0.0, 100.0, 20.0, step=0.5)
            co = st.slider("CO (mg/m³)", 0.0, 10.0, 1.2, step=0.1)
            o3 = st.slider("O₃ (µg/m³)", 0.0, 200.0, 50.0, step=0.5)

        with col2:
            st.markdown("**🌦️ Meteorological**")
            temp = st.slider("Temperature (°C)", -10.0, 50.0, 28.0, step=0.5)
            humidity = st.slider("Humidity (%)", 0.0, 100.0, 55.0, step=1.0)
            wind = st.slider("Wind Speed (km/h)", 0.0, 60.0, 8.0, step=0.5)
            rainfall = st.slider("Rainfall (mm)", 0.0, 200.0, 1.0, step=0.5)
            pressure = st.slider("Pressure (hPa)", 950.0, 1050.0, 1013.0, step=0.5)

        with col3:
            st.markdown("**🏭 Activity Indicators**")
            vehicles = st.slider("Vehicle Count (thousands)", 0, 500, 150)
            industrial = st.slider("Industrial Activity Index", 0.0, 10.0, 5.5, step=0.1)
            construction = st.slider("Construction Activity", 0.0, 10.0, 3.0, step=0.1)
            population_density = st.slider("Pop. Density (per km²)", 100, 30000, 5000)

        if st.button("🔮 Run Prediction", use_container_width=True):
            params = dict(pm25=pm25, pm10=pm10, no2=no2, so2=so2, co=co, o3=o3,
                         temp=temp, humidity=humidity, wind=wind, rainfall=rainfall,
                         pressure=pressure, vehicles=vehicles*1000, industrial=industrial)

            result = engine.predict(params)
            aqi_pred = result['aqi']
            category = engine.categorize(aqi_pred)
            color_hex = engine.get_hex_color(category)

            st.markdown("---")
            c1, c2, c3, c4 = st.columns(4)

            with c1:
                st.markdown(f"""
                <div class='aqi-card' style='text-align:center; border-color:{color_hex}40;'>
                    <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px;'>PREDICTED AQI</div>
                    <div style='font-size:4rem; font-weight:700; color:{color_hex}; font-family:JetBrains Mono,monospace;'>{aqi_pred:.0f}</div>
                    <div style='font-weight:600;'>{category}</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div class='aqi-card' style='text-align:center;'>
                    <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px;'>CONFIDENCE</div>
                    <div style='font-size:2.5rem; font-weight:700; color:#00d4ff; font-family:JetBrains Mono,monospace;'>{result['confidence']:.0f}%</div>
                    <div style='font-size:0.8rem; color:#7a8fa6;'>Model Confidence</div>
                </div>
                """, unsafe_allow_html=True)
            with c3:
                risk_score = advisor.get_risk_score(aqi_pred)
                st.markdown(f"""
                <div class='aqi-card' style='text-align:center;'>
                    <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px;'>HEALTH RISK</div>
                    <div style='font-size:2.5rem; font-weight:700; color:#ff9f43; font-family:JetBrains Mono,monospace;'>{risk_score}/10</div>
                    <div style='font-size:0.8rem; color:#7a8fa6;'>Population Risk Score</div>
                </div>
                """, unsafe_allow_html=True)
            with c4:
                dominant = result['dominant_pollutant']
                st.markdown(f"""
                <div class='aqi-card' style='text-align:center;'>
                    <div style='font-size:0.7rem; color:#7a8fa6; letter-spacing:2px;'>DOMINANT</div>
                    <div style='font-size:2rem; font-weight:700; color:#a855f7; font-family:JetBrains Mono,monospace;'>{dominant}</div>
                    <div style='font-size:0.8rem; color:#7a8fa6;'>Primary Pollutant</div>
                </div>
                """, unsafe_allow_html=True)

            # Feature importance chart
            st.markdown("#### 🎯 Feature Contribution to AQI")
            fi_fig = go.Figure(go.Bar(
                y=list(result['feature_importance'].keys()),
                x=list(result['feature_importance'].values()),
                orientation='h',
                marker=dict(
                    color=list(result['feature_importance'].values()),
                    colorscale=[[0,'#00d4ff'], [0.5,'#a855f7'], [1,'#ff3860']],
                )
            ))
            fi_fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#7a8fa6'), height=300,
                margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
            )
            st.plotly_chart(fi_fig, use_container_width=True)

    with tab2:
        st.markdown("### 🏙️ Lookup Any District")
        lc1, lc2, lc3 = st.columns([2, 2, 1])
        with lc1:
            lookup_state = st.selectbox("State", sorted(list(INDIA_DISTRICTS.keys())), key="lookup_state")
        with lc2:
            lookup_district = st.selectbox("District", sorted(INDIA_DISTRICTS[lookup_state]), key="lookup_district")
        with lc3:
            st.markdown("<br>", unsafe_allow_html=True)
            lookup_btn = st.button("🔍 Fetch", use_container_width=True)

        if lookup_btn:
            data = fetcher.get_current_aqi(lookup_district, lookup_state)
            aqi = data['aqi']
            cat = engine.categorize(aqi)
            color = engine.get_hex_color(cat)

            st.markdown(f"""
            <div class='aqi-card' style='border-color:{color}40;'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <div>
                        <div style='font-size:1.2rem; font-weight:700; color:#e8f4fd;'>{lookup_district}, {lookup_state}</div>
                        <div style='font-size:0.8rem; color:#7a8fa6;'>Live Data · {datetime.now().strftime("%H:%M")}</div>
                    </div>
                    <div style='text-align:right;'>
                        <div style='font-size:3rem; font-weight:700; color:{color}; font-family:JetBrains Mono,monospace;'>{aqi}</div>
                        <div style='font-size:0.9rem; color:{color};'>{cat}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)


# ===== PAGE: HEALTH ADVISOR =====
elif page == "⚕️ Health Advisor":
    st.markdown("## ⚕️ Personalized Health Advisor")

    current_data = fetcher.get_current_aqi(district, state)
    aqi_val = current_data['aqi']
    category = engine.categorize(aqi_val)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("#### 👤 Your Profile")
        age_group = st.selectbox("Age Group", ["Child (0-12)", "Teen (13-17)", "Adult (18-60)", "Senior (60+)"])
        conditions = st.multiselect("Pre-existing Conditions", [
            "Asthma", "COPD", "Heart Disease", "Diabetes",
            "Pregnancy", "Allergies", "Hypertension", "None"
        ], default=["None"])
        activity = st.selectbox("Planned Activity", [
            "Staying Indoors", "Light Indoor Activity",
            "Outdoor Walk", "Outdoor Exercise", "Heavy Outdoor Work"
        ])

    with col2:
        advice = advisor.get_personalized_advice(aqi_val, category, age_group, conditions, activity)
        color = engine.get_hex_color(category)

        st.markdown(f"""
        <div class='aqi-card' style='border-color:{color}40; margin-bottom:1rem;'>
            <div style='display:flex; align-items:center; gap:16px;'>
                <div style='font-size:3rem; font-weight:700; color:{color}; font-family:JetBrains Mono,monospace;'>{aqi_val}</div>
                <div>
                    <div style='font-size:1.1rem; font-weight:700;'>{category}</div>
                    <div style='font-size:0.8rem; color:#7a8fa6;'>{district}, {state}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"### {advice['overall_icon']} {advice['overall_status']}")
        st.markdown(advice['main_advice'])

    st.markdown("---")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### ⚠️ Health Risks")
        for risk in advice['risks']:
            st.markdown(f"""
            <div class='alert-critical' style='margin:4px 0;'>
                <div style='font-size:0.85rem;'>{risk}</div>
            </div>
            """, unsafe_allow_html=True)

    with c2:
        st.markdown("#### ✅ Precautions")
        for precaution in advice['precautions']:
            st.markdown(f"""
            <div class='measure-card'>
                <div style='font-size:0.85rem;'>✓ {precaution}</div>
            </div>
            """, unsafe_allow_html=True)

    with c3:
        st.markdown("#### 💊 Medical Guidelines")
        for guideline in advice['medical']:
            st.markdown(f"""
            <div class='measure-card' style='border-color:rgba(168,85,247,0.2);'>
                <div style='font-size:0.85rem;'>🏥 {guideline}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### 🌿 Control Measures & Improvement Actions")

    current_data = fetcher.get_current_aqi(district, state)
    measures = advisor.get_control_measures(current_data)

    cols = st.columns(3)
    for i, (category_name, items) in enumerate(measures.items()):
        with cols[i % 3]:
            st.markdown(f"**{category_name}**")
            for item in items:
                st.markdown(f"""
                <div class='measure-card'>
                    <div style='font-size:0.8rem;'>{item}</div>
                </div>
                """, unsafe_allow_html=True)


# ===== PAGE: GOVT GUIDELINES =====
elif page == "📋 Govt Guidelines":
    st.markdown("## 📋 Government Guidelines & Policies")
    st.markdown("*Official guidelines from CPCB, MoEFCC, NCAP and WHO standards*")

    current_data = fetcher.get_current_aqi(district, state)
    aqi_val = current_data['aqi']

    tab1, tab2, tab3, tab4 = st.tabs([
        "🇮🇳 CPCB Standards",
        "🌍 WHO Guidelines",
        "📜 NCAP Policies",
        "⚡ Active Alerts"
    ])

    with tab1:
        g = guidelines.get_cpcb_standards()
        st.markdown("### Central Pollution Control Board (CPCB) Standards")
        st.markdown(f"*Current AQI for {district}: **{aqi_val}***")

        for std in g['standards']:
            active = std['min'] <= aqi_val <= std['max']
            border = f"border-color:{std['color']};" if active else ""
            st.markdown(f"""
            <div class='govt-badge' style='{border} {"background:rgba(0,212,255,0.08);" if active else ""}'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <div>
                        <span style='font-weight:700; color:{std["color"]};'>{std["emoji"]} {std["category"]}</span>
                        {'<span style="margin-left:8px; font-size:0.7rem; background:rgba(0,212,255,0.2); padding:2px 8px; border-radius:10px; color:#00d4ff;">● CURRENT</span>' if active else ""}
                    </div>
                    <span style='font-family:JetBrains Mono,monospace; font-size:0.85rem; color:#7a8fa6;'>AQI {std["min"]}–{std["max"]}</span>
                </div>
                <div style='font-size:0.82rem; color:#bcc8d4; margin-top:6px;'>{std["action"]}</div>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        who = guidelines.get_who_guidelines()
        st.markdown("### WHO Air Quality Guidelines 2021")

        for pollutant, data in who.items():
            st.markdown(f"""
            <div class='govt-badge'>
                <div style='display:flex; justify-content:space-between;'>
                    <span style='font-weight:700; color:#00d4ff;'>{pollutant}</span>
                    <span style='font-family:JetBrains Mono,monospace; font-size:0.8rem; color:#a855f7;'>WHO Limit: {data["limit"]} {data["unit"]}</span>
                </div>
                <div style='font-size:0.8rem; color:#7a8fa6; margin-top:4px;'>{data["notes"]}</div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        ncap = guidelines.get_ncap_actions()
        st.markdown("### National Clean Air Programme (NCAP) Actions")
        st.markdown("*Target: 40% reduction in PM2.5 and PM10 concentration by 2026 (base year 2017)*")

        for action in ncap:
            st.markdown(f"""
            <div class='govt-badge'>
                <div style='font-weight:600; color:#00d4ff; margin-bottom:4px;'>{action["title"]}</div>
                <div style='font-size:0.82rem; color:#bcc8d4;'>{action["description"]}</div>
                <div style='margin-top:6px;'>
                    <span class='metric-chip'>{action["timeline"]}</span>
                    <span class='metric-chip' style='color:#00ff88; border-color:rgba(0,255,136,0.3); background:rgba(0,255,136,0.08);'>{action["status"]}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab4:
        st.markdown(f"### ⚡ Active Alerts — {state}")
        alerts = guidelines.get_active_alerts(state, aqi_val)

        for alert in alerts:
            level_class = "alert-critical" if alert['level'] == 'RED' else ("alert-warning" if alert['level'] == 'ORANGE' else "alert-safe")
            st.markdown(f"""
            <div class='{level_class}'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <span style='font-weight:700;'>{alert["icon"]} {alert["title"]}</span>
                    <span style='font-size:0.75rem; font-family:JetBrains Mono,monospace;'>{alert["level"]} ALERT · {alert["date"]}</span>
                </div>
                <div style='font-size:0.85rem; margin-top:6px; color:#bcc8d4;'>{alert["description"]}</div>
            </div>
            """, unsafe_allow_html=True)


# ===== PAGE: ANALYTICS =====
elif page == "📊 Analytics":
    st.markdown("## 📊 Deep Analytics & Insights")

    all_data = fetcher.get_analytics_data()

    tab1, tab2, tab3 = st.tabs(["📈 Trends", "🏆 Rankings", "🔬 Correlations"])

    with tab1:
        st.markdown("#### Monthly AQI Trend by Year")
        monthly_fig = px.line(
            all_data['monthly'],
            x='month', y='aqi', color='year',
            color_discrete_sequence=['#00d4ff', '#a855f7', '#ff9f43', '#00ff88', '#ff3860', '#ffd700']
        )
        monthly_fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#7a8fa6'), height=350,
            legend=dict(bgcolor='rgba(0,0,0,0)'),
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
        )
        st.plotly_chart(monthly_fig, use_container_width=True)

    with tab2:
        st.markdown("#### 🏆 Most Polluted Districts")
        rankings = fetcher.get_rankings()

        for i, row in enumerate(rankings[:15]):
            cat = engine.categorize(row['aqi'])
            clr = engine.get_hex_color(cat)
            bar_pct = min(100, row['aqi'] / 5)
            st.markdown(f"""
            <div style='display:flex; align-items:center; gap:12px; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.04);'>
                <div style='width:24px; color:#7a8fa6; font-family:JetBrains Mono,monospace; font-size:0.8rem;'>#{i+1}</div>
                <div style='width:180px; font-size:0.88rem;'>{row['district']}, {row['state'][:10]}</div>
                <div style='flex:1; background:rgba(255,255,255,0.05); border-radius:4px; height:8px;'>
                    <div style='width:{bar_pct}%; height:100%; border-radius:4px; background:{clr};'></div>
                </div>
                <div style='width:50px; text-align:right; font-family:JetBrains Mono,monospace; font-size:0.88rem; color:{clr};'>{row["aqi"]:.0f}</div>
            </div>
            """, unsafe_allow_html=True)

    with tab3:
        st.markdown("#### 🔬 Pollutant Correlation Matrix")
        corr_data = fetcher.get_correlation_data()
        corr_fig = px.imshow(
            corr_data,
            color_continuous_scale=[[0,'#0a0f1e'], [0.5,'#a855f7'], [1,'#00d4ff']],
            text_auto='.2f'
        )
        corr_fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#7a8fa6'), height=400
        )
        st.plotly_chart(corr_fig, use_container_width=True)


# ===== PAGE: ALERT CENTER =====
elif page == "⚠️ Alert Center":
    st.markdown("## ⚠️ Real-Time Alert Center")

    current_data = fetcher.get_current_aqi(district, state)
    aqi_val = current_data['aqi']
    category = engine.categorize(aqi_val)
    color = engine.get_hex_color(category)

    # Current status banner
    st.markdown(f"""
    <div class='aqi-card' style='border-color:{color}; text-align:center; padding:2rem;'>
        <div style='font-size:0.75rem; letter-spacing:3px; color:#7a8fa6; text-transform:uppercase;'>Current Status · {district}, {state}</div>
        <div style='font-size:5rem; font-weight:700; color:{color}; font-family:JetBrains Mono,monospace; margin:8px 0;'>{aqi_val}</div>
        <div style='font-size:1.5rem; font-weight:600; color:{color};'>{category}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Causes
    st.markdown("#### 🔍 Root Causes of Current Pollution")
    causes = advisor.get_causes(current_data, category)
    cause_cols = st.columns(3)
    for i, cause in enumerate(causes):
        with cause_cols[i % 3]:
            st.markdown(f"""
            <div class='aqi-card' style='padding:1rem;'>
                <div style='font-size:1.5rem; margin-bottom:8px;'>{cause["icon"]}</div>
                <div style='font-weight:600; font-size:0.9rem; margin-bottom:4px;'>{cause["title"]}</div>
                <div style='font-size:0.78rem; color:#7a8fa6;'>{cause["description"]}</div>
                <div style='margin-top:8px;'><span class='metric-chip' style='color:#ff9f43; border-color:rgba(255,159,67,0.3);'>Impact: {cause["impact"]}</span></div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Immediate actions
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 🚨 Immediate Actions Required")
        actions = advisor.get_immediate_actions(aqi_val, category)
        for action in actions:
            lvl_class = "alert-critical" if action['urgent'] else "alert-warning"
            st.markdown(f"""
            <div class='{lvl_class}'>
                <div style='font-weight:700; font-size:0.88rem;'>{action["icon"]} {action["title"]}</div>
                <div style='font-size:0.8rem; color:#bcc8d4; margin-top:4px;'>{action["details"]}</div>
            </div>
            """, unsafe_allow_html=True)

    with c2:
        st.markdown("#### 📢 Broadcast Alerts")
        alerts_list = guidelines.get_broadcast_alerts(aqi_val, district, state)
        for alert in alerts_list:
            st.markdown(f"""
            <div class='govt-badge' style='border-color:rgba(255,56,96,0.3);'>
                <div style='display:flex; justify-content:space-between;'>
                    <span style='font-weight:600; color:#ff3860;'>{alert["agency"]}</span>
                    <span style='font-size:0.7rem; color:#7a8fa6;'>{alert["time"]}</span>
                </div>
                <div style='font-size:0.82rem; color:#bcc8d4; margin-top:4px;'>{alert["message"]}</div>
            </div>
            """, unsafe_allow_html=True)
