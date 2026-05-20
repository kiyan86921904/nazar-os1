import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';
import 'package:flutter/foundation.dart';

import 'browser_launcher_stub.dart'
    if (dart.library.html) 'browser_launcher_web.dart'
    as browser_launcher;

/// NAZAR OS - API Orchestration Service
/// Handles communication with the FastAPI backend.
class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  // ─── CONNECTION CONFIGURATION ──────────────────────────────────────────────
  // For standard browser/simulator testing: keep "http://localhost:8000"
  // For Android Emulator testing: use "http://10.0.2.2:8000"
  // For Physical Device testing: use your PC's LAN IP (e.g., "http://192.168.1.100:8000")
  // Ensure the backend uvicorn is started with "--host 0.0.0.0" to accept external requests.
  final String baseUrl = "http://localhost:8000";

  bool useMockFallback = false;

  Future<String> translateText(String text, {String target = "ur"}) async {
    if (text.trim().isEmpty || target == "en") return text;
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/translate"),
        headers: {"Content-Type": "application/json"},
        body: json.encode({"text": text, "target": target}),
      );
      if (response.statusCode == 200) {
        final Map<String, dynamic> data = json.decode(response.body);
        return (data["translated"] ?? text).toString();
      }
      throw Exception("Failed to translate text: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (translateText): $e");
      return text;
    }
  }

  // ─── Endpoints ─────────────────────────────────────────────────────────────

  Future<Map<String, dynamic>> startIncident() async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/start-incident"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to start incident: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (startIncident): $e");
      if (useMockFallback) return _getMockStartIncident();
      rethrow;
    }
  }

  Future<Map<String, dynamic>> triggerCorrection() async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/trigger-correction"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to trigger correction: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (triggerCorrection): $e");
      if (useMockFallback) return _getMockCorrection();
      rethrow;
    }
  }

  Future<List<dynamic>> getConfidenceTimeline() async {
    try {
      final response = await http.get(
        Uri.parse("$baseUrl/api/confidence-timeline"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to get timeline: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (getConfidenceTimeline): $e");
      if (useMockFallback) return _getMockConfidenceTimeline();
      rethrow;
    }
  }

  Future<Map<String, dynamic>> getTimelineState(String timeKey) async {
    try {
      final response = await http.get(
        Uri.parse("$baseUrl/api/timeline-state/$timeKey"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to get timeline state: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (getTimelineState): $e");
      if (useMockFallback) return _getMockTimelineState(timeKey);
      rethrow;
    }
  }

  Future<Map<String, dynamic>> getPostIncidentLearning() async {
    try {
      final response = await http.get(Uri.parse("$baseUrl/api/post-incident"));
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception(
        "Failed to get post-incident learning: ${response.statusCode}",
      );
    } catch (e) {
      print("ApiService Error (getPostIncidentLearning): $e");
      if (useMockFallback) return _getMockPostIncident();
      rethrow;
    }
  }

  Future<void> downloadSocialPosts() async {
    final String url = "$baseUrl/api/export-social-posts";
    try {
      if (kIsWeb) {
        browser_launcher.openUrl(url);
        print("NAZAR OS Web: Triggered social post download link.");
      } else {
        final response = await http.get(Uri.parse(url));
        if (response.statusCode == 200) {
          print(
            "NAZAR OS Mobile: Social posts fetched: ${response.body.length} bytes.",
          );
        } else {
          throw Exception("Export failed: ${response.statusCode}");
        }
      }
    } catch (e) {
      print("ApiService Error (downloadSocialPosts): $e");
      rethrow;
    }
  }

  Future<Map<String, dynamic>> getLiveStatus() async {
    try {
      final response = await http.get(Uri.parse("$baseUrl/api/live-status"));
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to get live status: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (getLiveStatus): $e");
      if (useMockFallback) {
        return {"active": true, "last_crisis": null};
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> getLiveIncident() async {
    try {
      final response = await http.get(Uri.parse("$baseUrl/api/live-incident"));
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to get live incident: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (getLiveIncident): $e");
      if (useMockFallback) {
        return {"status": "no_new"};
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> submitFieldReport(
    String text,
    String? location,
    XFile? mediaFile, {
    String? socialLink,
    bool? useAsNewIncident,
  }) async {
    try {
      final uri = Uri.parse("$baseUrl/api/field-report");
      final request = http.MultipartRequest("POST", uri);

      request.fields["text"] = text;
      if (location != null && location.isNotEmpty) {
        request.fields["location"] = location;
      }
      if (socialLink != null && socialLink.trim().isNotEmpty) {
        request.fields["social_link"] = socialLink.trim();
      }
      if (useAsNewIncident != null) {
        request.fields["use_as_new_incident"] = useAsNewIncident.toString();
      }

      if (mediaFile != null) {
        // Read file bytes natively (100% cross-platform compatible on web and mobile!)
        final bytes = await mediaFile.readAsBytes();
        final multipartFile = http.MultipartFile.fromBytes(
          "media",
          bytes,
          filename: mediaFile.name,
        );
        request.files.add(multipartFile);
      }

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to submit field report: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (submitFieldReport): $e");
      if (useMockFallback) {
        return {
          "status": "success",
          "action": "correction",
          "report_id": "FR-MOCK12",
          "data": {
            "id": "FR-MOCK12",
            "timestamp": "T+4:30",
            "reporter": "Citizen Ground Sentinel",
            "location": location ?? "G-10/3",
            "observation": text,
            "credibility": 0.95,
            "social_link": socialLink,
            "processed": false,
          },
        };
      }
      rethrow;
    }
  }

  Future<List<dynamic>> getDemoScenarios() async {
    try {
      final response = await http.get(Uri.parse("$baseUrl/api/demo-scenarios"));
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to get demo scenarios: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (getDemoScenarios): $e");
      if (useMockFallback) return _getMockDemoScenarios();
      rethrow;
    }
  }

  Future<Map<String, dynamic>> switchMode(String mode) async {
    try {
      final response = await http.put(
        Uri.parse("$baseUrl/api/mode"),
        headers: {"Content-Type": "application/json"},
        body: json.encode({"mode": mode}),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to switch mode: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (switchMode): $e");
      if (useMockFallback) {
        return {"status": "success", "mode": mode};
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> loadDemoScenario(int scenarioId) async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/load-demo-scenario/$scenarioId"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception(
        "Failed to load demo scenario $scenarioId: ${response.statusCode}",
      );
    } catch (e) {
      print("ApiService Error (loadDemoScenario): $e");
      if (useMockFallback) {
        return {"status": "success", "data": getMockScenario(scenarioId)};
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> startLiveMonitoring() async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/start-live-monitoring"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception(
        "Failed to start live monitoring: ${response.statusCode}",
      );
    } catch (e) {
      print("ApiService Error (startLiveMonitoring): $e");
      if (useMockFallback) {
        return {
          "status": "success",
          "mode": "live",
          "message": "Mock Live Monitoring Active",
        };
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> stopLiveMonitoring() async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/stop-live-monitoring"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to stop live monitoring: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (stopLiveMonitoring): $e");
      if (useMockFallback) {
        return {"status": "success", "message": "Mock live monitoring stopped"};
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> forceIncident() async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/force-incident"),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to force incident: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (forceIncident): $e");
      if (useMockFallback) {
        return {"status": "success", "message": "Mock incident forced"};
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> searchHistorical(
    DateTime date, {
    String? location,
  }) async {
    final String dateStr =
        "${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}";
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/search-historical"),
        headers: {"Content-Type": "application/json"},
        body: json.encode({"date": dateStr, "location": location}),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to search historical: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (searchHistorical): $e");
      if (useMockFallback) {
        final String crisisType =
            dateStr.contains("-05-") ||
                dateStr.contains("-06-") ||
                dateStr.contains("-07-") ||
                dateStr.contains("-08-")
            ? "heatwave"
            : "urban_flood";
        return {
          "status": "historical_incident",
          "data": {
            "incident_id": "HIST-OFFLINE-${dateStr.replaceAll('-', '')}",
            "crisis_type": crisisType,
            "confidence": 0.89,
            "location": location ?? "F-7",
            "resource_allocation": {
              "boats": crisisType == "urban_flood" ? 3 : 0,
              "ambulances": 2,
              "police": 2,
              "field_teams": 2,
            },
            "cascade": {
              "risks": [
                {
                  "risk_name": crisisType == "heatwave"
                      ? "Grid Overload"
                      : "Substation Waterlogging",
                  "time_to_impact_min": 15,
                  "probability": 0.75,
                  "trigger": "Rising telemetry",
                  "effect": "Secondary power blackouts",
                  "preemptive_action": "Grid power balancing",
                },
              ],
              "immediate_action":
                  "Activate alternative emergency triage center in Islamabad Markaz",
              "immediate_preemptive_action":
                  "Activate alternative emergency triage center in Islamabad Markaz",
            },
            "learning": {
              "original_classification": crisisType == "heatwave"
                  ? "Heatwave"
                  : "Urban Flood",
              "final_classification": "infrastructure_failure",
              "time_to_correct_formatted": "4m 12s",
              "confidence_delta_formatted": "89% → 15%",
              "learning_outcomes": [
                {
                  "finding":
                      "Telemetry signals over-indexed on initial crisis markers.",
                  "recommendation":
                      "Adjust NLP credibility scaling constraints.",
                },
              ],
              "policy_recommendation":
                  "Adopt proactive automated crisis mitigations.",
              "model_update": {
                "new_rule":
                    "High-credibility citizen sensors override initial NLP social indexes.",
                "weight_changes": {"social": 0.4, "citizen": 0.95},
              },
            },
          },
        };
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> searchOnlineCrises(String? query) async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/search-online-crises"),
        headers: {"Content-Type": "application/json"},
        body: json.encode({"query": query}),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to search online crises: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (searchOnlineCrises): $e");
      if (useMockFallback) {
        final String ctype = query?.contains("heat") == true
            ? "heatwave"
            : "urban_flood";
        final String loc = query?.contains("heat") == true ? "F-7" : "G-10";
        return {
          "status": "success",
          "data": {
            "incident_id": "WEB-OFFLINE-SIMULATED",
            "crisis_type": ctype,
            "confidence": 0.90,
            "location": loc,
            "resource_allocation": {
              "boats": ctype == "urban_flood" ? 3 : 0,
              "ambulances": 2,
              "police": 2,
              "field_teams": 2,
            },
            "cascade": {
              "risks": [
                {
                  "risk_name": "Hospital Overload",
                  "time_to_impact_min": 15,
                  "probability": 0.75,
                  "trigger": "Rising casualty reporting",
                  "effect": "Secondary power blackouts",
                  "preemptive_action": "Deploy field clinic",
                },
              ],
              "immediate_action": "Activate alternate care site at Markaz",
              "immediate_preemptive_action":
                  "Activate alternate care site at Markaz",
            },
            "ethics": {
              "overall_verdict": "APPROVED_WITH_CONDITIONS",
              "conditions": ["minimum_2_ambulances_${loc.replaceAll('-', '')}"],
            },
            "learning": {
              "original_classification": ctype,
              "final_classification": ctype == "urban_flood"
                  ? "water_main_burst"
                  : "infrastructure_failure",
              "time_to_correct_formatted": "5m 45s",
              "confidence_delta_formatted": "86% → 15%",
              "learning_outcomes": [
                {
                  "finding": "NLP alerts over-indexed.",
                  "recommendation": "Adjust NLP credibility metrics.",
                },
              ],
            },
          },
        };
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> submitSocialLink(String url) async {
    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/analyze-social-link"),
        headers: {"Content-Type": "application/json"},
        body: json.encode({"url": url}),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      }
      throw Exception("Failed to analyze social link: ${response.statusCode}");
    } catch (e) {
      print("ApiService Error (submitSocialLink): $e");
      if (useMockFallback) {
        return _getMockSocialLinkSignal(url);
      }
      rethrow;
    }
  }

  Future<Map<String, dynamic>> analyzeSocialLink(String url) async {
    return submitSocialLink(url);
  }

  // ─── Mock Data Generators ─────────────────────────────────────────────────

  Map<String, dynamic> _getMockStartIncident() {
    return {
      "incident_id": "G10-001",
      "hypotheses": [
        {
          "crisis_id": "HYP-001",
          "location": "Sector G-10, Islamabad",
          "inferred_type": "urban_flood",
          "confidence": 0.86,
          "severity": 0.75,
          "reasoning_trace":
              "Fusing social keywords (doob gaya, sailab) with heavy rainfall (45mm/h) and traffic congestion.",
        },
      ],
      "devils_advocate": {
        "verdict": "APPROVE",
        "alternative_hypothesis":
            "Infrastructure drainage failure rather than systemic flood.",
        "reasoning_trace":
            "Probability of systemic flood (0.86) outweighs drainage failure (0.14).",
      },
      "council": {
        "resolution":
            "Deploy full emergency response. Activate Ethics Floor for F-7.",
        "conditions": ["minimum_2_ambulances_F7"],
      },
      "allocations": {
        "allocations": {
          "G-10": {"rescue_boats": 3, "police_units": 2, "field_teams": 1},
          "F-7": {"ambulances": 2, "police_units": 1},
        },
        "trade_off_statement":
            "Prioritized F-7 medical floor due to high vulnerability index.",
      },
      "cascade": {
        "risks": [
          {
            "risk_name": "Hospital Overload",
            "time_to_impact_min": 12,
            "probability": 0.67,
          },
          {
            "risk_name": "Secondary Accident",
            "time_to_impact_min": 18,
            "probability": 0.54,
          },
        ],
        "immediate_preemptive_action":
            "Activate alternate care site at G-10 community center",
      },
      "ethics": {
        "overall_verdict": "APPROVED_WITH_CONDITIONS",
        "conditions": ["minimum_2_ambulances_F7"],
      },
    };
  }

  Map<String, dynamic> _getMockCorrection() {
    return {
      "new_confidence": 0.09,
      "reclassified_type": "water_main_burst",
      "retraction": {
        "reason": "Field Team Alpha confirms 48-inch pipe rupture at G-10/3.",
        "correction_message":
            "Correction: Water accumulation due to pipe burst, not flood.",
      },
      "reassigned_resources": {
        "rescue_boats": 0,
        "water_tankers": 2,
        "police_units": 1,
      },
      "reasoning_trace":
          "Ground truth from high-credibility field report overrides social fusion.",
    };
  }

  List<dynamic> _getMockConfidenceTimeline() {
    return [
      {"time": "14:00", "confidence": 0.15},
      {"time": "14:15", "confidence": 0.45},
      {"time": "14:30", "confidence": 0.86},
      {"time": "15:00", "confidence": 0.09},
    ];
  }

  Map<String, dynamic> _getMockTimelineState(String key) {
    final states = {
      "T+10": {"congestion_G10": 0.85, "hospital_PIMS_load": 0.79},
      "T+30": {"congestion_G10": 0.61, "hospital_PIMS_load": 0.84},
      "T+60": {"congestion_G10": 0.28, "hospital_PIMS_load": 0.71},
    };
    return states[key] ?? {};
  }

  Map<String, dynamic> _getMockPostIncident() {
    return {
      "learning_outcomes": [
        {
          "finding": "Social signals over-indexed on flood keywords.",
          "recommendation": "Adjust NLP weights.",
        },
      ],
      "policy_recommendation": "Install pressure sensors on main pipelines.",
      "model_update": {
        "new_rule":
            "Field reports override all social signals if credibility > 0.9.",
      },
    };
  }

  List<dynamic> _getMockDemoScenarios() {
    return [
      {
        "scenario_id": 1,
        "name": "Urban Flood G-10",
        "location": "Sector G-10, Islamabad",
        "crisis_type": "urban_flood",
      },
      {
        "scenario_id": 2,
        "name": "Heatwave F-7",
        "location": "Sector F-7, Islamabad",
        "crisis_type": "heatwave",
      },
      {
        "scenario_id": 3,
        "name": "Earthquake I-8",
        "location": "Sector I-8, Islamabad",
        "crisis_type": "earthquake",
      },
    ];
  }

  Map<String, dynamic> getMockScenario(int scenarioId) {
    if (scenarioId == 2) {
      // Scenario 2: Heatwave F-7
      return {
        "incident_id": "HTW-F7-002",
        "hypotheses": [
          {
            "crisis_id": "crisis_f7_heatwave",
            "location": "Sector F-7, Islamabad",
            "inferred_type": "heatwave",
            "confidence": 0.92,
          },
        ],
        "council": {
          "positions": [
            {
              "agent_name": "Signal Fusion Agent",
              "vote": "deploy",
              "reasoning":
                  "44 degrees is extreme heat. Emergency cooling zones requested.",
            },
            {
              "agent_name": "Ethics Agent",
              "vote": "veto_condition",
              "reasoning":
                  "Ensure Sector F-7/4 low-income transit stops are priority.",
              "condition": "equity_cooling_stop_F7_4",
            },
          ],
          "vote_tally": {
            "deploy_count": 2,
            "verify_count": 0,
            "veto_present": true,
          },
          "resolution": "DEPLOY_WITH_ETHICS_FLOOR",
          "conditions": ["equity_cooling_stop_F7_4"],
        },
        "allocations": {
          "allocations": {
            "Sector F-7": {"cooling_vans": 3, "water_trucks": 4},
            "F-7/4": {"cooling_vans": 1},
          },
          "trade_off_statement":
              "Protected F-7/4 low-income workers while securing high-risk commercial zones.",
        },
        "cascade": {
          "risks": [
            {
              "risk_name": "Electrical Grid Overload",
              "time_to_impact_min": 45,
              "probability": 0.80,
            },
          ],
          "immediate_preemptive_action":
              "Grid power shaving and load balancing",
        },
        "ethics": {
          "overall_verdict": "APPROVED_WITH_CONDITIONS",
          "conditions": ["equity_cooling_stop_F7_4"],
        },
        "learning": {
          "learning_outcomes": [
            {
              "finding": "Rapid grid load balance prevented regional outages.",
              "recommendation": "Adopt proactive voltage scaling.",
            },
          ],
          "policy_recommendation":
              "Provide shaded awnings across F-7 bus stations.",
        },
      };
    } else if (scenarioId == 3) {
      // Scenario 3: Earthquake I-8
      return {
        "incident_id": "EQK-I8-003",
        "hypotheses": [
          {
            "crisis_id": "crisis_i8_earthquake",
            "location": "Sector I-8, Islamabad",
            "inferred_type": "earthquake",
            "confidence": 0.89,
          },
        ],
        "council": {
          "positions": [
            {
              "agent_name": "Signal Fusion Agent",
              "vote": "deploy",
              "reasoning":
                  "Tremors felt across I-8 high-rises. Evacuations in progress.",
            },
            {
              "agent_name": "Ethics Agent",
              "vote": "veto_condition",
              "reasoning": "Assess unreinforced brick framing in Sector I-8/1.",
              "condition": "equity_structural_checks_I8_1",
            },
          ],
          "vote_tally": {
            "deploy_count": 2,
            "verify_count": 0,
            "veto_present": true,
          },
          "resolution": "DEPLOY_WITH_ETHICS_FLOOR",
          "conditions": ["equity_structural_checks_I8_1"],
        },
        "allocations": {
          "allocations": {
            "Sector I-8": {"structural_engineers": 4, "heavy_machinery": 2},
            "I-8/1": {"structural_engineers": 2},
          },
          "trade_off_statement":
              "Prioritized older masonry blocks in I-8/1 while routing debris clearers.",
        },
        "cascade": {
          "risks": [
            {
              "risk_name": "Gas Main Fire Breakout",
              "time_to_impact_min": 15,
              "probability": 0.70,
            },
          ],
          "immediate_preemptive_action":
              "Shut off main gas supply valve for Sector I-8",
        },
        "ethics": {
          "overall_verdict": "APPROVED_WITH_CONDITIONS",
          "conditions": ["equity_structural_checks_I8_1"],
        },
        "learning": {
          "learning_outcomes": [
            {
              "finding": "Manual gas valve shutdown took 11 minutes.",
              "recommendation": "Integrate automated solenoid shutoffs.",
            },
          ],
          "policy_recommendation":
              "Enforce structural audits for buildings over 4 stories.",
        },
      };
    } else {
      // Default / Scenario 1: Urban Flood G-10
      return {
        "incident_id": "FLD-G10-001",
        "hypotheses": [
          {
            "crisis_id": "crisis_g10_flood",
            "location": "Sector G-10, Islamabad",
            "inferred_type": "urban_flood",
            "confidence": 0.86,
          },
        ],
        "council": {
          "positions": [
            {
              "agent_name": "Signal Fusion Agent",
              "vote": "deploy",
              "reasoning":
                  "42mm/hr rain + traffic gridlock G-10 boulevard confirms flood.",
            },
            {
              "agent_name": "Ethics Agent",
              "vote": "veto_condition",
              "reasoning": "Provide priority rescue floor to Sector G-10/4.",
              "condition": "priority_rescue_floor_G10_4",
            },
          ],
          "vote_tally": {
            "deploy_count": 2,
            "verify_count": 0,
            "veto_present": true,
          },
          "resolution": "DEPLOY_WITH_ETHICS_FLOOR",
          "conditions": ["priority_rescue_floor_G10_4"],
        },
        "allocations": {
          "allocations": {
            "G-10": {"rescue_boats": 4, "drainage_pumps": 2},
            "G-10/4": {"rescue_teams": 2},
          },
          "trade_off_statement":
              "Secured floor for low-income sectors while clearing key drainage points.",
        },
        "cascade": {
          "risks": [
            {
              "risk_name": "Power Grid Failure",
              "time_to_impact_min": 20,
              "probability": 0.75,
            },
          ],
          "immediate_preemptive_action":
              "Deploy mobile flood barriers to G-10 substation",
        },
        "ethics": {
          "overall_verdict": "APPROVED_WITH_CONDITIONS",
          "conditions": ["priority_rescue_floor_G10_4"],
        },
        "learning": {
          "learning_outcomes": [
            {
              "finding": "Substation protections delayed by manual dispatch.",
              "recommendation": "Automate protective gate triggers.",
            },
          ],
          "policy_recommendation":
              "Construct elevated boundary wall around G-10 substation.",
        },
      };
    }
  }

  Map<String, dynamic> _getMockSocialLinkSignal(String url) {
    return {
      "status": "success",
      "report_id": "SL-MOCK99",
      "data": {
        "id": "SL-MOCK99",
        "timestamp": "T+4:30",
        "reporter": "Social Media Link Sentinel",
        "location": "Sector G-10, Islamabad",
        "observation":
            "Extracted content from: $url. Local streams overflowing near sector markaz. Public advised to avoid travel.",
        "credibility": 0.85,
        "vision_confidence": 0.90,
        "processed": false,
      },
    };
  }
}
