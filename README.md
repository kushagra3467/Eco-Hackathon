# 🛡️ AirSentinel — Hyper-Local Predictive Air Quality Intelligence Engine

> *"Know the air before you breathe it."*

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-red?logo=streamlit)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![OpenAQ](https://img.shields.io/badge/Data-OpenAQ%20API-orange)](https://openaq.org)

AirSentinel is a **real-world, production-grade air quality prediction system** for **every district in India**. It combines Random Forest ML, real-time OpenAQ data, WHO/CPCB guidelines, and personalized health advisory — all in one seamless interface.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🗺️ **District Map** | Live AQI heatmap for 100+ Indian cities via interactive Folium map |
| 🔮 **AQI Prediction** | Ensemble Random Forest + Gradient Boosting model (13 features) |
| ⚕️ **Health Advisor** | Personalized advice by age group, pre-existing conditions, and activity |
| 📋 **Govt Guidelines** | CPCB GRAP stages, WHO 2021 standards, NCAP action plans |
| ⚠️ **Alert Center** | Root cause analysis, immediate actions, broadcast alerts |
| 📊 **Analytics** | Trends, city rankings, pollutant correlations |
| 🌐 **Real-time Data** | OpenAQ API integration with intelligent fallback simulation |

---

## 🏗️ Architecture

```
AirSentinel/
├── app.py                      ← Main Streamlit application (7 pages)
├── requirements.txt
├── utils/
│   ├── aqi_engine.py           ← ML prediction engine (RF + GB ensemble)
│   ├── health_advisor.py       ← Personalized health risk analysis
│   ├── govt_guidelines.py      ← CPCB, WHO, NCAP, GRAP standards
│   ├── data_fetcher.py         ← OpenAQ API + realistic simulation fallback
│   └── district_data.py        ← All India districts database
└── README.md
```

**Data Flow:**
```
OpenAQ API (real-time) ──► Data Fetcher ──► AQI Engine (ML) ──► Dashboard
                                    │                               │
                                    └──────────────────────────────►│
                                                                     ▼
                                                           Health Advisor
                                                           Govt Guidelines
                                                           Alert Center
```

---

## ⚙️ Installation & Running

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/airsentinel.git
cd airsentinel
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## 🧠 ML Model Details

- **Algorithm:** Ensemble of Random Forest Regressor + Gradient Boosting Regressor
- **Features (13):** PM2.5, PM10, NO₂, SO₂, CO, O₃, Temperature, Humidity, Wind Speed, Rainfall, Pressure, Vehicle Count, Industrial Activity Index
- **Targets:** AQI value (regression) + Category (classification)
- **Training:** 15,000 synthetic records with realistic distributions
- **Ensemble:** 60% RF weight + 40% GB weight
- **Confidence Score:** Dynamic, based on RF–GB prediction agreement

---

## 📊 AQI Categories (CPCB Standard)

| Category | Range | Status | GRAP Action |
|---|---|---|---|
| 🟢 Good | 0–50 | SAFE | No action |
| 🟡 Satisfactory | 51–100 | ACCEPTABLE | Monitor |
| 🟠 Moderately Polluted | 101–200 | MODERATE | GRAP Stage I |
| 🔴 Poor | 201–300 | HAZARDOUS | GRAP Stage II |
| 🟣 Very Poor | 301–400 | HAZARDOUS | GRAP Stage III |
| 💀 Severe | 401–500 | EMERGENCY | GRAP Stage IV |

---

## 🌐 Data Sources

- **Real-time AQI:** [OpenAQ API](https://api.openaq.org) — free, open, global
- **Standards:** [CPCB India](https://cpcb.nic.in), [WHO 2021](https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health)
- **Policies:** [NCAP](https://ncap.gov.in), [GRAP](https://epca.org.in/grap)
- **Monitoring:** [SAMEER Portal](https://app.cpcbccr.com)

---

## 🗺️ Coverage

- **States:** All 28 states + 8 Union Territories
- **Districts:** 100+ cities with coordinates
- **Real-time cities:** Cities with OpenAQ monitoring stations

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit + Plotly + Folium |
| ML Engine | Scikit-learn (Random Forest + Gradient Boosting) |
| Maps | Folium + CartoDB dark_matter tiles |
| Charts | Plotly (interactive) |
| Real-time Data | OpenAQ REST API |
| Styling | Custom CSS + Google Fonts |

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch: `git checkout -b feature/NewFeature`
3. Commit your changes: `git commit -m 'Add NewFeature'`
4. Push to the branch: `git push origin feature/NewFeature`
5. Open a Pull Request

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👥 Team AirSentinel — IIT BHU Hackathon

Built with ❤️ by **Team Eco-hackathon**:
Yash Gupta · Kushagra Khandelwal · Arnev Gaur · Arushi Verma

---

*Real air quality data. Real health insights. Real impact.*
