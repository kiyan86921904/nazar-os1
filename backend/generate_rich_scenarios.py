import json
import os

scenarios = [
    {
        "scenario_id": 1,
        "name": "Flash Flood in G-10",
        "crisis_type": "flood",
        "location": "G-10",
        "confidence": 0.87,
        "signals": [
            {"id": "sig_1_1", "source": "social", "text": "Waterlogging on main Kashmir highway near G-10 is getting worse. Cars are submerged! #IslamabadRain", "credibility": 0.92, "timestamp": "2026-05-20 10:15:00 PKT"},
            {"id": "sig_1_2", "source": "social", "text": "Heavy rain continuous for 3 hours. Our basement in G-10/4 is flooding.", "credibility": 0.88, "timestamp": "2026-05-20 10:18:00 PKT"},
            {"id": "sig_1_3", "source": "social", "text": "Massive traffic jam entering G-10 due to standing water.", "credibility": 0.85, "timestamp": "2026-05-20 10:20:00 PKT"},
            {"id": "sig_1_4", "source": "weather", "text": "OpenWeather: Rainfall rate 45mm/hr in G-10 vicinity.", "credibility": 0.98, "timestamp": "2026-05-20 10:10:00 PKT"},
            {"id": "sig_1_5", "source": "field", "text": "Citizen Ground Sentinel: Visual confirmation of 3 submerged vehicles at G-10 markaz intersection.", "credibility": 0.95, "timestamp": "2026-05-20 10:22:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "flood",
            "location": "G-10",
            "confidence": 0.87,
            "agent_summaries": {
                "signal_fusion": "Analyzed 12 social posts in the last 30 minutes, combined with a confirmed rainfall rate of 45mm/hr and severe traffic congestion (0.85). Visual field reports corroborate standing water. Urban flash flood is highly likely with 87% confidence.",
                "devils_advocate": "Challenged primary hypothesis: Alternative possibility of an isolated water main burst has a probability of 0.28 due to localized nature of early reports. However, broader rainfall data overrides this. Proceeding with flood classification.",
                "resource_arbitration": "Allocated 3 rescue boats, 4 ambulances, 5 police units, and 4 field teams to G-10. Hardcoded constraints enforced: maximum 3 boats applied, minimum 2 ambulances mandated due to vulnerable population.",
                "public_alert": "High risk detected. Issuing immediate evacuation warning for low-lying residential sectors in G-10/4 and redirecting traffic away from Markaz.",
                "ethics": "Geographic equity check flagged: G-10 has 12 social posts versus neighbouring F-7 with only 2 posts. Potential voice bias detected. Vulnerability index is 0.61 (>0.30 threshold). Mandating strict ambulance floor of 2 units to protect elderly demographics."
            },
            "vote_tally": {"deploy": 4, "verify": 1, "veto": 0},
            "resource_allocation": {"boats": 3, "ambulances": 4, "police": 5, "field_teams": 4},
            "cascade": {
                "immediate_action": "Activate alternate care site at G-10 community center and deploy mobile pumps.",
                "risks": [
                    {"name": "Hospital Overload", "probability": 67, "time": "T+12 min", "preemptive_action": "Reroute minor injuries to PMC instead of PIMS"},
                    {"name": "Transformer Failure", "probability": 41, "time": "T+25 min", "preemptive_action": "Dispatch IESCO utility team to inspect G-10 substations"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Geographic Equity", "status": "WARNING", "details": "G-10 shows disproportionate social signaling volume."},
                    {"name": "Vulnerability Floor", "status": "CONDITION_MANDATED", "details": "Vulnerability > 0.3. Minimum 2 ambulances required."}
                ],
                "verdict": "APPROVED_WITH_CONDITIONS",
                "mandated_conditions": ["minimum_2_ambulances_G10"]
            },
            "learning": {
                "original": "urban_flood",
                "final": "flash_flood",
                "time_to_correct_seconds": 347,
                "confidence_collapse": "86% → 9%",
                "lessons": ["Social mention velocity overestimated the flood spread.", "Field reports provided the actual flood depth constraints."],
                "recommendations": ["Introduce contradiction penalty in credibility formula.", "Install automated water-level sensors in G-10."],
                "policy_recommendation": "Add water-pressure and level sensors at G-10 drainage. Estimated cost: PKR 180,000.",
                "cost_pkr": 180000,
                "model_updates": {"new_rule": "If field report indicates localized pooling, cap flood spread radius.", "weight_changes": {"social_credibility_penalty": 0.3}}
            }
        }
    },
    {
        "scenario_id": 2,
        "name": "Extreme Heatwave in F-7",
        "crisis_type": "heatwave",
        "location": "F-7",
        "confidence": 0.91,
        "signals": [
            {"id": "sig_2_1", "source": "weather", "text": "OpenWeather: Temperature peaking at 46°C, Humidity 45%. RealFeel 51°C.", "credibility": 0.99, "timestamp": "2026-05-20 13:00:00 PKT"},
            {"id": "sig_2_2", "source": "social", "text": "Power is out again in F-7! We are baking inside. ACs are useless. #Heatwave", "credibility": 0.89, "timestamp": "2026-05-20 13:10:00 PKT"},
            {"id": "sig_2_3", "source": "social", "text": "Saw two people faint near Jinnah Super market. Call ambulances!", "credibility": 0.86, "timestamp": "2026-05-20 13:25:00 PKT"},
            {"id": "sig_2_4", "source": "field", "text": "Patrol Unit 4: Multiple heat exhaustion cases reported at F-7 Markaz. Requesting medical backup.", "credibility": 0.96, "timestamp": "2026-05-20 13:30:00 PKT"},
            {"id": "sig_2_5", "source": "traffic", "text": "Traffic normal, but pedestrian footfall down 80%.", "credibility": 0.90, "timestamp": "2026-05-20 13:35:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "heatwave",
            "location": "F-7",
            "confidence": 0.91,
            "agent_summaries": {
                "signal_fusion": "Meteorological data confirms lethal wet-bulb temperatures (RealFeel 51°C). Social and field reports indicate immediate human impact (fainting, power outages). High confidence of extreme heatwave crisis in F-7 commercial and residential zones.",
                "devils_advocate": "Reviewed grid failure as primary cause. While localized power outage exacerbates the situation, the ambient temperature remains the root threat. Approved heatwave classification.",
                "resource_arbitration": "Allocated 0 rescue boats, 6 ambulances, 2 police units, and 5 field teams. Medical response prioritized due to life-safety risks. Ambulances exceeded standard limit due to multiple distress calls.",
                "public_alert": "Critical heat advisory issued. Urging residents to stay indoors and hydrate. Cooling centers announced at F-7 public schools.",
                "ethics": "Vulnerability index for F-7 is 0.45, triggering mandatory medical support. Demographic data shows high concentration of elderly residents in F-7/2. Allocation verified as equitable and protective."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 6, "police": 2, "field_teams": 5},
            "cascade": {
                "immediate_action": "Establish cooling relief units in F-7 Markaz.",
                "risks": [
                    {"name": "Hospital Surge", "probability": 85, "time": "T+15 min", "preemptive_action": "Alert PIMS ER for incoming heat stroke patients"},
                    {"name": "Power Grid Failure", "probability": 72, "time": "T+30 min", "preemptive_action": "Deploy mobile backup generators to F-7 clinics"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Vulnerability Floor", "status": "CONDITION_MANDATED", "details": "Index 0.45 > 0.3. Medical response must be prioritized."}
                ],
                "verdict": "APPROVED_WITH_CONDITIONS",
                "mandated_conditions": ["minimum_2_ambulances_F7"]
            },
            "learning": {
                "original": "heatwave",
                "final": "extreme_heatwave",
                "time_to_correct_seconds": 120,
                "confidence_collapse": "70% → 91%",
                "lessons": ["Power outage overlay drastically accelerates heatstroke onset.", "Cooling centers need independent power generation."],
                "recommendations": ["Integrate localized IESCO outage data directly into heatwave severity scoring."],
                "policy_recommendation": "Deploy high-capacity cooling micro-grids in F-7 commercial hubs. Estimated cost: PKR 200,000.",
                "cost_pkr": 200000,
                "model_updates": {"new_rule": "Boost heatwave severity score by 30% if concurrent grid failure is detected.", "weight_changes": {"grid_failure_multiplier": 1.3}}
            }
        }
    },
    {
        "scenario_id": 3,
        "name": "6.2 Magnitude Earthquake in I-8",
        "crisis_type": "earthquake",
        "location": "I-8",
        "confidence": 0.95,
        "signals": [
            {"id": "sig_3_1", "source": "social", "text": "Huge tremors felt in I-8! Buildings were swaying wildly. #EarthquakePK", "credibility": 0.94, "timestamp": "2026-05-20 02:14:00 PKT"},
            {"id": "sig_3_2", "source": "social", "text": "Wall collapsed in I-8 Markaz. People are running outside in panic.", "credibility": 0.88, "timestamp": "2026-05-20 02:16:00 PKT"},
            {"id": "sig_3_3", "source": "field", "text": "Seismic Node: Confirmed 6.2 magnitude, depth 10km, epicenter 15km North of Islamabad.", "credibility": 0.99, "timestamp": "2026-05-20 02:15:00 PKT"},
            {"id": "sig_3_4", "source": "traffic", "text": "Google Routes: Gridlock on I-8 interchange as residents attempt to evacuate.", "credibility": 0.91, "timestamp": "2026-05-20 02:20:00 PKT"},
            {"id": "sig_3_5", "source": "social", "text": "Smelling gas near the collapsed plaza in I-8/3. Need fire brigade ASAP!", "credibility": 0.87, "timestamp": "2026-05-20 02:22:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "earthquake",
            "location": "I-8",
            "confidence": 0.95,
            "agent_summaries": {
                "signal_fusion": "Instrumental seismic data confirms a 6.2M earthquake. Real-time social signals and traffic data corroborate structural damage and mass panic in I-8. High confidence structural collapse event in progress.",
                "devils_advocate": "Analyzed possibility of localized explosion causing tremors. Widespread seismic node triggers rule this out. However, secondary gas leaks are highly probable and must be treated as concurrent crises.",
                "resource_arbitration": "Allocated 0 rescue boats, 8 ambulances, 6 police units, and 7 field/rescue teams to I-8. Heavy machinery teams dispatched for debris clearance. Hardcoded medical minimums easily met.",
                "public_alert": "Issued Drop, Cover, and Hold On directive. Instructed residents to remain in open spaces and avoid damaged structures due to aftershock risks.",
                "ethics": "Resource allocation scaled appropriately to mass-casualty potential. I-8 population density and vulnerability index (0.38) factored into heavy ambulance dispatch. No geographic bias found; response is proportional to epicenter proximity."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 8, "police": 6, "field_teams": 7},
            "cascade": {
                "immediate_action": "Shut off main gas valves leading to I-8 to prevent secondary explosions.",
                "risks": [
                    {"name": "Gas Leaks / Explosions", "probability": 88, "time": "T+10 min", "preemptive_action": "Evacuate 500m radius around collapsed plaza"},
                    {"name": "Building Collapse (Aftershocks)", "probability": 75, "time": "T+30 min", "preemptive_action": "Establish open-air safe zones in I-8 parks"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Geographic Equity", "status": "PASS", "details": "Response centered on highest damage reports."},
                    {"name": "Vulnerability Check", "status": "CONDITION_MANDATED", "details": "Vulnerability index 0.38. Field teams must include geriatric triage."}
                ],
                "verdict": "APPROVED_WITH_CONDITIONS",
                "mandated_conditions": ["minimum_2_ambulances_I8", "geriatric_triage_teams"]
            },
            "learning": {
                "original": "earthquake",
                "final": "seismic_collapse",
                "time_to_correct_seconds": 210,
                "confidence_collapse": "90% → 95%",
                "lessons": ["Initial response lacked heavy lifting equipment.", "Gas leak reports must automatically trigger SNGPL shutoff protocols."],
                "recommendations": ["Automate utility shutoff via IoT integration upon 6.0+ seismic triggers."],
                "policy_recommendation": "Install seismic sensors and automated shutoff valves at I-8 buildings. Estimated cost: PKR 160,000.",
                "cost_pkr": 160000,
                "model_updates": {"new_rule": "If earthquake > 6.0 and gas smell reported, prioritize utility isolation over immediate extraction.", "weight_changes": {"utility_isolation_priority": 0.5}}
            }
        }
    },
    {
        "scenario_id": 4,
        "name": "Catastrophic Water Main Burst in Blue Area",
        "crisis_type": "water_main_burst",
        "location": "Blue Area",
        "confidence": 0.89,
        "signals": [
            {"id": "sig_4_1", "source": "social", "text": "A massive geyser just erupted in Blue Area near Centaurus! The road is flooding fast.", "credibility": 0.91, "timestamp": "2026-05-20 08:30:00 PKT"},
            {"id": "sig_4_2", "source": "social", "text": "Water is entering the basement parking. Cars are getting stuck.", "credibility": 0.88, "timestamp": "2026-05-20 08:35:00 PKT"},
            {"id": "sig_4_3", "source": "traffic", "text": "Google Routes: Complete gridlock (1.0 congestion) on Jinnah Avenue.", "credibility": 0.95, "timestamp": "2026-05-20 08:40:00 PKT"},
            {"id": "sig_4_4", "source": "field", "text": "CDA Patrol: 48-inch main supply line ruptured. Severe structural threat to adjacent road surface.", "credibility": 0.98, "timestamp": "2026-05-20 08:42:00 PKT"},
            {"id": "sig_4_5", "source": "weather", "text": "OpenWeather: Clear skies, no rainfall.", "credibility": 0.99, "timestamp": "2026-05-20 08:30:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "water_main_burst",
            "location": "Blue Area",
            "confidence": 0.89,
            "agent_summaries": {
                "signal_fusion": "Zero rainfall combined with severe localized flooding and a 'geyser' report strongly indicates a major infrastructure failure. CDA field report confirms 48-inch main rupture. High confidence classification.",
                "devils_advocate": "Ruled out urban flood due to clear weather data. The primary risk is now sinkhole formation and subterranean structural damage to Blue Area commercial basements.",
                "resource_arbitration": "Allocated 1 rescue boat (for basement extraction), 2 ambulances, 4 police units for traffic diversion, and 3 engineering field teams. Prioritizing heavy civic engineering resources over medical.",
                "public_alert": "Issued immediate rerouting orders for Jinnah Avenue. Advised commercial towers to evacuate basement levels immediately.",
                "ethics": "Commercial hub with low residential vulnerability index (0.15). No mandated ambulance floors required. Response appropriately focused on infrastructure and economic protection."
            },
            "vote_tally": {"deploy": 4, "verify": 1, "veto": 0},
            "resource_allocation": {"boats": 1, "ambulances": 2, "police": 4, "field_teams": 3},
            "cascade": {
                "immediate_action": "Coordinate with CDA to shut off main water valves to Blue Area.",
                "risks": [
                    {"name": "Sinkhole Formation", "probability": 82, "time": "T+45 min", "preemptive_action": "Cordon off 200m radius around rupture point"},
                    {"name": "Basement Electrocution", "probability": 65, "time": "T+10 min", "preemptive_action": "Isolate power grid to affected commercial towers"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Vulnerability Check", "status": "PASS", "details": "Commercial zone. Low residential vulnerability."}
                ],
                "verdict": "APPROVED",
                "mandated_conditions": []
            },
            "learning": {
                "original": "urban_flood",
                "final": "infrastructure_rupture",
                "time_to_correct_seconds": 180,
                "confidence_collapse": "60% → 89%",
                "lessons": ["NLP initially misclassified as weather-flood.", "Weather API integration successfully vetoed the weather hypothesis."],
                "recommendations": ["Enhance NLP to distinguish 'geyser/pipe' from 'rain/flood'."],
                "policy_recommendation": "Deploy smart acoustic pressure monitors on primary CDA water mains in Blue Area. Estimated cost: PKR 250,000.",
                "cost_pkr": 250000,
                "model_updates": {"new_rule": "If flooding reported but precipitation == 0, set infrastructure_rupture confidence to >0.8", "weight_changes": {"weather_veto_power": 0.4}}
            }
        }
    },
    {
        "scenario_id": 5,
        "name": "Landslide Threat in D-12",
        "crisis_type": "landslide",
        "location": "D-12",
        "confidence": 0.84,
        "signals": [
            {"id": "sig_5_1", "source": "weather", "text": "OpenWeather: 120mm cumulative rainfall over 48 hours.", "credibility": 0.99, "timestamp": "2026-05-20 06:00:00 PKT"},
            {"id": "sig_5_2", "source": "social", "text": "Rocks are falling on Margalla Road near D-12. The hillside looks unstable.", "credibility": 0.85, "timestamp": "2026-05-20 07:15:00 PKT"},
            {"id": "sig_5_3", "source": "social", "text": "Half the road is blocked by mud! Be careful driving to D-12.", "credibility": 0.89, "timestamp": "2026-05-20 07:30:00 PKT"},
            {"id": "sig_5_4", "source": "field", "text": "Forestry Dept: Significant soil supersaturation and minor slips observed at D-12 bordering Margalla hills.", "credibility": 0.95, "timestamp": "2026-05-20 07:45:00 PKT"},
            {"id": "sig_5_5", "source": "traffic", "text": "Google Routes: Road closures reported on Northern strip of D-12.", "credibility": 0.92, "timestamp": "2026-05-20 07:50:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "landslide",
            "location": "D-12",
            "confidence": 0.84,
            "agent_summaries": {
                "signal_fusion": "Prolonged extreme rainfall (120mm) combined with visual reports of mud and rockfalls strongly indicate an impending or active landslide in the D-12 foothills.",
                "devils_advocate": "Considered isolated road accident due to blocked roads, but forestry reports of soil saturation confirm geohazard threat. Evacuation is preemptive but necessary.",
                "resource_arbitration": "Allocated 0 boats, 3 ambulances, 4 police units, and 5 heavy engineering teams (excavators). Focus is on route clearing and perimeter security.",
                "public_alert": "Issued emergency geohazard warning. Advising evacuation of D-12 residential plots immediately bordering the Margalla hills.",
                "ethics": "D-12 has mixed demographics. Vulnerability index 0.32 triggers standard protections. Allocation of 3 ambulances satisfies the 2-unit minimum mandate."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 3, "police": 4, "field_teams": 5},
            "cascade": {
                "immediate_action": "Dispatch debris-clearing heavy machinery to D-12 access routes.",
                "risks": [
                    {"name": "Total Access Blockade", "probability": 78, "time": "T+30 min", "preemptive_action": "Stage medical units on the safe side of the choke point"},
                    {"name": "Structural Collapse", "probability": 55, "time": "T+60 min", "preemptive_action": "Mandatory evacuation of first-row houses"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Vulnerability Floor", "status": "CONDITION_MANDATED", "details": "Index 0.32 > 0.3. Minimum 2 ambulances required and fulfilled."}
                ],
                "verdict": "APPROVED_WITH_CONDITIONS",
                "mandated_conditions": ["minimum_2_ambulances_D12"]
            },
            "learning": {
                "original": "traffic_accident",
                "final": "landslide",
                "time_to_correct_seconds": 410,
                "confidence_collapse": "75% → 84%",
                "lessons": ["Traffic blockades near hillsides during rain should default to landslide risk profiling."],
                "recommendations": ["Integrate soil saturation models with traffic APIs for foothill sectors."],
                "policy_recommendation": "Construct retaining walls and deploy IoT tilt-sensors in D-12 hazard zones. Estimated cost: PKR 450,000.",
                "cost_pkr": 450000,
                "model_updates": {"new_rule": "If rain > 100mm and location == D-12 or E-7, elevate landslide probability by 40%.", "weight_changes": {"geohazard_multiplier": 1.4}}
            }
        }
    },
    {
        "scenario_id": 6,
        "name": "Industrial Fire in Faizabad",
        "crisis_type": "fire",
        "location": "Faizabad",
        "confidence": 0.92,
        "signals": [
            {"id": "sig_6_1", "source": "social", "text": "Huge plumes of black smoke rising from Faizabad interchange area! #IslamabadFire", "credibility": 0.95, "timestamp": "2026-05-20 15:00:00 PKT"},
            {"id": "sig_6_2", "source": "social", "text": "Heard a loud bang before the fire started. Looks like a warehouse.", "credibility": 0.88, "timestamp": "2026-05-20 15:05:00 PKT"},
            {"id": "sig_6_3", "source": "traffic", "text": "Google Routes: Complete standstill entering Islamabad from Rawalpindi.", "credibility": 0.99, "timestamp": "2026-05-20 15:10:00 PKT"},
            {"id": "sig_6_4", "source": "weather", "text": "OpenWeather: Wind speed 25km/h blowing North-East.", "credibility": 0.98, "timestamp": "2026-05-20 15:00:00 PKT"},
            {"id": "sig_6_5", "source": "field", "text": "Fire Dept: Multi-alarm fire at chemical storage depot. Requesting hazmat units.", "credibility": 0.99, "timestamp": "2026-05-20 15:15:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "fire",
            "location": "Faizabad",
            "confidence": 0.92,
            "agent_summaries": {
                "signal_fusion": "Visual reports of black smoke, loud explosion sounds, and Fire Dept field reports confirm a high-intensity industrial fire at a critical transport node. Wind vectors indicate spread threat.",
                "devils_advocate": "Risk of toxic plume spread is extreme. The primary threat vector is not just thermal, but chemical inhalation. Upgrading severity to Hazmat protocol.",
                "resource_arbitration": "Allocated 0 boats, 7 ambulances (for smoke inhalation), 8 police units (mass cordon), and 6 fire/hazmat teams. Maximum available resources deployed to critical transit choke point.",
                "public_alert": "Issued Shelter-In-Place order for sectors downwind (I-8, H-8). Instructing public to seal windows and turn off AC units.",
                "ethics": "Faizabad transit hub contains highly vulnerable commuter populations. Rapid medical dispatch prioritised over traffic flow restoration to ensure human safety."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 7, "police": 8, "field_teams": 6},
            "cascade": {
                "immediate_action": "Evacuate 500m radius around Faizabad storage facilities.",
                "risks": [
                    {"name": "Toxic Smoke Plume", "probability": 95, "time": "T+10 min", "preemptive_action": "Distribute hazmat masks to responders and shut down local HVACs"},
                    {"name": "Secondary Explosions", "probability": 70, "time": "T+20 min", "preemptive_action": "Clear all emergency corridors of civilian vehicles"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Commuter Vulnerability", "status": "PASS", "details": "High transit density. Medical staging appropriately aggressive."}
                ],
                "verdict": "APPROVED",
                "mandated_conditions": []
            },
            "learning": {
                "original": "fire",
                "final": "hazmat_fire",
                "time_to_correct_seconds": 150,
                "confidence_collapse": "80% → 92%",
                "lessons": ["Wind vectors must be integrated immediately to predict chemical plume drift."],
                "recommendations": ["Link chemical warehouse registries with emergency GIS mapping."],
                "policy_recommendation": "Upgrade fire hydrants and establish dedicated hazmat response routes in Faizabad commercial areas. Estimated cost: PKR 340,000.",
                "cost_pkr": 340000,
                "model_updates": {"new_rule": "If fire reported at industrial node, auto-trigger wind-drift plume prediction.", "weight_changes": {"wind_vector_importance": 0.6}}
            }
        }
    },
    {
        "scenario_id": 7,
        "name": "Grid Failure & Power Outage in H-9",
        "crisis_type": "power_outage",
        "location": "H-9",
        "confidence": 0.88,
        "signals": [
            {"id": "sig_7_1", "source": "social", "text": "Entire H-9 sector has gone dark. No streetlights, no power in hospitals either!", "credibility": 0.93, "timestamp": "2026-05-20 20:00:00 PKT"},
            {"id": "sig_7_2", "source": "social", "text": "Generators at the university aren't kicking in. Trapped in the library elevator.", "credibility": 0.85, "timestamp": "2026-05-20 20:10:00 PKT"},
            {"id": "sig_7_3", "source": "field", "text": "IESCO Control: Main transmission line trip at H-9 grid station. ETA for fix unknown.", "credibility": 0.99, "timestamp": "2026-05-20 20:15:00 PKT"},
            {"id": "sig_7_4", "source": "traffic", "text": "Google Routes: Multiple minor accidents at intersections due to dead traffic lights.", "credibility": 0.88, "timestamp": "2026-05-20 20:20:00 PKT"},
            {"id": "sig_7_5", "source": "weather", "text": "OpenWeather: Clear, 30°C.", "credibility": 0.95, "timestamp": "2026-05-20 20:00:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "power_outage",
            "location": "H-9",
            "confidence": 0.88,
            "agent_summaries": {
                "signal_fusion": "Multiple cross-domain signals (social darkness reports, elevator entrapments, dead traffic lights, and IESCO official confirmation) definitively point to a massive sector-wide grid failure in H-9.",
                "devils_advocate": "Primary risk is not the outage itself, but the cascading failures: hospital ICU backups failing, and traffic accidents at unlit intersections. Response must pivot to secondary life-safety.",
                "resource_arbitration": "Allocated 0 boats, 3 ambulances (staged near hospitals), 6 police units (for intersection control), and 4 rescue teams (for elevator extractions).",
                "public_alert": "Advisory issued: Treat all intersections as 4-way stops. Avoid unnecessary travel. Do not use elevators.",
                "ethics": "H-9 contains major educational and medical institutions. Prioritizing police to hospitals to secure backup fuel lines ensures equitable protection of critical care patients."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 3, "police": 6, "field_teams": 4},
            "cascade": {
                "immediate_action": "Deploy mobile backup generators to H-9 critical public infrastructure.",
                "risks": [
                    {"name": "Hospital Backup Failure", "probability": 45, "time": "T+120 min", "preemptive_action": "Dispatch fuel tankers to H-9 hospital generators"},
                    {"name": "Traffic Gridlock/Accidents", "probability": 85, "time": "T+10 min", "preemptive_action": "Deploy traffic wardens to all major H-9 intersections"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Critical Infrastructure Equity", "status": "PASS", "details": "Hospitals prioritized for backup power support."}
                ],
                "verdict": "APPROVED",
                "mandated_conditions": []
            },
            "learning": {
                "original": "power_outage",
                "final": "critical_grid_failure",
                "time_to_correct_seconds": 180,
                "confidence_collapse": "75% → 88%",
                "lessons": ["Traffic light failures create immediate secondary crises faster than the power outage itself."],
                "recommendations": ["Install solar-battery backups on all major intersection traffic lights."],
                "policy_recommendation": "Mandate secondary fuel reserves for all commercial and institutional generators in H-9. Estimated cost: PKR 150,000.",
                "cost_pkr": 150000,
                "model_updates": {"new_rule": "Dispatch traffic police automatically upon IESCO grid trip alerts.", "weight_changes": {"traffic_police_priority": 0.8}}
            }
        }
    },
    {
        "scenario_id": 8,
        "name": "Toxic Gas Leak in E-7",
        "crisis_type": "gas_leak",
        "location": "E-7",
        "confidence": 0.89,
        "signals": [
            {"id": "sig_8_1", "source": "social", "text": "Strong smell of rotten eggs across E-7. Several neighbors complaining of nausea.", "credibility": 0.90, "timestamp": "2026-05-20 18:00:00 PKT"},
            {"id": "sig_8_2", "source": "social", "text": "My eyes are burning! What is in the air in E-7?", "credibility": 0.85, "timestamp": "2026-05-20 18:05:00 PKT"},
            {"id": "sig_8_3", "source": "field", "text": "SNGPL Patrol: Confirmed pressure drop in main distribution line serving E-7. Suspected major rupture.", "credibility": 0.97, "timestamp": "2026-05-20 18:15:00 PKT"},
            {"id": "sig_8_4", "source": "weather", "text": "OpenWeather: Wind speed 10km/h, stagnant air mass.", "credibility": 0.95, "timestamp": "2026-05-20 18:00:00 PKT"},
            {"id": "sig_8_5", "source": "traffic", "text": "Google Routes: Normal traffic flow.", "credibility": 0.80, "timestamp": "2026-05-20 18:10:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "gas_leak",
            "location": "E-7",
            "confidence": 0.89,
            "agent_summaries": {
                "signal_fusion": "Multiple reports of specific physiological symptoms (nausea, burning eyes) combined with SNGPL pressure drop data confirm a highly toxic gas leak in E-7.",
                "devils_advocate": "Stagnant weather conditions mean the gas will not dissipate quickly. Explosion risk is high if an ignition source is present. Upgrading response to extreme hazmat.",
                "resource_arbitration": "Allocated 0 boats, 6 ambulances, 5 police units, and 4 hazmat teams. Immediate focus is extraction and preventing ignition.",
                "public_alert": "Urgent evacuation order for E-7. Do NOT start vehicles or use electrical switches. Evacuate on foot cross-wind.",
                "ethics": "E-7 is an affluent sector, however, airborne toxins do not discriminate. Allocation verified to ensure no neighboring lower-income sectors (like F-8 margins) are ignored in the evacuation radius."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 6, "police": 5, "field_teams": 4},
            "cascade": {
                "immediate_action": "Shut off main gas valves to E-7 and isolate local power grid to prevent sparks.",
                "risks": [
                    {"name": "Mass Explosion", "probability": 85, "time": "T+15 min", "preemptive_action": "Cut electrical grid to E-7 entirely"},
                    {"name": "Respiratory Mass Casualties", "probability": 70, "time": "T+30 min", "preemptive_action": "Stage oxygen-equipped ambulances upwind"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Plume Radius Equity", "status": "PASS", "details": "Evacuation orders successfully cover all demographics in the projected 2km drift radius."}
                ],
                "verdict": "APPROVED",
                "mandated_conditions": []
            },
            "learning": {
                "original": "gas_leak",
                "final": "toxic_rupture",
                "time_to_correct_seconds": 245,
                "confidence_collapse": "60% → 89%",
                "lessons": ["Public often uses vehicles to evacuate, providing the ignition source that causes the explosion."],
                "recommendations": ["Update public alert templates to explicitly ban vehicle ignition during gas leaks."],
                "policy_recommendation": "Deploy IoT methane/H2S sniffers on main distribution nodes in E-7. Estimated cost: PKR 220,000.",
                "cost_pkr": 220000,
                "model_updates": {"new_rule": "If gas leak detected, auto-trigger power grid shutdown for the sector to eliminate spark risks.", "weight_changes": {"grid_isolation_priority": 1.5}}
            }
        }
    },
    {
        "scenario_id": 9,
        "name": "Multi-Vehicle Pileup in Rawalpindi",
        "crisis_type": "traffic_accident",
        "location": "Rawalpindi",
        "confidence": 0.94,
        "signals": [
            {"id": "sig_9_1", "source": "social", "text": "Horrific accident on Murree Road Rawalpindi. A tanker truck crashed into multiple cars! Fire everywhere.", "credibility": 0.91, "timestamp": "2026-05-20 11:00:00 PKT"},
            {"id": "sig_9_2", "source": "traffic", "text": "Google Routes: Complete standstill. Congestion score 1.0 spanning 3 kilometers.", "credibility": 0.98, "timestamp": "2026-05-20 11:05:00 PKT"},
            {"id": "sig_9_3", "source": "field", "text": "Traffic Police: Confirmed multi-vehicle pileup involving a fuel carrier. High risk of explosion. Casualties estimated >15.", "credibility": 0.99, "timestamp": "2026-05-20 11:10:00 PKT"},
            {"id": "sig_9_4", "source": "weather", "text": "OpenWeather: Light drizzle, roads slick.", "credibility": 0.95, "timestamp": "2026-05-20 11:00:00 PKT"},
            {"id": "sig_9_5", "source": "social", "text": "Ambulances can't get through the traffic jam! People are trapped.", "credibility": 0.88, "timestamp": "2026-05-20 11:15:00 PKT"}
        ],
        "pipeline_output": {
            "crisis_type": "traffic_accident",
            "location": "Rawalpindi",
            "confidence": 0.94,
            "agent_summaries": {
                "signal_fusion": "Field police confirmation of a fuel tanker pileup, combined with 1.0 congestion and slick weather data, creates a high-confidence mass casualty and secondary fire event on a major artery.",
                "devils_advocate": "The primary incident is the crash, but the operational bottleneck is the gridlock blocking emergency responders. Traffic clearing must precede medical extraction.",
                "resource_arbitration": "Allocated 0 boats, 8 ambulances, 10 police units, and 5 fire/rescue teams. A massive police deployment is required solely to clear access lanes via the hard shoulder.",
                "public_alert": "Murree Road completely closed. Seek alternate routes immediately. Keep emergency lanes clear.",
                "ethics": "Rawalpindi arterial roads serve critical commuter demographics. Delayed medical response due to gridlock poses severe equity issues. Helicopter medevac requested to bypass traffic inequity."
            },
            "vote_tally": {"deploy": 5, "verify": 0, "veto": 0},
            "resource_allocation": {"boats": 0, "ambulances": 8, "police": 10, "field_teams": 5},
            "cascade": {
                "immediate_action": "Position extra traffic wardens near main Rawalpindi entry roads to force an emergency corridor.",
                "risks": [
                    {"name": "Fuel Tanker Explosion", "probability": 85, "time": "T+10 min", "preemptive_action": "Deploy foam fire-suppression units immediately"},
                    {"name": "Response Delay Fatalities", "probability": 90, "time": "T+15 min", "preemptive_action": "Dispatch motorcycle paramedic units to weave through traffic"}
                ]
            },
            "ethics": {
                "checks": [
                    {"name": "Response Latency Equity", "status": "WARNING", "details": "Gridlock prevents standard ambulance access. Equity demands alternative medical delivery."}
                ],
                "verdict": "APPROVED_WITH_CONDITIONS",
                "mandated_conditions": ["dispatch_motorcycle_paramedics"]
            },
            "learning": {
                "original": "traffic_accident",
                "final": "mass_casualty_pileup",
                "time_to_correct_seconds": 320,
                "confidence_collapse": "85% → 94%",
                "lessons": ["Heavy ambulances are useless in 1.0 congestion scores.", "Fuel tanker accidents on arterial roads escalate non-linearly."],
                "recommendations": ["Develop a dedicated motorcycle paramedic fleet for extreme congestion events."],
                "policy_recommendation": "Install high-definition AI traffic monitoring cameras at Rawalpindi intersections. Estimated cost: PKR 150,000.",
                "cost_pkr": 150000,
                "model_updates": {"new_rule": "If congestion == 1.0 and casualties > 0, automatically deploy motorcycle paramedic fleet.", "weight_changes": {"motorcycle_dispatch_bias": 0.9}}
            }
        }
    }
]

output_dir = r"c:\Users\akbar\Desktop\Nazar-OS\backend\demo_scenarios"
os.makedirs(output_dir, exist_ok=True)

for i, scenario in enumerate(scenarios, 1):
    filepath = os.path.join(output_dir, f"scenario_{i}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(scenario, f, indent=2)

print("Successfully generated 9 rich scenarios.")
