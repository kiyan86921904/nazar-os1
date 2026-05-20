import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import '../controllers/demo_controller.dart';
import '../constants/theme.dart';
import '../services/api_service.dart';
import '../widgets/translated_text.dart';

// â”€â”€ Sector â†’ Coordinate lookup (Islamabad / Rawalpindi) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
const Map<String, LatLng> _sectorCoords = {
  'g-10':        LatLng(33.6844, 73.0479),
  'g10':         LatLng(33.6844, 73.0479),
  'f-7':         LatLng(33.7280, 73.0530),
  'f7':          LatLng(33.7280, 73.0530),
  'i-8':         LatLng(33.6840, 73.0830),
  'i8':          LatLng(33.6840, 73.0830),
  'blue area':   LatLng(33.7280, 73.0850),
  'bluearea':    LatLng(33.7280, 73.0850),
  'faizabad':    LatLng(33.7030, 73.1080),
  'h-9':         LatLng(33.6600, 73.0800),
  'h9':          LatLng(33.6600, 73.0800),
  'e-7':         LatLng(33.7400, 73.0650),
  'e7':          LatLng(33.7400, 73.0650),
  'd-12':        LatLng(33.7550, 73.0200),
  'd12':         LatLng(33.7550, 73.0200),
  'rawalpindi':  LatLng(33.5650, 73.0160),
  'g-11':        LatLng(33.6950, 73.0250),
  'g11':         LatLng(33.6950, 73.0250),
  'f-6':         LatLng(33.7200, 73.0620),
  'f6':          LatLng(33.7200, 73.0620),
  'islamabad':   LatLng(33.6844, 73.0479),
};

const LatLng _islamabadCenter = LatLng(33.6844, 73.0479);

LatLng _resolveLocation(String? raw) {
  if (raw == null || raw.isEmpty) return _islamabadCenter;
  final key = raw.toLowerCase().trim();
  // Direct hit
  if (_sectorCoords.containsKey(key)) return _sectorCoords[key]!;
  // Partial match â€“ take the first key that the raw string contains
  for (final entry in _sectorCoords.entries) {
    if (key.contains(entry.key) || entry.key.contains(key)) {
      return entry.value;
    }
  }
  return _islamabadCenter;
}

// â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

class CityMapScreen extends StatefulWidget {
  const CityMapScreen({super.key});

  @override
  State<CityMapScreen> createState() => _CityMapScreenState();
}

class _CityMapScreenState extends State<CityMapScreen> {
  // Map controller for programmatic camera moves
  final MapController _mapController = MapController();

  // Timeline slider state (Phase 4+)
  double _sliderValue = 0;
  Map<String, dynamic> _timelineData = {};
  bool _sliderEnabled = false;

  // Track last location to avoid redundant animateTo calls
  String? _lastLocation;

  Future<void> _fetchTimelineData(double minutes) async {
    String key = 'T+10';
    if (minutes <= 10) {
      key = 'T+10';
    } else if (minutes <= 30) {
      key = 'T+30';
    } else {
      key = 'T+60';
    }
    try {
      final data = await ApiService().getTimelineState(key);
      if (mounted) setState(() => _timelineData = data);
    } catch (e) {
      debugPrint('Timeline fetch error: $e');
    }
  }

