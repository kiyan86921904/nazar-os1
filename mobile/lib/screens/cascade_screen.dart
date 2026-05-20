import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../controllers/demo_controller.dart';
import '../constants/theme.dart';
import '../widgets/translated_text.dart';

class CascadeScreen extends StatefulWidget {
  const CascadeScreen({super.key});

  @override
  State<CascadeScreen> createState() => _CascadeScreenState();
}

class _CascadeScreenState extends State<CascadeScreen> with SingleTickerProviderStateMixin {
  late AnimationController _pulseController;
  late Animation<double> _pulseAnimation;

  @override
  void initState() {
    super.initState();
    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1000),
    )..repeat(reverse: true);
    _pulseAnimation = Tween<double>(begin: 1.0, end: 1.8).animate(_pulseController);
  }

  @override
  void dispose() {
    _pulseController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const TranslatedText("CASCADE PREDICTIONS")),
      body: Consumer<DemoController>(
        builder: (context, controller, child) {
          if (controller.incidentData == null) {
            return _buildIdleWidget(controller);
          }



          final Map<String, dynamic>? cascadeData = controller.incidentData?["cascade"] as Map<String, dynamic>?;

          if (cascadeData == null || cascadeData["risks"] == null || (cascadeData["risks"] as List).isEmpty) {
            return _buildIdleWidget(controller);
          }

          // Filter out risks with null probability before sorting to prevent crash
          final List<dynamic> allRisks = List.from(cascadeData["risks"])
              .where((r) => r['probability'] != null && r['time_to_impact_min'] != null)
              .toList()
            ..sort((a, b) => (b['probability'] as num).compareTo(a['probability'] as num));

          final immediateActionText = (cascadeData["immediate_action"] as String?)?.isNotEmpty == true
              ? cascadeData["immediate_action"] as String
              : (cascadeData["immediate_preemptive_action"] as String?)?.isNotEmpty == true
                  ? cascadeData["immediate_preemptive_action"] as String
                  : "Dispatch Preemptive Response Teams";
          
          final immediateRisk = allRisks.firstWhere(
            (r) => r["preemptive_action"] == immediateActionText,
            orElse: () => allRisks.isNotEmpty ? allRisks.first : null,
          );

          final remainingRisks = allRisks.where((r) => r != immediateRisk).toList();

          return Column(
            children: [
              // 1. Immediate Preemptive Action Card
              Padding(
                padding: const EdgeInsets.all(16.0),
                child: _buildImmediateActionCard(immediateRisk, immediateActionText),
              ),
              
              const Divider(color: Colors.white10),
              
              // 2. Remaining Cascading Risks List
              Expanded(
                child: controller.currentPhase < 3 
                ? const Center(
                    child: Padding(
                      padding: EdgeInsets.all(24.0),
                      child: TranslatedText("Full cascade analysis locked until Phase 3.",
                        textAlign: TextAlign.center,
                        style: TextStyle(fontFamily: 'Courier', color: NazarColors.textGrey, fontWeight: FontWeight.bold),
                      ),
                    ),
                  )
                : ListView.builder(
                    padding: const EdgeInsets.symmetric(horizontal: 16),
                    itemCount: remainingRisks.length,
                    itemBuilder: (context, index) => _buildRiskCard(remainingRisks[index]),
                  ),
              ),
            ],
          );
        },
      ),
    );
  }

  Widget _buildIdleWidget(DemoController controller) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: TranslatedText("No live crisis detected. Start Live Monitoring or try Historical Search.",
          textAlign: TextAlign.center,
          style: TextStyle(
            fontFamily: 'Courier',
            fontWeight: FontWeight.bold,
            fontSize: 13,
            color: NazarColors.success,
            letterSpacing: 1.0,
            height: 1.4,
          ),
        ),
      ),
    );
  }

  Widget _buildImmediateActionCard(dynamic risk, String actionText) {
    return AnimatedBuilder(
      animation: _pulseAnimation,
      builder: (context, child) {
        return Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: NazarColors.surface,
            borderRadius: BorderRadius.circular(8),
            border: Border.all(
              color: NazarColors.accent.withOpacity(0.5 / _pulseAnimation.value),
              width: 2,
            ),
            boxShadow: [
              BoxShadow(
                color: NazarColors.accent.withOpacity(0.1 * _pulseAnimation.value),
                blurRadius: 10,
                spreadRadius: 2,
              )
            ],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Row(
                children: [
                  Icon(Icons.warning_amber_rounded, color: NazarColors.accent, size: 20),
                  SizedBox(width: 8),
                  TranslatedText("IMMEDIATE PREEMPTIVE ACTION",
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 12, color: NazarColors.accent),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              TranslatedText(actionText.toUpperCase(),
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: NazarColors.textWhite),
              ),
              const SizedBox(height: 8),
              TranslatedText("Estimated Impact Delay: T+${risk?['time_to_impact_min'] ?? '??'} min",
                style: const TextStyle(color: NazarColors.textGrey, fontSize: 13),
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _buildRiskCard(dynamic risk) {
    final int time = ((risk["time_to_impact_min"] ?? 15) as num).toInt();
    final double prob = ((risk["probability"] ?? 0.5) as num).toDouble();
    final Color timeColor = time < 20 ? NazarColors.danger : NazarColors.accent;

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: NazarColors.surface.withOpacity(0.5),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.white10),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              TranslatedText((risk["risk_name"] ?? "Cascading Threat").toString(), style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15)),
              Text("T+$time min", style: TextStyle(color: timeColor, fontWeight: FontWeight.bold, fontSize: 12)),
            ],
          ),
          const SizedBox(height: 4),
          TranslatedText((risk["trigger"] ?? "Trigger condition active").toString(), style: const TextStyle(color: NazarColors.textGrey, fontSize: 11)),
          const SizedBox(height: 8),
          TranslatedText((risk["effect"] ?? "Potential secondary failure").toString(), style: const TextStyle(color: NazarColors.accent, fontSize: 13)),
          const SizedBox(height: 12),
          Row(
            children: [
              const TranslatedText("PROBABILITY", style: TextStyle(fontSize: 9, color: NazarColors.textGrey)),
              const SizedBox(width: 8),
              Expanded(
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(2),
                  child: LinearProgressIndicator(
                    value: prob,
                    backgroundColor: Colors.white10,
                    color: prob > 0.5 ? NazarColors.danger : NazarColors.info,
                    minHeight: 4,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Text("${(prob * 100).toInt()}%", style: const TextStyle(fontSize: 10, fontWeight: FontWeight.bold)),
            ],
          ),
          const SizedBox(height: 8),
          TranslatedText("PREEMPTIVE: ${risk['preemptive_action'] ?? 'Inspect zone'}",
            style: const TextStyle(color: NazarColors.success, fontSize: 11, fontStyle: FontStyle.italic),
          ),
        ],
      ),
    );
  }
}

