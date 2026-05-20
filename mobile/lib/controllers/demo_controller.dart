import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:web_socket_channel/web_socket_channel.dart';
import '../services/api_service.dart';

/// NAZAR OS - Demo & State Management Controller
/// PKT Timezone (UTC+5). Fully dynamic, E2E state management.
class DemoController extends ChangeNotifier {
  int _currentPhase = 0;
  bool _isLoading = false;
  bool _isSearching = false;
  bool _isProcessingFieldReport = false;

  Map<String, dynamic>? _incidentData;
  Map<String, dynamic>? _correctionData;
  Map<String, dynamic>? _learningData;

  String _operationMode = "demo"; // "demo" | "live"
  bool _isLiveMonitoringActive = false;
  bool _isManualIncident =
      false; // Prevents idle mode from clearing search-loaded data
  bool _isIncidentActive =
      false; // Prevents new incidents from interrupting active phase progression

  List<Map<String, dynamic>> _scenariosList = [];
  int _currentScenarioIndex = 0;

  final List<Timer> _timers = [];
  Timer? _pollingTimer;
  WebSocketChannel? _wsChannel;
  int _idlePollingCyclesCount = 0; // Smart Idle Mode counter

  // Getters
  int get currentPhase => _currentPhase;
  bool get isLoading => _isLoading;
  bool get isSearching => _isSearching;
  bool get isProcessingFieldReport => _isProcessingFieldReport;
  Map<String, dynamic>? get incidentData => _incidentData;
  Map<String, dynamic>? get correctionData => _correctionData;
  Map<String, dynamic>? get learningData => _learningData;
  String get operationMode => _operationMode;
  bool get isLiveMonitoringActive => _isLiveMonitoringActive;
  List<Map<String, dynamic>> get scenariosList => _scenariosList;
  int get currentScenarioIndex => _currentScenarioIndex;
  bool get isDemoMode => _operationMode == "demo";
  bool get hasIncidentData => _incidentData != null;
  int get idlePollingCyclesCount => _idlePollingCyclesCount;

  DemoController() {
    fetchScenariosList();
  }

