import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../controllers/demo_controller.dart';
import '../constants/theme.dart';
import '../widgets/translated_text.dart';

class LearningScreen extends StatefulWidget {
  const LearningScreen({super.key});

  @override
  State<LearningScreen> createState() => _LearningScreenState();
}

class _LearningScreenState extends State<LearningScreen> {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const TranslatedText("POST-INCIDENT REVIEW")),
      body: Consumer<DemoController>(
        builder: (context, controller, child) {
          if (controller.incidentData == null) {
            return _buildIdleWidget(controller);
          }

          if (controller.currentPhase < 7) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: TranslatedText("Learning Outcomes locked until Phase 7 (Post-Incident Review).",
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Courier',
                    fontWeight: FontWeight.bold,
                    fontSize: 13,
                    color: NazarColors.textGrey,
                    letterSpacing: 1.0,
                    height: 1.4,
                  ),
                ),
              ),
            );
          }

          final data = controller.learningData;

          if (data == null || data.isEmpty) {
            return _buildIdleWidget(controller);
          }

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildStatsRow(data),
                const SizedBox(height: 24),
                _buildLearningOutcomes(data["learning_outcomes"]),
                const SizedBox(height: 24),
                _buildRecommendationBox(data["policy_recommendation"]),
                const SizedBox(height: 16),
                _buildModelUpdateBox(data["model_update"] as Map<String, dynamic>?),
              ],
            ),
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

  Widget _buildStatsRow(Map<String, dynamic> data) {
    final orig = data["original_classification"] ?? "Urban Flood";
    final fin = data["final_classification"] ?? "Water Main Burst";
    final time = data["time_to_correct_formatted"] ?? data["time_to_correct"] ?? "5m 47s";
    final conf = data["confidence_delta_formatted"] ?? data["confidence_collapse"] ?? "86% â†’ 9%";

    return Column(
      children: [
        Row(
          children: [
            _statCard("ORIGINAL HYPOTHESIS", orig, NazarColors.accent),
            const SizedBox(width: 12),
            _statCard("FINAL RESOLUTION", fin, NazarColors.info),
          ],
        ),
        const SizedBox(height: 16),
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: NazarColors.surface,
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: Colors.white.withOpacity(0.08)),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              Column(
                children: [
                  const TranslatedText("TIME TO CORRECT", style: TextStyle(fontSize: 10, color: NazarColors.textGrey, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 4),
                  Text(time.toString(), style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15)),
                ],
              ),
              Column(
                children: [
                  const TranslatedText("CONFIDENCE COLLAPSE", style: TextStyle(fontSize: 10, color: NazarColors.textGrey, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 4),
                  Text(conf.toString(), style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 15, color: NazarColors.danger)),
                ],
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _statCard(String label, String value, Color color) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: color.withOpacity(0.08),
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: color.withOpacity(0.3)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TranslatedText(label, style: TextStyle(fontSize: 9, fontWeight: FontWeight.bold, color: color)),
            const SizedBox(height: 6),
            TranslatedText(value.toString().toUpperCase(),
              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13, color: Colors.white),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLearningOutcomes(List<dynamic>? outcomes) {
    if (outcomes == null || outcomes.isEmpty) {
      return const SizedBox.shrink();
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const TranslatedText("LEARNING OUTCOMES", style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: NazarColors.textGrey)),
        const SizedBox(height: 12),
        ...outcomes.asMap().entries.map((entry) {
          final outcome = entry.value;
          final String finding = outcome["finding"] ?? "Anomaly markers analyzed.";
          final String recommendation = outcome["recommendation"] ?? "Proactive thresholds updated.";
          return _OutcomeCard(
            finding: finding,
            recommendation: recommendation,
            delay: entry.key * 300,
          );
        }),
      ],
    );
  }

  Widget _buildRecommendationBox(String? text) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NazarColors.accent.withOpacity(0.05),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: NazarColors.accent.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const TranslatedText("POLICY RECOMMENDATION", style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: NazarColors.accent)),
          const SizedBox(height: 8),
          TranslatedText(text ?? "Adopt automated vision telemetry audits across pipeline intersections.", style: const TextStyle(fontSize: 13, height: 1.4)),
        ],
      ),
    );
  }

  Widget _buildModelUpdateBox(Map<String, dynamic>? update) {
    if (update == null) return const SizedBox.shrink();
    final weights = update["weight_changes"] as Map<String, dynamic>?;
    final newRule = update["new_rule"] ?? "High credibility sensors prioritised.";

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NazarColors.info.withOpacity(0.05),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: NazarColors.info.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const TranslatedText("MODEL RULE UPDATE", style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: NazarColors.info)),
          const SizedBox(height: 8),
          TranslatedText(newRule.toString(), style: const TextStyle(fontSize: 12, height: 1.4, fontStyle: FontStyle.italic)),
          if (weights != null) ...[
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: weights.entries.map((e) => Chip(
                label: Text("${e.key}: +${e.value}", style: const TextStyle(fontSize: 9)),
                backgroundColor: NazarColors.info.withOpacity(0.15),
                side: BorderSide(color: NazarColors.info.withOpacity(0.3)),
                padding: EdgeInsets.zero,
                materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
              )).toList(),
            ),
          ],
        ],
      ),
    );
  }
}

class _OutcomeCard extends StatefulWidget {
  final String finding;
  final String recommendation;
  final int delay;

  const _OutcomeCard({required this.finding, required this.recommendation, required this.delay});

  @override
  State<_OutcomeCard> createState() => _OutcomeCardState();
}

class _OutcomeCardState extends State<_OutcomeCard> with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _fade;
  late Animation<Offset> _slide;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(vsync: this, duration: const Duration(milliseconds: 600));
    _fade = CurvedAnimation(parent: _controller, curve: Curves.easeIn);
    _slide = Tween<Offset>(begin: const Offset(0, 0.15), end: Offset.zero).animate(CurvedAnimation(parent: _controller, curve: Curves.easeOut));
    
    Future.delayed(Duration(milliseconds: widget.delay), () {
      if (mounted) _controller.forward();
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return FadeTransition(
      opacity: _fade,
      child: SlideTransition(
        position: _slide,
        child: Container(
          margin: const EdgeInsets.only(bottom: 12),
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: NazarColors.surface,
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: Colors.white.withOpacity(0.06)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              TranslatedText(widget.finding, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13, height: 1.4)),
              const SizedBox(height: 8),
              TranslatedText("RECOMMENDATION: ${widget.recommendation}",
                style: const TextStyle(fontSize: 11, color: Colors.white70, height: 1.4),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

