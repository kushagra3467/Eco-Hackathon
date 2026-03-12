"""
AQI Prediction Engine — Random Forest + Ensemble Model
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


AQI_CATEGORIES = {
    'Good':              {'min': 0,   'max': 50,  'color': '#00ff88', 'class': 'status-good'},
    'Satisfactory':      {'min': 51,  'max': 100, 'color': '#a8ff3e', 'class': 'status-satisfactory'},
    'Moderately Polluted':{'min': 101,'max': 150, 'color': '#ffd700', 'class': 'status-moderate'},
    'Poor':              {'min': 151, 'max': 200, 'color': '#ff9f43', 'class': 'status-poor'},
    'Very Poor':         {'min': 201, 'max': 300, 'color': '#ff6b6b', 'class': 'status-very-poor'},
    'Severe':            {'min': 301, 'max': 500, 'color': '#ff3860', 'class': 'status-severe'},
}

FEATURES = [
    'PM2.5', 'PM10', 'NO2', 'SO2', 'CO', 'O3',
    'Temperature', 'Humidity', 'WindSpeed', 'Rainfall', 'Pressure',
    'VehicleCount', 'IndustrialIndex'
]


class AQIEngine:
    def __init__(self):
        self.rf_regressor = None
        self.rf_classifier = None
        self.gb_regressor = None
        self.scaler = StandardScaler()
        self.trained = False

    def _generate_training_data(self, n=15000):
        np.random.seed(42)
        data = []

        for _ in range(n):
            aqi = np.random.choice(
                np.concatenate([
                    np.random.uniform(10, 50, 1500),
                    np.random.uniform(50, 100, 3000),
                    np.random.uniform(100, 150, 3500),
                    np.random.uniform(150, 200, 3000),
                    np.random.uniform(200, 300, 2500),
                    np.random.uniform(300, 450, 1500),
                ])
            )

            pm25 = aqi * 0.42 + np.random.normal(0, 8)
            pm10 = aqi * 0.71 + np.random.normal(0, 12)
            no2  = aqi * 0.22 + np.random.normal(0, 6)
            so2  = aqi * 0.09 + np.random.normal(0, 4)
            co   = aqi * 0.006 + np.random.normal(0, 0.15)
            o3   = aqi * 0.12 + np.random.normal(0, 8)

            temp     = np.random.uniform(5, 45)
            humidity = np.random.uniform(25, 95)
            wind     = max(0.1, np.random.normal(8, 4))
            rainfall = np.random.exponential(2)
            pressure = np.random.normal(1013, 8)
            vehicles = aqi * 550 + np.random.normal(0, 15000)
            industrial = min(10, max(0, aqi / 38 + np.random.normal(0, 0.8)))

            data.append([
                max(0, pm25), max(0, pm10), max(0, no2), max(0, so2),
                max(0, co), max(0, o3), temp, humidity, wind, rainfall,
                pressure, max(0, vehicles), industrial, aqi
            ])

        df = pd.DataFrame(data, columns=FEATURES + ['AQI'])
        return df

    def train(self):
        df = self._generate_training_data()
        X = df[FEATURES]
        y_aqi = df['AQI']
        y_cat = y_aqi.apply(self.categorize)

        X_scaled = self.scaler.fit_transform(X)

        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_aqi, test_size=0.2, random_state=42)
        X_train_c, _, y_train_c, _ = train_test_split(X_scaled, y_cat, test_size=0.2, random_state=42)

        self.rf_regressor = RandomForestRegressor(n_estimators=120, max_depth=18, n_jobs=-1, random_state=42)
        self.rf_regressor.fit(X_train, y_train)

        self.gb_regressor = GradientBoostingRegressor(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42)
        self.gb_regressor.fit(X_train, y_train)

        self.rf_classifier = RandomForestClassifier(n_estimators=100, max_depth=15, n_jobs=-1, random_state=42)
        self.rf_classifier.fit(X_train_c, y_train_c)

        self.trained = True

    def predict(self, params: dict) -> dict:
        if not self.trained:
            self.train()

        X = np.array([[
            params.get('pm25', 50), params.get('pm10', 80),
            params.get('no2', 40),  params.get('so2', 20),
            params.get('co', 1.0),  params.get('o3', 40),
            params.get('temp', 28), params.get('humidity', 60),
            params.get('wind', 8),  params.get('rainfall', 1),
            params.get('pressure', 1013), params.get('vehicles', 100000),
            params.get('industrial', 5)
        ]])

        X_scaled = self.scaler.transform(X)

        aqi_rf = self.rf_regressor.predict(X_scaled)[0]
        aqi_gb = self.gb_regressor.predict(X_scaled)[0]
        aqi_ensemble = 0.6 * aqi_rf + 0.4 * aqi_gb

        # Feature importance
        fi = dict(zip(FEATURES, self.rf_regressor.feature_importances_))
        fi_sorted = dict(sorted(fi.items(), key=lambda x: x[1], reverse=True)[:8])
        fi_pct = {k: round(v * 100, 2) for k, v in fi_sorted.items()}

        # Dominant pollutant
        pollutant_vals = {
            'PM2.5': params.get('pm25', 0) / 25,
            'PM10':  params.get('pm10', 0) / 50,
            'NO₂':   params.get('no2', 0) / 40,
            'SO₂':   params.get('so2', 0) / 20,
            'CO':    params.get('co', 0) / 4,
            'O₃':    params.get('o3', 0) / 100,
        }
        dominant = max(pollutant_vals, key=pollutant_vals.get)

        confidence = min(95, 70 + (1 - abs(aqi_rf - aqi_gb) / max(aqi_rf, 1)) * 25)

        return {
            'aqi': max(10, aqi_ensemble),
            'confidence': confidence,
            'dominant_pollutant': dominant,
            'feature_importance': fi_pct
        }

    def predict_next_24h(self, current_data: dict) -> float:
        base = current_data.get('aqi', 100)
        hour = datetime.now().hour
        # Simulate diurnal pattern
        diurnal = 15 * np.sin(np.pi * (hour - 6) / 12)
        noise = np.random.normal(0, 10)
        return max(10, base + diurnal + noise)

    def get_7day_forecast(self, current_data: dict) -> list:
        base = current_data.get('aqi', 100)
        days = []
        day_names = ['Today', 'Tomorrow']
        for i in range(2, 7):
            d = (datetime.now() + timedelta(days=i))
            day_names.append(d.strftime('%a %d'))

        for i, day in enumerate(day_names):
            trend = np.random.normal(0, 20)
            aqi = max(10, base + trend + i * np.random.uniform(-5, 8))
            days.append({'day': day, 'aqi': aqi})

        return days

    def categorize(self, aqi_value) -> str:
        aqi = float(aqi_value)
        if aqi <= 50:   return 'Good'
        if aqi <= 100:  return 'Satisfactory'
        if aqi <= 150:  return 'Moderately Polluted'
        if aqi <= 200:  return 'Poor'
        if aqi <= 300:  return 'Very Poor'
        return 'Severe'

    def get_hex_color(self, category: str) -> str:
        return AQI_CATEGORIES.get(category, {}).get('color', '#ffffff')

    def get_color_class(self, category: str) -> str:
        return AQI_CATEGORIES.get(category, {}).get('class', '')
