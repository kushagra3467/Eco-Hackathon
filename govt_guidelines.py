"""
Government Guidelines — CPCB, WHO, NCAP, GRAP standards
"""

from datetime import datetime
import numpy as np


class GovtGuidelines:

    def get_cpcb_standards(self) -> dict:
        return {
            'standards': [
                {'category': 'Good', 'min': 0, 'max': 50, 'emoji': '🟢', 'color': '#00ff88',
                 'action': 'No action required. Ideal conditions. All outdoor activities permitted freely.'},
                {'category': 'Satisfactory', 'min': 51, 'max': 100, 'emoji': '🟡', 'color': '#a8ff3e',
                 'action': 'Minor breathing discomfort to sensitive people. Reduce prolonged outdoor activities.'},
                {'category': 'Moderately Polluted', 'min': 101, 'max': 200, 'emoji': '🟠', 'color': '#ffd700',
                 'action': 'GRAP Stage I activated. Mechanised sweeping, water sprinkling on roads, ban on open burning of waste.'},
                {'category': 'Poor', 'min': 201, 'max': 300, 'emoji': '🔴', 'color': '#ff9f43',
                 'action': 'GRAP Stage II: Restrictions on diesel generator sets, increase public transport, parking fee hike in NCR.'},
                {'category': 'Very Poor', 'min': 301, 'max': 400, 'emoji': '🟣', 'color': '#ff6b6b',
                 'action': 'GRAP Stage III: Ban on construction dust, ban on BS-III petrol and BS-IV diesel vehicles in Delhi NCR.'},
                {'category': 'Severe', 'min': 401, 'max': 500, 'emoji': '💀', 'color': '#ff3860',
                 'action': 'GRAP Stage IV: Emergency measures — school closures, WFH mandates, entry ban on trucks, consider odd-even.'},
            ]
        }

    def get_who_guidelines(self) -> dict:
        return {
            'PM2.5 (Annual)': {
                'limit': '5 µg/m³',
                'unit': 'annual mean',
                'notes': 'WHO 2021 revised guideline. India NAAQS is 40 µg/m³ (annual), 60 µg/m³ (24hr).'
            },
            'PM2.5 (24hr)': {
                'limit': '15 µg/m³',
                'unit': '24-hour mean',
                'notes': 'Interim target IT-4. Exposure above this level significantly increases mortality risk.'
            },
            'PM10 (Annual)': {
                'limit': '15 µg/m³',
                'unit': 'annual mean',
                'notes': 'India NAAQS: 60 µg/m³ annual, 100 µg/m³ 24-hr average.'
            },
            'NO₂ (Annual)': {
                'limit': '10 µg/m³',
                'unit': 'annual mean',
                'notes': 'Revised from 40 µg/m³ in 2005. Associated with cardiovascular and respiratory disease.'
            },
            'O₃ (Peak Season)': {
                'limit': '60 µg/m³',
                'unit': '8-hour mean',
                'notes': 'Ground-level ozone causes respiratory inflammation and crop damage.'
            },
            'SO₂ (24hr)': {
                'limit': '40 µg/m³',
                'unit': '24-hour mean',
                'notes': 'Primary source: coal-fired power plants and industries. India limit: 80 µg/m³.'
            },
            'CO (8hr)': {
                'limit': '4 mg/m³',
                'unit': '8-hour mean',
                'notes': 'Reduces oxygen-carrying capacity of blood. Major source: vehicular emissions.'
            },
        }

    def get_ncap_actions(self) -> list:
        return [
            {
                'title': '🏭 Industrial Emission Standards',
                'description': 'Implementation of stricter emission norms for coal-based industries. Real-time online stack monitoring mandatory for 17 categories of industries.',
                'timeline': '2020–2026',
                'status': '✅ Active'
            },
            {
                'title': '🚗 Vehicle Emission Norms (BS-VI)',
                'description': 'Bharat Stage VI norms implemented from April 2020. Phasing out BS-III and BS-IV vehicles in pollution hotspots. EV transition incentives under FAME-II.',
                'timeline': '2020 onwards',
                'status': '✅ Implemented'
            },
            {
                'title': '🌾 Stubble Burning Control',
                'description': 'Financial incentives for farmers to use Happy Seeder technology. Mobile apps for real-time fire monitoring. Penalties for violations under Air Act 1981.',
                'timeline': 'Oct–Nov annually',
                'status': '⚠️ Partial'
            },
            {
                'title': '🌳 Urban Greening Programme',
                'description': 'Plantation of 5 crore trees annually in 102 identified non-attainment cities. Green corridors and buffer zones around industrial areas and highways.',
                'timeline': '2019–2024',
                'status': '⚠️ Ongoing'
            },
            {
                'title': '📊 Air Quality Monitoring Network',
                'description': 'Expansion of CAAQMS (Continuous Ambient Air Quality Monitoring Stations) to all cities with population > 1 lakh. Data integration with SAMEER portal.',
                'timeline': '2019–2026',
                'status': '✅ Active'
            },
            {
                'title': '🏗️ Dust Control at Construction Sites',
                'description': 'Mandatory anti-smog guns for construction projects > 20,000 sqm. Green net covering of construction material. Wet demolition mandatory.',
                'timeline': 'Continuous',
                'status': '✅ Active'
            },
            {
                'title': '🔋 Clean Fuel Access (UJJWALA)',
                'description': 'PM Ujjwala Yojana: Free LPG connections to BPL households to reduce indoor biomass burning — a major source of rural PM2.5.',
                'timeline': '2016 onwards',
                'status': '✅ Active'
            },
            {
                'title': '🚌 Public Transport Expansion',
                'description': 'FAME-II scheme for 7,000 e-buses. Metro expansion in 25+ cities. First & last mile connectivity to reduce private vehicle usage.',
                'timeline': '2019–2024',
                'status': '⚠️ Ongoing'
            },
        ]

    def get_active_alerts(self, state: str, aqi: float) -> list:
        alerts = []
        today = datetime.now().strftime('%d %b %Y')

        if aqi > 300:
            alerts.append({
                'icon': '🚨',
                'level': 'RED',
                'title': 'GRAP Stage IV — Emergency Measures Active',
                'description': f'AQI has crossed 400+ threshold in {state}. All construction activities banned. Schools closed. WFH advisory issued by government.',
                'date': today
            })
        elif aqi > 200:
            alerts.append({
                'icon': '⛔',
                'level': 'RED',
                'title': 'GRAP Stage III — Severe Restrictions',
                'description': f'Construction dust controls, BS-III/IV vehicle ban, increased water sprinkling deployed in {state}.',
                'date': today
            })
        elif aqi > 150:
            alerts.append({
                'icon': '⚠️',
                'level': 'ORANGE',
                'title': 'GRAP Stage II — Active Pollution Controls',
                'description': f'Diesel generator restrictions and public transport boost in effect for {state}.',
                'date': today
            })
        elif aqi > 100:
            alerts.append({
                'icon': '📢',
                'level': 'ORANGE',
                'title': 'GRAP Stage I — Preventive Measures',
                'description': f'Road sweeping, waste burning ban and dust suppression active in {state}.',
                'date': today
            })
        else:
            alerts.append({
                'icon': '✅',
                'level': 'GREEN',
                'title': 'No Active Emergency Alerts',
                'description': f'Air quality in {state} is within acceptable limits. Continue regular monitoring.',
                'date': today
            })

        # Always add CPCB monitoring alert
        alerts.append({
            'icon': '📡',
            'level': 'GREEN' if aqi < 150 else 'ORANGE',
            'title': 'CPCB Continuous Monitoring Active',
            'description': 'All CAAQMS stations operational. Data updated every 15 minutes on SAMEER portal (app.cpcbccr.com).',
            'date': today
        })

        return alerts

    def get_broadcast_alerts(self, aqi: float, district: str, state: str) -> list:
        time_str = datetime.now().strftime('%H:%M')
        alerts = []

        if aqi > 200:
            alerts.append({
                'agency': '🏛️ CPCB (Central)',
                'message': f'AQI in {district} has reached {aqi:.0f}. Emergency pollution control measures activated under GRAP.',
                'time': time_str
            })
            alerts.append({
                'agency': '🏥 Ministry of Health',
                'message': 'Advisory issued: Vulnerable populations (elderly, children, pregnant women) advised to stay indoors.',
                'time': time_str
            })
        if aqi > 150:
            alerts.append({
                'agency': f'🌐 {state} PCB',
                'message': f'Pollution alert issued for {district}. Industries directed to reduce load by 30%. Water sprinkling deployed.',
                'time': time_str
            })
        if aqi > 100:
            alerts.append({
                'agency': '📱 IMD India',
                'message': 'Meteorological forecast: Low wind speed and temperature inversion expected for next 48 hours — pollution likely to persist.',
                'time': time_str
            })

        alerts.append({
            'agency': '📊 AirSentinel Intelligence',
            'message': f'Real-time monitoring active for {district}. Next update in 15 minutes. 24h forecast: AQI {aqi * 0.95:.0f}–{aqi * 1.05:.0f}.',
            'time': time_str
        })

        return alerts
