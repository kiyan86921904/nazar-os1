import json
import os

scenarios = [
    {
        "scenario_id": 1,
        "name": "Flash Flood in G-10",
        "crisis_type": "flood",
        "location": "G-10",
        "signals": [
            {"id": "sig_1_1", "source": "social", "text": "Waterlogging on main Kashmir highway near G-10 is getting worse. Cars are submerged! #IslamabadRain", "credibility": 0.92, "timestamp": "2026-05-20 10:15:00 PKT"},
            {"id": "sig_1_2", "source": "social", "text": "Heavy rain continuous for 3 hours. Our basement in G-10/4 is flooding.", "credibility": 0.88, "timestamp": "2026-05-20 10:18:00 PKT"},
            {"id": "sig_1_3", "source": "social", "text": "Massive traffic jam entering G-10 due to standing water.", "credibility": 0.85, "timestamp": "2026-05-20 10:20:00 PKT"},
            {"id": "sig_1_4", "source": "weather", "text": "OpenWeather: Rainfall rate 45mm/hr in G-10 vicinity. Temp 25C.", "credibility": 0.98, "timestamp": "2026-05-20 10:10:00 PKT", "temperature_c": 25.0, "rainfall_mm_per_hour": 45.0, "alert_level": "red"},
            {"id": "sig_1_5", "source": "traffic", "text": "Google Routes: congestion=0.85 near G-10 Markaz.", "credibility": 0.95, "timestamp": "2026-05-20 10:20:00 PKT", "congestion_score": 0.85, "blocked_routes": ["Kashmir Highway"]},
            {"id": "sig_1_6", "source": "field", "text": "Citizen Ground Sentinel: Visual confirmation of 3 submerged vehicles at G-10 markaz intersection.", "credibility": 0.95, "timestamp": "2026-05-20 10:22:00 PKT"}
        ]
    },
    {
        "scenario_id": 2,
        "name": "Extreme Heatwave in F-7",
        "crisis_type": "heatwave",
        "location": "F-7",
        "signals": [
            {"id": "sig_2_1", "source": "weather", "text": "OpenWeather: Temperature peaking at 46°C, Humidity 45%. RealFeel 51°C.", "credibility": 0.99, "timestamp": "2026-05-20 13:00:00 PKT", "temperature_c": 46.0, "rainfall_mm_per_hour": 0.0, "alert_level": "red"},
            {"id": "sig_2_2", "source": "social", "text": "Power is out again in F-7! We are baking inside. ACs are useless. #Heatwave", "credibility": 0.89, "timestamp": "2026-05-20 13:10:00 PKT"},
            {"id": "sig_2_3", "source": "social", "text": "Saw two people faint near Jinnah Super market. Call ambulances!", "credibility": 0.86, "timestamp": "2026-05-20 13:25:00 PKT"},
            {"id": "sig_2_4", "source": "field", "text": "Patrol Unit 4: Multiple heat exhaustion cases reported at F-7 Markaz. Requesting medical backup.", "credibility": 0.96, "timestamp": "2026-05-20 13:30:00 PKT"},
            {"id": "sig_2_5", "source": "traffic", "text": "Traffic normal, but pedestrian footfall down 80%.", "credibility": 0.90, "timestamp": "2026-05-20 13:35:00 PKT", "congestion_score": 0.3, "blocked_routes": []}
        ]
    },
    {
        "scenario_id": 3,
        "name": "6.2 Magnitude Earthquake in I-8",
        "crisis_type": "earthquake",
        "location": "I-8",
        "signals": [
            {"id": "sig_3_1", "source": "social", "text": "Huge tremors felt in I-8! Buildings were swaying wildly. #EarthquakePK", "credibility": 0.94, "timestamp": "2026-05-20 02:14:00 PKT"},
            {"id": "sig_3_2", "source": "social", "text": "Wall collapsed in I-8 Markaz. People are running outside in panic.", "credibility": 0.88, "timestamp": "2026-05-20 02:16:00 PKT"},
            {"id": "sig_3_3", "source": "field", "text": "Seismic Node: Confirmed 6.2 magnitude, depth 10km, epicenter 15km North of Islamabad.", "credibility": 0.99, "timestamp": "2026-05-20 02:15:00 PKT"},
            {"id": "sig_3_4", "source": "traffic", "text": "Google Routes: Gridlock on I-8 interchange as residents attempt to evacuate.", "credibility": 0.91, "timestamp": "2026-05-20 02:20:00 PKT", "congestion_score": 0.90, "blocked_routes": ["I-8 Interchange"]},
            {"id": "sig_3_5", "source": "weather", "text": "OpenWeather: Clear night, 22C.", "credibility": 0.95, "timestamp": "2026-05-20 02:00:00 PKT", "temperature_c": 22.0, "rainfall_mm_per_hour": 0.0, "alert_level": "green"}
        ]
    },
    {
        "scenario_id": 4,
        "name": "Catastrophic Water Main Burst in Blue Area",
        "crisis_type": "water_main_burst",
        "location": "Blue Area",
        "signals": [
            {"id": "sig_4_1", "source": "social", "text": "A massive geyser just erupted in Blue Area near Centaurus! The road is flooding fast.", "credibility": 0.91, "timestamp": "2026-05-20 08:30:00 PKT"},
            {"id": "sig_4_2", "source": "social", "text": "Water is entering the basement parking. Cars are getting stuck.", "credibility": 0.88, "timestamp": "2026-05-20 08:35:00 PKT"},
            {"id": "sig_4_3", "source": "traffic", "text": "Google Routes: Complete gridlock (1.0 congestion) on Jinnah Avenue.", "credibility": 0.95, "timestamp": "2026-05-20 08:40:00 PKT", "congestion_score": 1.0, "blocked_routes": ["Jinnah Avenue"]},
            {"id": "sig_4_4", "source": "field", "text": "CDA Patrol: 48-inch main supply line ruptured. Severe structural threat to adjacent road surface.", "credibility": 0.98, "timestamp": "2026-05-20 08:42:00 PKT"},
            {"id": "sig_4_5", "source": "weather", "text": "OpenWeather: Clear skies, no rainfall.", "credibility": 0.99, "timestamp": "2026-05-20 08:30:00 PKT", "temperature_c": 28.0, "rainfall_mm_per_hour": 0.0, "alert_level": "green"}
        ]
    },
    {
        "scenario_id": 5,
        "name": "Landslide Threat in Margalla Hills (D-12)",
        "crisis_type": "landslide",
        "location": "D-12",
        "signals": [
            {"id": "sig_5_1", "source": "weather", "text": "OpenWeather: 120mm cumulative rainfall over 48 hours.", "credibility": 0.99, "timestamp": "2026-05-20 06:00:00 PKT", "temperature_c": 20.0, "rainfall_mm_per_hour": 15.0, "alert_level": "red"},
            {"id": "sig_5_2", "source": "social", "text": "Rocks are falling on Margalla Road near D-12. The hillside looks unstable.", "credibility": 0.85, "timestamp": "2026-05-20 07:15:00 PKT"},
            {"id": "sig_5_3", "source": "social", "text": "Half the road is blocked by mud! Be careful driving to D-12.", "credibility": 0.89, "timestamp": "2026-05-20 07:30:00 PKT"},
            {"id": "sig_5_4", "source": "field", "text": "Forestry Dept: Significant soil supersaturation and minor slips observed at D-12 bordering Margalla hills.", "credibility": 0.95, "timestamp": "2026-05-20 07:45:00 PKT"},
            {"id": "sig_5_5", "source": "traffic", "text": "Google Routes: Road closures reported on Northern strip of D-12.", "credibility": 0.92, "timestamp": "2026-05-20 07:50:00 PKT", "congestion_score": 0.95, "blocked_routes": ["Margalla Road D-12"]}
        ]
    },
    {
        "scenario_id": 6,
        "name": "Industrial Fire in H-9",
        "crisis_type": "fire",
        "location": "H-9",
        "signals": [
            {"id": "sig_6_1", "source": "social", "text": "Huge plumes of black smoke rising from H-9 market area! #IslamabadFire", "credibility": 0.95, "timestamp": "2026-05-20 15:00:00 PKT"},
            {"id": "sig_6_2", "source": "social", "text": "Heard a loud bang before the fire started. Looks like a warehouse.", "credibility": 0.88, "timestamp": "2026-05-20 15:05:00 PKT"},
            {"id": "sig_6_3", "source": "traffic", "text": "Google Routes: Traffic diverted around H-9 market.", "credibility": 0.99, "timestamp": "2026-05-20 15:10:00 PKT", "congestion_score": 0.70, "blocked_routes": ["H-9 Market Road"]},
            {"id": "sig_6_4", "source": "weather", "text": "OpenWeather: Wind speed 25km/h blowing North-East. Dry conditions.", "credibility": 0.98, "timestamp": "2026-05-20 15:00:00 PKT", "temperature_c": 32.0, "rainfall_mm_per_hour": 0.0, "alert_level": "orange"},
            {"id": "sig_6_5", "source": "field", "text": "Fire Dept: Multi-alarm fire at chemical storage depot in H-9. Requesting hazmat units.", "credibility": 0.99, "timestamp": "2026-05-20 15:15:00 PKT"}
        ]
    },
    {
        "scenario_id": 7,
        "name": "Power Outage in E-7",
        "crisis_type": "power_outage",
        "location": "E-7",
        "signals": [
            {"id": "sig_7_1", "source": "social", "text": "Entire E-7 sector has gone dark. No streetlights, transformer just caught fire!", "credibility": 0.93, "timestamp": "2026-05-20 20:00:00 PKT"},
            {"id": "sig_7_2", "source": "social", "text": "It is way too hot for a blackout right now. 38 degrees and no AC.", "credibility": 0.85, "timestamp": "2026-05-20 20:10:00 PKT"},
            {"id": "sig_7_3", "source": "field", "text": "IESCO Control: Main transmission line trip at E-7 grid station. ETA for fix unknown.", "credibility": 0.99, "timestamp": "2026-05-20 20:15:00 PKT"},
            {"id": "sig_7_4", "source": "traffic", "text": "Google Routes: Intersections backed up due to dead traffic lights.", "credibility": 0.88, "timestamp": "2026-05-20 20:20:00 PKT", "congestion_score": 0.80, "blocked_routes": []},
            {"id": "sig_7_5", "source": "weather", "text": "OpenWeather: Clear, 38°C.", "credibility": 0.95, "timestamp": "2026-05-20 20:00:00 PKT", "temperature_c": 38.0, "rainfall_mm_per_hour": 0.0, "alert_level": "orange"}
        ]
    },
    {
        "scenario_id": 8,
        "name": "Toxic Gas Leak in D-12",
        "crisis_type": "gas_leak",
        "location": "D-12",
        "signals": [
            {"id": "sig_8_1", "source": "social", "text": "Strong smell of rotten eggs across D-12. Several neighbors complaining of nausea.", "credibility": 0.90, "timestamp": "2026-05-20 18:00:00 PKT"},
            {"id": "sig_8_2", "source": "social", "text": "My eyes are burning! What is in the air in D-12?", "credibility": 0.85, "timestamp": "2026-05-20 18:05:00 PKT"},
            {"id": "sig_8_3", "source": "field", "text": "SNGPL Patrol: Confirmed pressure drop in main distribution line serving D-12. Suspected major rupture.", "credibility": 0.97, "timestamp": "2026-05-20 18:15:00 PKT"},
            {"id": "sig_8_4", "source": "weather", "text": "OpenWeather: Wind speed 10km/h, stagnant air mass.", "credibility": 0.95, "timestamp": "2026-05-20 18:00:00 PKT", "temperature_c": 26.0, "rainfall_mm_per_hour": 0.0, "alert_level": "orange"},
            {"id": "sig_8_5", "source": "traffic", "text": "Google Routes: Traffic rerouted around D-12 Markaz.", "credibility": 0.80, "timestamp": "2026-05-20 18:10:00 PKT", "congestion_score": 0.60, "blocked_routes": ["D-12 Markaz"]}
        ]
    },
    {
        "scenario_id": 9,
        "name": "Multi-Vehicle Pileup in Faizabad",
        "crisis_type": "traffic_accident",
        "location": "Faizabad",
        "signals": [
            {"id": "sig_9_1", "source": "social", "text": "Horrific accident on Faizabad bridge. A tanker truck crashed into multiple cars! Fire everywhere.", "credibility": 0.91, "timestamp": "2026-05-20 11:00:00 PKT"},
            {"id": "sig_9_2", "source": "traffic", "text": "Google Routes: Complete standstill. Congestion score 1.0 spanning 3 kilometers.", "credibility": 0.98, "timestamp": "2026-05-20 11:05:00 PKT", "congestion_score": 1.0, "blocked_routes": ["Faizabad Bridge", "Murree Road"]},
            {"id": "sig_9_3", "source": "field", "text": "Traffic Police: Confirmed multi-vehicle pileup involving a fuel carrier. High risk of explosion. Casualties estimated >15.", "credibility": 0.99, "timestamp": "2026-05-20 11:10:00 PKT"},
            {"id": "sig_9_4", "source": "weather", "text": "OpenWeather: Clear skies.", "credibility": 0.95, "timestamp": "2026-05-20 11:00:00 PKT", "temperature_c": 28.0, "rainfall_mm_per_hour": 0.0, "alert_level": "green"},
            {"id": "sig_9_5", "source": "social", "text": "Ambulances can't get through the traffic jam! People are trapped.", "credibility": 0.88, "timestamp": "2026-05-20 11:15:00 PKT"}
        ]
    }
]

output_dir = r"c:\Users\akbar\Desktop\Nazar-OS\backend\demo_scenarios"
os.makedirs(output_dir, exist_ok=True)

for i, scenario in enumerate(scenarios, 1):
    filepath = os.path.join(output_dir, f"scenario_{i}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(scenario, f, indent=2)

print("Successfully generated 9 raw scenarios.")
