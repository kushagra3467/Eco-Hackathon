"""
Health Advisor — Personalized health impact analysis
"""

import numpy as np
from datetime import datetime


class HealthAdvisor:

    HEALTH_DB = {
        'Good': {
            'level': 'safe',
            'icon': '🟢',
            'headline': 'Air Quality is SAFE',
            'summary': 'No health concerns. All outdoor activities are safe for everyone.',
            'affected_groups': ['No restrictions for any group'],
            'risks': ['Minimal risk for healthy individuals'],
            'precautions': ['Enjoy outdoor activities freely', 'No special precautions needed'],
            'medical': ['No additional medication required', 'Standard health practices apply']
        },
        'Satisfactory': {
            'level': 'warning',
            'icon': '🟡',
            'headline': 'Air Quality is ACCEPTABLE',
            'summary': 'Minor respiratory symptoms possible in unusually sensitive individuals.',
            'affected_groups': ['Sensitive individuals', 'Severe asthma patients'],
            'risks': ['Minor throat irritation for very sensitive individuals', 'Occasional cough'],
            'precautions': ['Limit prolonged outdoor exertion for sensitive groups', 'Carry inhalers if asthmatic'],
            'medical': ['Asthma patients: keep rescue inhalers accessible', 'Monitor symptoms if you have COPD']
        },
        'Moderately Polluted': {
            'level': 'warning',
            'icon': '🟠',
            'headline': 'MODERATE Health Risk',
            'summary': 'Sensitive groups may experience health effects. General public less likely to be affected.',
            'affected_groups': ['Children', 'Elderly (60+)', 'Asthma/COPD patients', 'Pregnant women', 'Heart disease patients'],
            'risks': ['Respiratory discomfort in sensitive groups', 'Increased asthma symptoms', 'Eye and throat irritation'],
            'precautions': ['Reduce outdoor activities for sensitive groups', 'Keep windows partially closed', 'Wear N95 if outdoors > 2hrs'],
            'medical': ['Asthma: increase preventer inhaler frequency', 'COPD: monitor O2 saturation', 'Avoid strenuous outdoor exercise']
        },
        'Poor': {
            'level': 'critical',
            'icon': '🔴',
            'headline': '⚠️ HAZARDOUS — Health Alert',
            'summary': 'Everyone may experience health effects. Sensitive groups face serious risk.',
            'affected_groups': ['Everyone', 'Especially: Children', 'Elderly', 'Heart patients', 'Respiratory disease'],
            'risks': ['Significant respiratory illness', 'Increased hospital admissions', 'Cardiovascular strain', 'Reduced lung function'],
            'precautions': ['Avoid all outdoor activities', 'Wear N95/FFP2 masks outdoors', 'Use air purifiers indoors', 'Seal gaps in doors/windows'],
            'medical': ['Consult doctor if symptoms worsen', 'Heart patients: avoid exertion', 'Children: keep indoors', 'Stock up on medications']
        },
        'Very Poor': {
            'level': 'critical',
            'icon': '🟣',
            'headline': '🚨 VERY HAZARDOUS — Emergency Alert',
            'summary': 'Health emergency. Everyone faces serious health effects.',
            'affected_groups': ['ALL residents', 'Critical: infants', 'Elderly', 'Chronic disease patients'],
            'risks': ['Life-threatening respiratory illness', 'Severe cardiovascular complications', 'Emergency room visits likely', 'Premature mortality risk for vulnerable'],
            'precautions': ['Stay indoors at all times', 'Industrial-grade air purifiers', 'Seal all ventilation', 'Evacuate vulnerable if possible'],
            'medical': ['Activate emergency medical protocols', 'Hospitals should prepare for surge', 'Emergency inhalers and nebulizers ready', 'Consider evacuation for critically ill']
        },
        'Severe': {
            'level': 'critical',
            'icon': '💀',
            'headline': '💀 EMERGENCY — CATASTROPHIC POLLUTION',
            'summary': 'National emergency level. Immediate action required for all residents.',
            'affected_groups': ['ENTIRE POPULATION AT RISK'],
            'risks': ['Mass health emergency', 'Respiratory failure risk', 'Cardiac arrest risk', 'Mortality risk for all vulnerable groups'],
            'precautions': ['Total indoor lockdown', 'All outdoor activities banned', 'Government emergency centers open', 'Emergency medical services on standby'],
            'medical': ['Mass casualty protocols activated', 'Hospitals on highest alert', 'Immediate evacuation of high-risk individuals', 'Emergency government response required']
        }
    }

    CAUSES_DB = {
        'Good': [
            {'icon': '🌬️', 'title': 'Good Wind Dispersion', 'description': 'Strong winds are effectively dispersing pollutants', 'impact': 'Low'},
            {'icon': '🌧️', 'title': 'Rain Washout Effect', 'description': 'Recent precipitation has cleaned atmospheric particles', 'impact': 'Low'},
            {'icon': '🌿', 'title': 'Green Cover Absorption', 'description': 'Vegetation is actively absorbing pollutants', 'impact': 'Beneficial'},
        ],
        'Satisfactory': [
            {'icon': '🚗', 'title': 'Light Vehicle Emissions', 'description': 'Moderate traffic contributing to minor pollution levels', 'impact': 'Low'},
            {'icon': '🏭', 'title': 'Background Industrial Activity', 'description': 'Normal industrial operations with minor contribution', 'impact': 'Moderate'},
        ],
        'Moderately Polluted': [
            {'icon': '🚗', 'title': 'Heavy Vehicle Traffic', 'description': 'Rush hour vehicle emissions significantly elevating PM2.5 and NO₂', 'impact': 'High'},
            {'icon': '🏭', 'title': 'Industrial Emissions', 'description': 'Nearby industrial zones contributing particulate matter', 'impact': 'High'},
            {'icon': '🌫️', 'title': 'Temperature Inversion', 'description': 'Atmospheric conditions trapping pollutants near ground level', 'impact': 'High'},
            {'icon': '🔥', 'title': 'Biomass Burning', 'description': 'Agricultural burning or waste burning detected in nearby areas', 'impact': 'Moderate'},
            {'icon': '🏗️', 'title': 'Construction Dust', 'description': 'Active construction sites generating coarse particulate matter', 'impact': 'Moderate'},
        ],
        'Poor': [
            {'icon': '🚗', 'title': 'Traffic Gridlock Emissions', 'description': 'Severe congestion causing 3x normal vehicular pollution', 'impact': 'Critical'},
            {'icon': '🏭', 'title': 'Industrial Non-Compliance', 'description': 'Multiple industrial units exceeding emission norms', 'impact': 'Critical'},
            {'icon': '🌫️', 'title': 'Severe Inversion Layer', 'description': 'Pollutants trapped in a 50m boundary layer — no dispersion', 'impact': 'Critical'},
            {'icon': '🔥', 'title': 'Stubble Burning', 'description': 'Large-scale agricultural burning detected within 100km', 'impact': 'High'},
            {'icon': '💨', 'title': 'Low Wind Speed', 'description': 'Wind speed < 2 km/h — near-zero pollutant dispersion', 'impact': 'High'},
            {'icon': '🌫️', 'title': 'Fog Enhancement', 'description': 'Dense fog interacting with pollutants forming smog', 'impact': 'High'},
        ],
        'Very Poor': [
            {'icon': '💀', 'title': 'Multi-Source Convergence', 'description': 'Simultaneous contribution from vehicles, industry, and burning', 'impact': 'Extreme'},
            {'icon': '🌫️', 'title': 'Zero Dispersion Conditions', 'description': 'Complete atmospheric inversion — pollutants have nowhere to go', 'impact': 'Extreme'},
            {'icon': '🔥', 'title': 'Mass Burning Events', 'description': 'Large fires contributing massive particulate loads', 'impact': 'Extreme'},
        ],
        'Severe': [
            {'icon': '💀', 'title': 'Catastrophic Emission Event', 'description': 'Extreme pollution from all sources simultaneously', 'impact': 'Catastrophic'},
            {'icon': '🌪️', 'title': 'Atmospheric Collapse', 'description': 'Complete breakdown of natural dispersion mechanisms', 'impact': 'Catastrophic'},
            {'icon': '🔥', 'title': 'Uncontrolled Fires', 'description': 'Major industrial or forest fires contributing to extreme levels', 'impact': 'Catastrophic'},
        ]
    }

    def get_alert(self, aqi_value: float, category: str) -> dict:
        return self.HEALTH_DB.get(category, self.HEALTH_DB['Poor'])

    def get_risk_score(self, aqi_value: float) -> float:
        return min(10, round(aqi_value / 45, 1))

    def get_personalized_advice(self, aqi, category, age_group, conditions, activity) -> dict:
        base = self.HEALTH_DB.get(category, self.HEALTH_DB['Moderately Polluted'])
        advice = dict(base)

        is_vulnerable = any(c in conditions for c in ['Asthma', 'COPD', 'Heart Disease', 'Pregnancy'])
        is_senior = 'Senior' in age_group
        is_child = 'Child' in age_group
        is_outdoor = 'Outdoor' in activity

        if is_vulnerable or is_senior or is_child:
            advice['overall_icon'] = '⚠️'
            advice['overall_status'] = f'ELEVATED RISK — {age_group}'
            extra_precautions = ['Consult your physician before outdoor activities']
            if 'Asthma' in conditions:
                extra_precautions.append('Carry rescue inhaler at all times')
            if 'Heart Disease' in conditions:
                extra_precautions.append('Monitor pulse rate; avoid strenuous activity')
            if 'Pregnancy' in conditions:
                extra_precautions.append('Minimize outdoor time; use indoor air purification')
            advice['precautions'] = extra_precautions + advice.get('precautions', [])
        else:
            advice['overall_icon'] = '✅' if aqi <= 100 else '⚠️'
            advice['overall_status'] = 'Standard Advisory'

        if is_outdoor and aqi > 150:
            advice['main_advice'] = f'⛔ **Outdoor activity is NOT recommended** for your profile at AQI {aqi:.0f}. If you must go outside, wear an N95 mask and limit exposure to under 30 minutes.'
        elif is_outdoor and aqi > 100:
            advice['main_advice'] = f'⚠️ **Limit outdoor exposure** to under 1 hour. Wear a mask if you have any respiratory conditions.'
        else:
            advice['main_advice'] = f'Your current activity level is generally safe given the AQI of {aqi:.0f}. Follow standard precautions.'

        return advice

    def get_control_measures(self, current_data: dict) -> dict:
        return {
            '🏠 Individual Actions': [
                '🌿 Use indoor air purifiers (HEPA filter)',
                '🪟 Keep windows closed during peak pollution',
                '😷 Wear N95/FFP2 masks outdoors',
                '🚶 Walk & cycle for short distances',
                '🌱 Maintain indoor plants (peace lily, snake plant)',
            ],
            '🏙️ Community Actions': [
                '🌳 Demand urban green buffer zones',
                '🚌 Advocate for better public transport',
                '📢 Report illegal burning to PCB',
                '♻️ Participate in waste management drives',
                '🏗️ Monitor construction site compliance',
            ],
            '🏛️ Policy Levers': [
                '📊 Demand real-time CPCB monitoring stations',
                '🚗 Support odd-even vehicle schemes',
                '🏭 Report industrial non-compliance',
                '🌾 Oppose stubble burning — support alternatives',
                '⚡ Advocate for EV transition subsidies',
            ]
        }

    def get_causes(self, current_data: dict, category: str) -> list:
        causes = self.CAUSES_DB.get(category, self.CAUSES_DB['Moderately Polluted'])
        return causes[:6]

    def get_immediate_actions(self, aqi: float, category: str) -> list:
        actions = []
        if aqi > 300:
            actions += [
                {'icon': '🚨', 'title': 'EMERGENCY PROTOCOL ACTIVATED', 'details': 'Contact local emergency services and district administration immediately.', 'urgent': True},
                {'icon': '🏥', 'title': 'Medical Facilities on High Alert', 'details': 'Nearby hospitals should activate emergency respiratory care protocols.', 'urgent': True},
            ]
        if aqi > 200:
            actions += [
                {'icon': '🏭', 'title': 'Industrial Shutdown Order', 'details': 'Non-essential industrial operations should halt per GRAP Stage 4 norms.', 'urgent': True},
                {'icon': '🚗', 'title': 'Traffic Restrictions', 'details': 'Implement odd-even scheme and ban diesel trucks within city limits.', 'urgent': True},
            ]
        if aqi > 150:
            actions += [
                {'icon': '🏫', 'title': 'School Closure Advisory', 'details': 'All outdoor activities in schools and colleges should be suspended.', 'urgent': True},
                {'icon': '💧', 'title': 'Emergency Water Spraying', 'details': 'Municipal water spraying on major roads to suppress dust particles.', 'urgent': False},
            ]
        if aqi > 100:
            actions += [
                {'icon': '🔥', 'title': 'Ban Open Burning', 'details': 'Enforce immediate ban on crop residue and municipal solid waste burning.', 'urgent': False},
                {'icon': '🌬️', 'title': 'Increase Green Belts', 'details': 'Activate emergency tree plantation drives on arterial roads.', 'urgent': False},
            ]
        if not actions:
            actions = [{'icon': '✅', 'title': 'No Immediate Emergency Actions', 'details': 'Current air quality is within acceptable limits. Continue monitoring.', 'urgent': False}]
        return actions
