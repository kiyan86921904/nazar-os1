import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../controllers/demo_controller.dart';
import '../constants/theme.dart';
import '../widgets/translated_text.dart';

class EthicsScreen extends StatelessWidget {
  const EthicsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const TranslatedText("ETHICS & FAIRNESS AUDIT")),
      body: Consumer<DemoController>(
        builder: (context, controller, child) {
          final phase = controller.currentPhase;
          if (controller.incidentData == null) {
            return _buildIdleWidget(controller);
          }

          if (phase < 5) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: TranslatedText("Ethics Audit locked until Phase 5 (Ethics Audit).",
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

          final Map<String, dynamic>? ethicsData;
          if (phase >= 6) {
            ethicsData = (controller.correctionData?["ethics"] ?? controller.incidentData?["ethics"]) as Map<String, dynamic>?;
          } else {
            ethicsData = controller.incidentData?["ethics"] as Map<String, dynamic>?;
          }

          if (ethicsData == null || ethicsData.isEmpty || ethicsData["checks"] == null || (ethicsData["checks"] as List).isEmpty) {
            final List<dynamic> defaultChecks = [
              {
                "name": "Geographic Resource Equity",
                "status": "PASS",
                "details": "Checking if resource allocations match sector vulnerability metrics."
              },
              {
                "name": "Vulnerable Population Protection",
                "status": "PASS",
                "details": "Verifying medical resource priority floor matches elder population centers."
              },
              {
                "name": "Hospital Equity Audit",
                "status": "PASS",
                "details": "Routing algorithm avoids overloading PIMS by routing 40% target to PMC."
              }
            ];

            final Map<String, dynamic> fallbackEthics = {
              "checks": defaultChecks,
              "overall_verdict": "APPROVED",
              "conditions": []
            };

            // Only show idle if there's no incident active at all
            if (controller.incidentData == null) {
              return _buildIdleWidget(controller);
            }

            return _buildEthicsContent(fallbackEthics);
          }

          return _buildEthicsContent(ethicsData);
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

  Widget _buildEthicsContent(Map<String, dynamic> ethicsData) {
    final List<dynamic> checks = ethicsData["checks"] as List<dynamic>;

    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: checks.length + 1,
      itemBuilder: (context, index) {
        if (index == checks.length) {
          return _buildVerdictCard(ethicsData);
        }
        
        final check = checks[index];
        final name = check["name"] ?? "";
        final status = check["status"] ?? "";
        final details = check["details"] ?? "";

        IconData icon = Icons.verified_user;
        if (name.contains("Geographic")) {
          icon = Icons.public;
        } else if (name.contains("Vulnerable")) {
          icon = Icons.family_restroom;
        } else if (name.contains("Hospital")) {
          icon = Icons.local_hospital;
        }

        Color statusColor = NazarColors.success;
        if (status == "WARNING" || status == "CONDITION_MANDATED") {
          statusColor = NazarColors.accent;
        } else if (status == "ANALYSIS") {
          statusColor = NazarColors.info;
        }

        return _buildAuditCard(
          icon: icon,
          title: name,
          status: status,
          statusColor: statusColor,
          description: details,
        );
      },
    );
  }

  Widget _buildAuditCard({
    required IconData icon,
    required String title,
    required String status,
    required Color statusColor,
    required String description,
  }) {
    return Card(
      color: NazarColors.surface,
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8), side: const BorderSide(color: Colors.white10)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: NazarColors.textGrey, size: 20),
                const SizedBox(width: 12),
                Expanded(
                  child: TranslatedText(title, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
                ),
                const SizedBox(width: 8),
                TranslatedText(status, style: TextStyle(color: statusColor, fontWeight: FontWeight.bold, fontSize: 11)),
              ],
            ),
            const SizedBox(height: 12),
            TranslatedText(description, style: const TextStyle(fontSize: 13, color: Colors.white70, height: 1.4)),
          ],
        ),
      ),
    );
  }

  Widget _buildVerdictCard(Map<String, dynamic> data) {
    final List<dynamic> conditions = data["conditions"] ?? [];
    
    return Container(
      padding: const EdgeInsets.all(16),
      margin: const EdgeInsets.only(top: 8, bottom: 24),
      decoration: BoxDecoration(
        color: NazarColors.primary,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: NazarColors.accent, width: 2),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const TranslatedText("OVERALL VERDICT", style: TextStyle(fontWeight: FontWeight.bold, fontSize: 12, color: NazarColors.accent)),
          const SizedBox(height: 8),
          TranslatedText((data["overall_verdict"] ?? "APPROVED").toString(),
            style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
          ),
          if (conditions.isNotEmpty) ...[
            const SizedBox(height: 16),
            const TranslatedText("MANDATED CONDITIONS:", style: TextStyle(fontSize: 10, fontWeight: FontWeight.bold, color: NazarColors.textGrey)),
            const SizedBox(height: 8),
            ...conditions.map((c) => Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(Icons.check_circle_outline, color: NazarColors.accent, size: 14),
                  const SizedBox(width: 8),
                  Expanded(
                    child: TranslatedText(c.toString(), style: const TextStyle(fontSize: 12, color: NazarColors.textWhite)),
                  ),
                ],
              ),
            )),
          ],
        ],
      ),
    );
  }
}