  void _maybeMoveMap(String? location) {
    if (location == null || location == _lastLocation) return;
    _lastLocation = location;
    final target = _resolveLocation(location);
    // slight delay lets the map finish building before animating
    Future.delayed(const Duration(milliseconds: 300), () {
      if (mounted) {
        _mapController.move(target, 13.5);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final controller = Provider.of<DemoController>(context);
    final phase = controller.currentPhase;
    final incident = controller.incidentData;
    final location = incident?['location'] as String?;
    final crisisType = incident?['crisis_type'] as String? ?? '';
    final confidence = (incident?['confidence'] as num?)?.toDouble() ?? 0.0;

    // Move camera whenever location changes
    _maybeMoveMap(location);

    // Enable timeline slider from Phase 4
    if (phase >= 4 && !_sliderEnabled) {
      _sliderEnabled = true;
      _fetchTimelineData(_sliderValue);
    } else if (phase < 4 && _sliderEnabled) {
      _sliderEnabled = false;
    }

    final crisisCoords = _resolveLocation(location);
    final hasIncident = incident != null;

    return Scaffold(
      appBar: AppBar(
        title: const TranslatedText('URBAN CRISIS MAP'),
        actions: [
          if (hasIncident)
            Padding(
              padding: const EdgeInsets.only(right: 12),
              child: Center(
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: NazarColors.danger.withOpacity(0.15),
                    borderRadius: BorderRadius.circular(4),
                    border: Border.all(color: NazarColors.danger.withOpacity(0.5)),
                  ),
                  child: Text(
                    'ðŸ“ ${location ?? "Islamabad"}',
                    style: const TextStyle(
                      fontFamily: 'Courier',
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      color: NazarColors.danger,
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
      body: Column(
        children: [
          // â”€â”€ Interactive OpenStreetMap â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
          Expanded(
            child: Stack(
              children: [
                FlutterMap(
                  mapController: _mapController,
                  options: MapOptions(
                    initialCenter: hasIncident ? crisisCoords : _islamabadCenter,
                    initialZoom: hasIncident ? 13.5 : 11.0,
                    interactionOptions: const InteractionOptions(
                      flags: InteractiveFlag.all,
                    ),
                  ),
                  children: [
                    // Base OSM tile layer â€“ free, no API key
                    TileLayer(
                      urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                      userAgentPackageName: 'com.nazaros.mobile',
                    ),

                    // Red crisis circle (only when incident is active)
                    if (hasIncident)
                      CircleLayer(
                        circles: [
                          CircleMarker(
                            point: crisisCoords,
                            radius: 600,           // metres
                            useRadiusInMeter: true,
                            color: NazarColors.danger.withOpacity(0.25),
                            borderColor: NazarColors.danger,
                            borderStrokeWidth: 2.5,
                          ),
                        ],
                      ),

                    // Pin marker at crisis centre
                    if (hasIncident)
                      MarkerLayer(
                        markers: [
                          Marker(
                            point: crisisCoords,
                            width: 48,
                            height: 48,
                            child: _PulsingPin(crisisType: crisisType),
                          ),
                        ],
                      ),
                  ],
                ),

                // â”€â”€ Overlay info card â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
                if (hasIncident)
                  Positioned(
                    top: 12,
                    left: 12,
                    child: _buildInfoOverlay(
                      location: location ?? 'Islamabad',
                      crisisType: crisisType,
                      confidence: confidence,
                      phase: phase,
                    ),
                  ),

                // â”€â”€ No incident idle state â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
                if (!hasIncident)
                  Positioned.fill(
                    child: IgnorePointer(
                      child: Center(
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
                          decoration: BoxDecoration(
                            color: Colors.black.withOpacity(0.6),
                            borderRadius: BorderRadius.circular(10),
                          ),
                          child: const TranslatedText('No active crisis - map showing Islamabad\nStart Live Monitoring or load a Demo Scenario',
                            textAlign: TextAlign.center,
                            style: TextStyle(
                              fontFamily: 'Courier',
                              color: NazarColors.success,
                              fontWeight: FontWeight.bold,
                              fontSize: 12,
                              height: 1.5,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),

          // â”€â”€ Timeline slider (Phase 4+) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
          if (_sliderEnabled) ...[
            const SizedBox(height: 8),
            _buildTimelineCard(),
            const SizedBox(height: 8),
            _buildSlider(),
            const SizedBox(height: 16),
          ],
        ],
      ),
    );
  }

  // â”€â”€ Info overlay card â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  Widget _buildInfoOverlay({
    required String location,
    required String crisisType,
    required double confidence,
    required int phase,
  }) {
    return Container(
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        color: Colors.black.withOpacity(0.75),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: NazarColors.danger.withOpacity(0.6)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          TranslatedText(crisisType.toUpperCase().replaceAll('_', ' '),
            style: const TextStyle(
              fontFamily: 'Courier',
              color: NazarColors.danger,
              fontWeight: FontWeight.bold,
              fontSize: 12,
            ),
          ),
          const SizedBox(height: 4),
          TranslatedText('Location: $location',
            style: const TextStyle(fontFamily: 'Courier', color: Colors.white, fontSize: 11),
          ),
          TranslatedText('Confidence: ${(confidence * 100).toInt()}%',
            style: const TextStyle(fontFamily: 'Courier', color: Colors.white70, fontSize: 11),
          ),
          TranslatedText('Phase $phase / 7',
            style: TextStyle(
              fontFamily: 'Courier',
              color: phase >= 5 ? NazarColors.success : NazarColors.accent,
              fontSize: 11,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  // â”€â”€ Timeline card â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
  Widget _buildTimelineCard() {
    if (_timelineData.isEmpty ||
        (_timelineData.containsKey('status') && _timelineData['status'] == 'no data')) {
      return Container(
        margin: const EdgeInsets.symmetric(horizontal: 16),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: NazarColors.surface,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: Colors.white10),
        ),
        child: const Center(
          child: Padding(
            padding: EdgeInsets.symmetric(vertical: 16),
            child: Column(
              children: [
                CircularProgressIndicator(color: NazarColors.accent),
                SizedBox(height: 12),
                TranslatedText('Waiting for live incident data...',
                  style: TextStyle(fontSize: 12, color: NazarColors.textGrey, fontWeight: FontWeight.bold),
                ),
              ],
            ),
          ),
        ),
      );
    }

    double congestion = 0.0;
    for (final key in _timelineData.keys) {
      if (key.startsWith('congestion_')) {
        congestion = (_timelineData[key] ?? 0.0) as double;
        break;
      }
    }
    final hospitalLoad = (_timelineData['hospital_PIMS_load'] ?? 0.0) as double;
    final activeRisks  = (_timelineData['cascade_risks_active'] ?? 0) as int;

    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NazarColors.surface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.white10),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          TranslatedText('PROJECTION: T+${_sliderValue.toInt()} MIN',
            style: const TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: NazarColors.accent),
          ),
          const SizedBox(height: 12),
          _dataRow('CONGESTION INDEX',    '${(congestion * 100).toInt()}%'),
          _dataRow('HOSPITAL LOAD',       '${(hospitalLoad * 100).toInt()}%'),
          _dataRow('ACTIVE CASCADE RISKS', '$activeRisks'),
        ],
      ),
    );
  }

  Widget _dataRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          TranslatedText(label, style: const TextStyle(fontSize: 12, color: NazarColors.textGrey)),
          Text(value, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.bold, color: NazarColors.accent)),
        ],
      ),
    );
  }

  Widget _buildSlider() {
    return Column(
      children: [
        Slider(
          value: _sliderValue,
          min: 0,
          max: 60,
          divisions: 6,
          activeColor: NazarColors.accent,
          inactiveColor: Colors.white10,
          onChanged: (val) {
            setState(() {
              _sliderValue = val;
              _fetchTimelineData(val);
            });
          },
        ),
        const Padding(
          padding: EdgeInsets.symmetric(horizontal: 16),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('T+0',  style: TextStyle(fontSize: 10, color: Colors.white54)),
              Text('T+10', style: TextStyle(fontSize: 10, color: Colors.white54)),
              Text('T+30', style: TextStyle(fontSize: 10, color: Colors.white54)),
              Text('T+60', style: TextStyle(fontSize: 10, color: Colors.white54)),
            ],
          ),
        ),
      ],
    );
  }
}

// â”€â”€ Pulsing pin widget â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class _PulsingPin extends StatefulWidget {
  final String crisisType;
  const _PulsingPin({required this.crisisType});

  @override
  State<_PulsingPin> createState() => _PulsingPinState();
}

class _PulsingPinState extends State<_PulsingPin> with SingleTickerProviderStateMixin {
  late final AnimationController _ctrl;
  late final Animation<double> _scale;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(milliseconds: 900))
      ..repeat(reverse: true);
    _scale = Tween<double>(begin: 0.85, end: 1.15).animate(
      CurvedAnimation(parent: _ctrl, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  IconData get _icon {
    final t = widget.crisisType.toLowerCase();
    if (t.contains('flood') || t.contains('water')) return Icons.water;
    if (t.contains('fire'))                         return Icons.local_fire_department;
    if (t.contains('earthquake'))                   return Icons.landslide;
    if (t.contains('heat'))                         return Icons.thermostat;
    if (t.contains('gas'))                          return Icons.gas_meter;
    if (t.contains('power') || t.contains('outage')) return Icons.bolt;
    if (t.contains('traffic') || t.contains('accident')) return Icons.car_crash;
    return Icons.warning_amber_rounded;
  }

  @override
  Widget build(BuildContext context) {
    return ScaleTransition(
      scale: _scale,
      child: Container(
        decoration: BoxDecoration(
          color: NazarColors.danger,
          shape: BoxShape.circle,
          boxShadow: [BoxShadow(color: NazarColors.danger.withOpacity(0.6), blurRadius: 10, spreadRadius: 3)],
        ),
        child: Icon(_icon, color: Colors.white, size: 26),
      ),
    );
  }
}