  // Switcing Modes
  Future<void> switchMode(String mode) async {
    if (_operationMode == mode) return;
    _isLoading = true;
    notifyListeners();
    try {
      await ApiService().switchMode(mode);
      _operationMode = mode;
      resetDemo();
      if (mode == "live") {
        await startLiveMonitoring();
      } else {
        await stopLiveMonitoring();
      }
      print("NAZAR OS: Switched operational mode to $mode");
    } catch (e) {
      print("NAZAR OS: Switch mode failed on backend: $e. Switched locally.");
      _operationMode = mode;
      resetDemo();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  // Load scenarios list from backend
  Future<void> fetchScenariosList() async {
    try {
      final list = await ApiService().getDemoScenarios();
      _scenariosList = List<Map<String, dynamic>>.from(list);
      notifyListeners();
    } catch (e) {
      print(
        "NAZAR OS: Scenario list fetch error: $e. Using standard fallbacks.",
      );
      _scenariosList = [
        {
          "scenario_id": 1,
          "name": "Urban Flood G-10",
          "crisis_type": "urban_flood",
        },
        {"scenario_id": 2, "name": "Heatwave F-7", "crisis_type": "heatwave"},
        {
          "scenario_id": 3,
          "name": "Earthquake I-8",
          "crisis_type": "earthquake",
        },
      ];
      notifyListeners();
    }
  }

  // Scenario Loading
  Future<void> loadScenario(int index) async {
    if (_isLoading) return; // Prevent duplicate loads
    if (_scenariosList.isEmpty) {
      await fetchScenariosList();
    }
    if (_scenariosList.isEmpty) return;

    resetDemo();
    _isLoading = true;
    notifyListeners();

    _currentScenarioIndex = index;
    final scenarioInfo = _scenariosList[index];
    final int scenarioId = scenarioInfo["scenario_id"] ?? (index + 1);

    try {
      final scenarioResult = await ApiService().loadDemoScenario(scenarioId);
      if (scenarioResult["status"] == "success" &&
          scenarioResult["data"] != null) {
        final Map<String, dynamic> data = _castMap(
          scenarioResult["data"] as Map,
        );
        _incidentData = _mergeWithFallback(data);
        _learningData = data["learning"];
        _correctionData = _mergeCorrectionWithFallback(data["correction"]);
        print("NAZAR OS: Scenario $scenarioId loaded successfully.");
      } else {
        print("NAZAR OS: Using scenario fallback.");
        _loadFallbackScenario(scenarioId);
      }
    } catch (e) {
      print("NAZAR OS: Network error loading scenario ($e). Using fallback.");
      _loadFallbackScenario(scenarioId);
    } finally {
      _isLoading = false;
      notifyListeners();
    }

    _scheduleAllPhases();
  }

  // Start Demo Scenario
  Future<void> startDemo() async {
    await loadScenario(_currentScenarioIndex);
  }

  // Cycle through next scenario
  Future<void> cycleNextScenario() async {
    if (_scenariosList.isEmpty) {
      await fetchScenariosList();
    }
    if (_scenariosList.isEmpty) return;

    int nextIndex = (_currentScenarioIndex + 1) % _scenariosList.length;
    await loadScenario(nextIndex);
  }

  // Next Scenario alias
  Future<void> nextScenario() async {
    await cycleNextScenario();
  }

  // Live Mode: Start Live Monitoring
  Future<void> startLiveMonitoring() async {
    if (_isLiveMonitoringActive) return;
    _isLoading = true;
    _isSearching = true;
    _incidentData = null;
    notifyListeners();
    try {
      await ApiService().startLiveMonitoring();
      _isLiveMonitoringActive = true;
      _operationMode = "live";
      resetDemo();
      _isSearching = true; // maintain searching state after reset
      _connectWebSocket();
      _startLivePolling();
      print("NAZAR OS: Live monitoring successfully started.");
    } catch (e) {
      print("NAZAR OS: Failed to start live monitoring: $e");
      _isSearching = false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  // Live Mode: Stop Live Monitoring
  Future<void> stopLiveMonitoring() async {
    if (!_isLiveMonitoringActive) return;
    _isLoading = true;
    notifyListeners();
    try {
      await ApiService().stopLiveMonitoring();
    } catch (e) {
      print("NAZAR OS: Failed to stop live monitoring on backend: $e");
    } finally {
      _isLiveMonitoringActive = false;
      _wsChannel?.sink.close();
      _wsChannel = null;
      resetDemo();
      _isLoading = false;
      notifyListeners();
      print("NAZAR OS: Live monitoring stopped cleanly.");
    }
  }

  // Force Live Incident
  Future<void> forceIncident() async {
    if (_isIncidentActive) {
      print(
        "NAZAR OS: Incident already active – ignoring forceIncident trigger.",
      );
      return;
    }
    _isLoading = true;
    notifyListeners();
    try {
      final Map<String, dynamic> res = await ApiService().forceIncident();
      final Map<String, dynamic> data = _castMap(res);
      _incidentData = _mergeWithFallback(data);
      _learningData = data["learning"];
      _correctionData = _mergeCorrectionWithFallback(data["correction"]);
      _isIncidentActive = true;
      _scheduleAllPhases();
      print("NAZAR OS: Forced incident loaded successfully.");
    } catch (e) {
      print("NAZAR OS: Failed to force incident: $e");
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  // Historical Crisis Search
  Future<void> searchHistorical(DateTime date) async {
    final String dateStr =
        "${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}";
    _isLoading = true;
    _operationMode = "live";
    _cancelAllTimers();
    _incidentData = null;
    _correctionData = null;
    _learningData = null;
    _currentPhase = 1;
    notifyListeners();
    try {
      final result = await ApiService().searchHistorical(date);
      if (result["status"] == "success" && result["data"] != null) {
        final Map<String, dynamic> data = _castMap(result["data"] as Map);
        _incidentData = _mergeWithFallback(data);
        _learningData = data["learning"];
        _correctionData = _mergeCorrectionWithFallback(data["correction"]);
        _currentPhase = 1;
        _scheduleAllPhases();
        print("NAZAR OS: Historical incident for $dateStr loaded.");
      } else {
        print("NAZAR OS: No historical incident found for $dateStr.");
        resetDemo();
      }
    } catch (e) {
      print("NAZAR OS: Error loading historical incident: $e");
      resetDemo();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  // Online Crisis Search
  Future<void> searchOnlineCrises(String? query) async {
    _isSearching = true;
    _operationMode = "live";
    _cancelAllTimers();
    _incidentData = null;
    _correctionData = null;
    _learningData = null;
    _currentPhase = 1;
    notifyListeners();
    try {
      final result = await ApiService().searchOnlineCrises(query);
      if (result["status"] == "success" && result["data"] != null) {
        final Map<String, dynamic> data = _castMap(result["data"] as Map);
        _incidentData = _mergeWithFallback(data);
        _learningData = data["learning"];
        _correctionData = _mergeCorrectionWithFallback(data["correction"]);
        _currentPhase = 1;
        _isManualIncident = true; // Lock out idle clearing
        _isIncidentActive = true; // Lock out new incident triggers
        _scheduleAllPhases();
        print("NAZAR OS: Search incident loaded, scheduling phases.");
      } else if (result["status"] == "no_crisis_found") {
        print("NAZAR OS: Online Search returned no crisis.");
        resetDemo();
        throw Exception("no_crisis_found");
      } else {
        print("NAZAR OS: Online Search returned no crisis.");
        resetDemo();
      }
    } catch (e) {
      print("NAZAR OS: Error during online search: $e");
      resetDemo();
      rethrow;
    } finally {
      _isSearching = false;
      notifyListeners();
    }
  }

  // Field Report Submission E2E
  Future<Map<String, dynamic>?> submitFieldReportAndStartIncident(
    String text,
    String? location,
    XFile? mediaFile, {
    String? socialLink,
    bool? useAsNewIncident,
  }) async {
    if (_isProcessingFieldReport) return null;
    _isProcessingFieldReport = true;
    notifyListeners();
    try {
      final result = await ApiService().submitFieldReport(
        text,
        location,
        mediaFile,
        socialLink: socialLink,
        useAsNewIncident: useAsNewIncident,
      );
      final action = result["action"]?.toString();

      if (action == "new_incident" && result["incident"] is Map) {
        final Map<String, dynamic> data = _castMap(result["incident"] as Map);
        _cancelAllTimers();
        _incidentData = _mergeWithFallback(data);
        _learningData = data["learning"];
        _correctionData = _mergeCorrectionWithFallback(data["correction"]);
        _currentPhase = 1;
        _isSearching = false;
        _isManualIncident = true;
        _isIncidentActive = true;
        _scheduleAllPhases();
        print("NAZAR OS: Citizen report started a new incident pipeline.");
      } else if (action == "correction") {
        if (result["correction"] is Map) {
          _correctionData = _mergeCorrectionWithFallback(
            _castMap(result["correction"] as Map),
          );
        }
        if (result["learning"] is Map) {
          _learningData = _castMap(result["learning"] as Map);
        }
        _currentPhase = 6;
        notifyListeners();
        await Future.delayed(const Duration(seconds: 2));
        _currentPhase = 7;
        print("NAZAR OS: Citizen report processed as correction signal.");
      } else {
        print("NAZAR OS: Citizen report accepted with no pipeline action.");
      }
      return result;
    } catch (e) {
      print("NAZAR OS: Field report submission failed: $e");
      rethrow;
    } finally {
      _isProcessingFieldReport = false;
      notifyListeners();
    }
  }

  Future<void> submitFieldReport(
    String text,
    String? location,
    XFile? mediaFile,
  ) async {
    await submitFieldReportAndStartIncident(text, location, mediaFile);
  }

  // Trigger Ground Correction (Vision Audit + Learning loop)
  Future<void> triggerCorrectionAndAdvance() async {
    final int prevPhase = _currentPhase;
    _currentPhase = 6; // Transition directly to CORRECTING phase
    notifyListeners();
    try {
      final correctionResult = await ApiService().triggerCorrection();
      _correctionData = _mergeCorrectionWithFallback(correctionResult);
      notifyListeners();

      await Future.delayed(
        const Duration(seconds: 2),
      ); // verify correction banner

      _currentPhase = 7; // Transition directly to LEARNING review phase
      final learningResult = await ApiService().getPostIncidentLearning();
      _learningData = _castMap(learningResult);
      print(
        "NAZAR OS: Correction loop completed. Post-Incident review initialized.",
      );
      notifyListeners();
    } catch (e) {
      print("NAZAR OS: Ground correction trigger failed: $e");
      _currentPhase = prevPhase;
      notifyListeners();
    }
  }

  // Background Websocket Synchronization
  void _connectWebSocket() {
    _wsChannel?.sink.close();
    _wsChannel = null;

    final wsUrl =
        ApiService().baseUrl
            .replaceAll("http://", "ws://")
            .replaceAll("https://", "wss://") +
        "/ws";
    print("NAZAR OS: Connecting E2E WebSocket to $wsUrl");

    try {
      _wsChannel = WebSocketChannel.connect(Uri.parse(wsUrl));
      _wsChannel!.stream.listen(
        (messageStr) {
          _onWebSocketMessage(messageStr.toString());
        },
        onError: (err) {
          print("NAZAR OS: WebSocket error: $err");
        },
        onDone: () {
          print("NAZAR OS: WebSocket connection closed.");
        },
      );
    } catch (e) {
      print("NAZAR OS: WebSocket connection initialization failed: $e");
    }
  }

  void _onWebSocketMessage(String messageStr) {
    if (!_isLiveMonitoringActive) return;
    try {
      final Map<String, dynamic> message = json.decode(messageStr);
      if (message["type"] == "new_incident" && message["data"] != null) {
        // Guard: do not interrupt an already-progressing incident
        if (_isIncidentActive) {
          print(
            "NAZAR OS: WebSocket new_incident ignored – incident already active.",
          );
          return;
        }
        final Map<String, dynamic> data = _castMap(message["data"] as Map);
        _incidentData = _mergeWithFallback(data);
        _learningData = data["learning"];
        _correctionData = _mergeCorrectionWithFallback(data["correction"]);
        _idlePollingCyclesCount = 0; // reset active state
        _isSearching = false;
        _isIncidentActive = true;
        _scheduleAllPhases();
        notifyListeners();
      } else if (message["type"] == "no_incident") {
        _isSearching = false;
        if (!_isIncidentActive && !_isManualIncident) {
          _clearActiveIncident();
        }
      }
    } catch (e) {
      print("NAZAR OS: WebSocket message parsing failed: $e");
    }
  }

  // Polling fallback with Smart Idle Mode detection
  void _startLivePolling() {
    _pollingTimer?.cancel();
    _pollingTimer = Timer.periodic(const Duration(seconds: 30), (timer) async {
      if (!_isLiveMonitoringActive) {
        timer.cancel();
        return;
      }
      try {
        final result = await ApiService().getLiveIncident();
        if (result["status"] == "new" && result["data"] != null) {
          // Guard: do not interrupt an already-progressing incident
          if (_isIncidentActive) {
            print(
              "NAZAR OS: Polling new incident ignored – incident already active.",
            );
            return;
          }
          final Map<String, dynamic> data = _castMap(result["data"] as Map);
          _incidentData = _mergeWithFallback(data);
          _learningData = data["learning"];
          _correctionData = _mergeCorrectionWithFallback(data["correction"]);
          _idlePollingCyclesCount = 0;
          _isSearching = false;
          _isIncidentActive = true;
          _scheduleAllPhases();
          notifyListeners();
        } else if (result["status"] == "no_incident") {
          _isSearching = false;
          _idlePollingCyclesCount++;
          if (_idlePollingCyclesCount >= 2) {
            _clearActiveIncident();
          }
        } else {
          // status is "no_new" or "searching"
          // DO NOT increment or clear if we already have an active progressing incident!
          if (_incidentData == null) {
            _idlePollingCyclesCount++;
            if (_idlePollingCyclesCount >= 2) {
              _clearActiveIncident();
            }
          }
        }
      } catch (e) {
        print("NAZAR OS: Polling error: $e");
      }
    });
  }

  void _clearActiveIncident() {
    if (_isManualIncident || _isIncidentActive) {
      print("NAZAR OS: Smart Idle Mode suppressed – incident is active.");
      return;
    }
    _incidentData = null;
    _correctionData = null;
    _learningData = null;
    _currentPhase = 0;
    _cancelAllTimers();
    notifyListeners();
    print("NAZAR OS: Smart Idle Mode triggered. Cleared state.");
  }

  // Timer Phase Schedulers
  void _scheduleAllPhases() {
    _cancelAllTimers();
    _schedulePhase(1, 0);
    _schedulePhase(2, 25);
    _schedulePhase(3, 55);
    _schedulePhase(4, 100);
    _schedulePhase(5, 160);
    _schedulePhase(6, 185);
    _schedulePhase(7, 240);
  }

  void _schedulePhase(int phase, int seconds) {
    final timer = Timer(Duration(seconds: seconds), () {
      _currentPhase = phase;
      print(
        "🔔 [NAZAR OS PHASE ADVANCEMENT] Phase $phase activated at T+$seconds seconds.",
      );
      notifyListeners();

      // Prevent Phase 7 loop: halt polling and clear active flags
      if (phase == 7) {
        _pollingTimer?.cancel();
        _isManualIncident = false; // Allow idle cleanup after full cycle
        _isIncidentActive = false; // Allow new incidents after full cycle
        print("🔔 [NAZAR OS] Phase 7 reached. System ready for next incident.");
      }
    });
    _timers.add(timer);
  }

  void _cancelAllTimers() {
    for (var timer in _timers) {
      timer.cancel();
    }
    _timers.clear();
  }

  void resetDemo() {
    _cancelAllTimers();
    if (_isManualIncident || _isIncidentActive) {
      print("NAZAR OS: resetDemo suppressed – incident is active.");
      return;
    }
    _incidentData = null;
    _correctionData = null;
    _learningData = null;
    _currentPhase = 0;
    _idlePollingCyclesCount = 0;
    _isSearching = false;
    _isIncidentActive = false;
    notifyListeners();
  }

  // Utilities
  Map<String, dynamic> _mergeWithFallback(Map<String, dynamic>? data) {
    if (data == null) return {};
    return _castMap(data);
  }

  Map<String, dynamic> _mergeCorrectionWithFallback(
    Map<String, dynamic>? data,
  ) {
    if (data == null) return {};
    Map<String, dynamic> source = data;
    if (data.containsKey("data") && data["data"] is Map) {
      source = Map<String, dynamic>.from(data["data"] as Map);
    } else if (data.containsKey("correction") && data["correction"] is Map) {
      source = Map<String, dynamic>.from(data["correction"] as Map);
    }
    return _castMap(source);
  }

  Map<String, dynamic> _castMap(Map map) {
    final Map<String, dynamic> result = {};
    map.forEach((key, value) {
      final String keyStr = key.toString();
      if (value is Map) {
        result[keyStr] = _castMap(value);
      } else if (value is List) {
        result[keyStr] = value.map((item) {
          if (item is Map) {
            return _castMap(item);
          }
          return item;
        }).toList();
      } else {
        result[keyStr] = value;
      }
    });
    return result;
  }

  void _loadFallbackScenario(int scenarioId) {
    final Map<String, dynamic> mockData = ApiService().getMockScenario(
      scenarioId,
    );
    _incidentData = _mergeWithFallback(mockData);
    _learningData = mockData["learning"];
    _correctionData = _mergeCorrectionWithFallback(mockData["correction"]);
  }

  @override
  void dispose() {
    _cancelAllTimers();
    _pollingTimer?.cancel();
    _wsChannel?.sink.close();
    super.dispose();
  }
}
