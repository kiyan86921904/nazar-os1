import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:fl_chart/fl_chart.dart';
import '../controllers/demo_controller.dart';
import '../constants/theme.dart';
import '../services/api_service.dart';
import '../widgets/translated_text.dart';

class WarRoomScreen extends StatefulWidget {
  const WarRoomScreen({super.key});

  @override
  State<WarRoomScreen> createState() => _WarRoomScreenState();
}

class _WarRoomScreenState extends State<WarRoomScreen> with SingleTickerProviderStateMixin {
  late AnimationController _pulseController;
  late Animation<double> _pulseAnimation;

  @override
  void initState() {
    super.initState();
    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 1),
    )..repeat(reverse: true);
    _pulseAnimation = Tween<double>(begin: 1.0, end: 1.4).animate(_pulseController);
  }

  @override
  void dispose() {
    _pulseController.dispose();
    super.dispose();
  }

  String _phaseTitle(int phase) {
    switch (phase) {
      case 1:
        return "Phase 1: Monitoring";
      case 2:
        return "Phase 2: Signal Fusion";
      case 3:
        return "Phase 3: Resource Arbitration";
      case 4:
        return "Phase 4: Public Alert";
      case 5:
        return "Phase 5: Ethics Review";
      case 6:
        return "Phase 6: Correction Audit";
      case 7:
        return "Phase 7: Post-Incident Learning";
      default:
        return "Phase 0: Standing By";
    }
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<DemoController>(
      builder: (context, controller, child) {
        final data = controller.incidentData;
        final phase = controller.currentPhase;

        if (controller.isSearching) {
          return Scaffold(
            appBar: AppBar(
              title: const TranslatedText("WAR ROOM OPERATIONS"),
              backgroundColor: NazarColors.primary,
            ),
            body: Center(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: const [
                    CircularProgressIndicator(
                      valueColor: AlwaysStoppedAnimation<Color>(NazarColors.accent),
                    ),
                    SizedBox(height: 20),
                    TranslatedText(
                      "ðŸŒ Searching for live crises...",
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontFamily: 'Courier',
                        fontWeight: FontWeight.bold,
                        fontSize: 14,
                        color: NazarColors.accent,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          );
        }

        if (data == null) {
          return Scaffold(
            appBar: AppBar(
              title: const TranslatedText("WAR ROOM OPERATIONS"),
              backgroundColor: NazarColors.primary,
            ),
            body: Center(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: TranslatedText(
                  "ðŸŸ¢ No live crisis detected. Start Live Monitoring or try Historical Search.",
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: NazarColors.success,
                        fontWeight: FontWeight.bold,
                      ),
                ),
              ),
            ),
          );
        }

        return Scaffold(
          appBar: AppBar(
            title: const TranslatedText("WAR ROOM OPERATIONS"),
            backgroundColor: NazarColors.primary,
            actions: [
              IconButton(
                  tooltip: "Download Scanned Posts",
                  icon: const Icon(Icons.download_rounded, color: NazarColors.accent),
                  onPressed: () async {
                    try {
                      await ApiService().downloadSocialPosts();
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(
                          content: Text("ðŸ“¥ Social posts download initiated successfully."),
                          backgroundColor: NazarColors.success,
                        ),
                      );
                    } catch (e) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(
                          content: Text("âŒ Download failed: $e"),
                          backgroundColor: NazarColors.danger,
                        ),
                      );
                    }
                  },
                ),
              const SizedBox(width: 8),
            ],
          ),
          body: Column(
            children: [
              // Operational Info Banner
              _buildInfoBanner(controller),

              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 6),
                child: TranslatedText(
                  _phaseTitle(phase),
                  style: const TextStyle(
                    fontFamily: 'Courier',
                    fontWeight: FontWeight.bold,
                    fontSize: 12,
                    color: NazarColors.accent,
                  ),
                ),
              ),

              if (controller.isProcessingFieldReport)
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.symmetric(vertical: 12),
                  color: NazarColors.accent.withOpacity(0.2),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      ScaleTransition(
                        scale: _pulseAnimation,
                        child: const Icon(Icons.wifi_tethering, color: NazarColors.accent, size: 16),
                      ),
                      const SizedBox(width: 8),
                      const TranslatedText(
                        "FIELD CONTRA-SIGNAL RECEIVED - RUNNING AUDIT...",
                        style: TextStyle(
                          fontFamily: 'Courier',
                          fontWeight: FontWeight.bold,
                          color: NazarColors.accent,
                          fontSize: 11,
                        ),
                      ),
                    ],
                  ),
                ),

              // 1. Interactive Confidence Timeline
              _buildConfidenceGraph(phase),

              // 2. Resource Allocations Badge Card
              _buildResourceAllocationCard(data),

              const Divider(color: Colors.white10, height: 1),

              // 3. Agent Summaries debate list
              Expanded(
                child: _buildAgentDebateList(controller, data),
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildInfoBanner(DemoController controller) {
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: NazarColors.surfaceLight,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.white.withOpacity(0.05)),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Row(
            children: [
              Icon(
                controller.operationMode == "demo" ? Icons.slideshow : Icons.sensors,
                color: NazarColors.accent,
                size: 16,
              ),
              const SizedBox(width: 8),
              TranslatedText(
                controller.operationMode == "demo" ? "DEMO ACTIVE" : "LIVE ACTIVE",
                style: const TextStyle(
                  fontFamily: 'Courier',
                  fontWeight: FontWeight.bold,
                  fontSize: 12,
                  color: Colors.white,
                ),
              ),
            ],
          ),
          if (controller.operationMode == "demo" && controller.incidentData != null)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: NazarColors.accent.withOpacity(0.1),
                borderRadius: BorderRadius.circular(4),
                border: Border.all(color: NazarColors.accent.withOpacity(0.3)),
              ),
              child: TranslatedText(
                (controller.incidentData!["name"] ?? "Crisis Scenario").toString(),
                style: const TextStyle(
                  fontFamily: 'Courier',
                  fontSize: 10,
                  color: NazarColors.accent,
                ),
              ),
            ),
          if (controller.operationMode == "live" && controller.incidentData != null && controller.incidentData!["date"] != null)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: NazarColors.danger.withOpacity(0.1),
                borderRadius: BorderRadius.circular(4),
                border: Border.all(color: NazarColors.danger.withOpacity(0.3)),
              ),
              child: TranslatedText(
                "Crisis Date: ${controller.incidentData!["date"]}",
                style: const TextStyle(
                  fontFamily: 'Courier',
                  fontSize: 10,
                  color: NazarColors.danger,
                ),
              ),
            )
          else
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: controller.isLiveMonitoringActive ? NazarColors.success.withOpacity(0.1) : Colors.white10,
                borderRadius: BorderRadius.circular(4),
                border: Border.all(
                  color: controller.isLiveMonitoringActive ? NazarColors.success.withOpacity(0.3) : Colors.white10,
                ),
              ),
              child: TranslatedText(
                controller.isLiveMonitoringActive ? "POLLING ACTIVE" : "IDLE",
                style: TextStyle(
                  fontFamily: 'Courier',
                  fontWeight: FontWeight.bold,
                  fontSize: 10,
                  color: controller.isLiveMonitoringActive ? NazarColors.success : Colors.white38,
                ),
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildConfidenceGraph(int phase) {
    // Generate graph timeline coordinates.
    // Falls back seamlessly to dynamic 6 spots depending on phase
    final List<FlSpot> spots = [
      const FlSpot(0, 71),
      const FlSpot(1, 78),
      const FlSpot(2, 86),
      const FlSpot(3, 42),
      const FlSpot(4, 9),
      const FlSpot(5, 5),
    ];

    return Container(
      height: 200,
      padding: const EdgeInsets.all(16),
      child: LineChart(
        LineChartData(
          gridData: const FlGridData(show: false),
          titlesData: FlTitlesData(
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                getTitlesWidget: (val, meta) {
                  const titles = ["T+0", "T+1:30", "T+3:00", "T+4:15", "T+4:30", "T+5:00"];
                  if (val.toInt() < titles.length) {
                    return Padding(
                      padding: const EdgeInsets.only(top: 8.0),
                      child: Text(titles[val.toInt()], style: const TextStyle(fontSize: 10, color: Colors.white54)),
                    );
                  }
                  return const SizedBox();
                },
              ),
            ),
            leftTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
          ),
          borderData: FlBorderData(show: false),
          lineBarsData: [
            LineChartBarData(
              spots: spots,
              isCurved: true,
              color: phase >= 6 ? NazarColors.danger : NazarColors.accent,
              barWidth: 3,
              dotData: FlDotData(
                show: true,
                getDotPainter: (spot, percent, barData, index) {
                  final color = index >= 4 ? NazarColors.danger : NazarColors.accent;
                  return FlDotCirclePainter(radius: 4, color: color, strokeWidth: 2, strokeColor: NazarColors.primary);
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildResourceAllocationCard(Map<String, dynamic> data) {
    int boats = 0;
    int ambulances = 0;
    int police = 0;
    int teams = 0;

    final resAlloc = data["resource_allocation"];
    if (resAlloc is Map) {
      boats = resAlloc["rescue_boats"] ?? resAlloc["boats"] ?? 0;
      ambulances = resAlloc["ambulances"] ?? 0;
      police = resAlloc["police_units"] ?? resAlloc["police"] ?? 0;
      teams = resAlloc["field_teams"] ?? resAlloc["drainage_crews"] ?? resAlloc["teams"] ?? 0;
    } else {
      final allocationsData = data["allocations"]?["allocations"];
      if (allocationsData is Map) {
        for (var sectorKey in allocationsData.keys) {
          final sectorData = allocationsData[sectorKey];
          if (sectorData is Map) {
            boats += (sectorData["rescue_boats"] ?? sectorData["boats"] ?? 0) as int;
            ambulances += (sectorData["ambulances"] ?? 0) as int;
            police += (sectorData["police_units"] ?? sectorData["police"] ?? 0) as int;
            teams += (sectorData["field_teams"] ?? sectorData["rescue_teams"] ?? sectorData["teams"] ?? 0) as int;
          }
        }
      }
    }

    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: NazarColors.surface,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: Colors.white.withOpacity(0.08)),
      ),
      child: Column(
        children: [
          Align(
            alignment: Alignment.centerLeft,
            child: TranslatedText(
              "Resource Allocation",
              style: const TextStyle(
                fontFamily: 'Courier',
                fontWeight: FontWeight.bold,
                fontSize: 11,
                color: Colors.white70,
              ),
            ),
          ),
          const SizedBox(height: 10),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              _allocationBadge("Boats", boats, NazarColors.accent),
              _allocationBadge("Ambulances", ambulances, NazarColors.info),
              _allocationBadge("Police", police, NazarColors.success),
              _allocationBadge("Field Teams", teams, NazarColors.accent),
            ],
          ),
        ],
      ),
    );
  }

  Widget _allocationBadge(String label, int count, Color color) {
    return Column(
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
          decoration: BoxDecoration(
            color: color.withOpacity(0.1),
            borderRadius: BorderRadius.circular(6),
            border: Border.all(color: color.withOpacity(0.4)),
          ),
          child: Text(
            "$count",
            style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.white),
          ),
        ),
        const SizedBox(height: 4),
        TranslatedText(label, style: const TextStyle(fontSize: 10, color: NazarColors.textGrey, fontWeight: FontWeight.bold)),
      ],
    );
  }

  Widget _buildAgentDebateList(DemoController controller, Map<String, dynamic> data) {
    final summaries = data["agent_summaries"] ?? {};
    final council = data["council"] ?? {};
    final resolution = council["resolution"] ?? "UNDER RESOLUTION";
    final tally = council["vote_tally"] ?? {};

    final keys = ["signal_fusion", "devils_advocate", "resource_arbitration", "public_alert", "ethics"];
    final names = {
      "signal_fusion": "Signal Fusion Agent",
      "devils_advocate": "Devil's Advocate Agent",
      "resource_arbitration": "Resource Arbitration Agent",
      "public_alert": "Public Alert Agent",
      "ethics": "Ethics Audit Agent"
    };

    final int phase = controller.currentPhase;

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        // Vote resolution banner
        Builder(
          builder: (context) {
            final bool isFinalized = phase >= 5;
            final voteTallyMap = data["vote_tally"] as Map<String, dynamic>? ?? tally as Map<String, dynamic>? ?? {};
            final int deployVotes = voteTallyMap["deploy"] ?? voteTallyMap["deploy_count"] ?? 0;
            final int verifyVotes = voteTallyMap["verify"] ?? voteTallyMap["verify_count"] ?? 0;
            final int vetoVotes = voteTallyMap["veto"] ?? (voteTallyMap["veto_present"] == true ? 1 : 0);

            return Container(
              margin: const EdgeInsets.only(bottom: 16),
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: isFinalized ? NazarColors.accent.withOpacity(0.05) : Colors.white.withOpacity(0.02),
                borderRadius: BorderRadius.circular(8),
                border: Border.all(color: isFinalized ? NazarColors.accent.withOpacity(0.3) : Colors.white24),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  TranslatedText(
                    isFinalized ? "RESOLUTION: $resolution" : "RESOLUTION: COMPUTING DECISION...",
                    style: TextStyle(
                      fontFamily: 'Courier',
                      fontWeight: FontWeight.bold,
                      color: isFinalized ? NazarColors.accent : NazarColors.textGrey,
                      fontSize: 12
                    ),
                  ),
                  TranslatedText(
                    isFinalized 
                      ? "DEPLOY: $deployVotes | VERIFY: $verifyVotes | VETO: $vetoVotes"
                      : "DEPLOY: -- | VERIFY: -- | VETO: --",
                    style: const TextStyle(fontFamily: 'Courier', color: Colors.white70, fontSize: 11, fontWeight: FontWeight.bold),
                  ),
                ],
              ),
            );
          }
        ),

        // Five Dynamic Agent Summaries
        ...keys.where((k) {
          final minPhase = {
            "signal_fusion": 1,
            "devils_advocate": 2,
            "resource_arbitration": 3,
            "public_alert": 4,
            "ethics": 5,
          }[k] ?? 1;
          return phase >= minPhase;
        }).map((k) {
          final summaryText = (summaries[k] ?? summaries[k.replaceFirst("_", " ")] ?? "Processing telemetry logs...").toString();

          return Container(
            margin: const EdgeInsets.only(bottom: 12),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: NazarColors.surfaceLight,
              borderRadius: BorderRadius.circular(8),
              border: Border.all(color: Colors.white10),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Expanded(
                      child: TranslatedText(
                        names[k] ?? k.toUpperCase(),
                        style: const TextStyle(
                          fontWeight: FontWeight.bold,
                          fontSize: 13,
                          color: Colors.white,
                        ),
                      ),
                    ),
                    const Icon(
                      Icons.check_circle_outline,
                      color: NazarColors.success,
                      size: 14,
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                TranslatedText(
                  summaryText,
                  style: const TextStyle(
                    fontSize: 12,
                    color: Colors.white70,
                    height: 1.4,
                    fontStyle: FontStyle.normal,
                  ),
                ),
                if (k == 'public_alert' && data["public_alert"] != null && (data["public_alert"]["sms_english"]?.isNotEmpty ?? false))
                  Container(
                    margin: const EdgeInsets.only(top: 12),
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: NazarColors.danger.withOpacity(0.1),
                      border: Border.all(color: NazarColors.danger.withOpacity(0.5)),
                      borderRadius: BorderRadius.circular(6),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        const TranslatedText("SIMULATED SMS", style: TextStyle(fontFamily: 'Courier', fontSize: 10, color: NazarColors.danger, fontWeight: FontWeight.bold)),
                        const SizedBox(height: 6),
                        TranslatedText((data["public_alert"]["sms_english"] ?? "").toString(), style: const TextStyle(fontSize: 11, color: Colors.white)),
                      ],
                    ),
                  )
              ],
            ),
          );
        }).toList(),
      ],
    );
  }
}


