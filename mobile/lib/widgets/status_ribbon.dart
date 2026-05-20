import 'package:flutter/material.dart';
import '../constants/theme.dart';
import 'translated_text.dart';

/// NAZAR OS - Status Ribbon Widget
/// Displays real-time system state, threat counts, and council status.
class StatusRibbon extends StatelessWidget {
  final int currentPhase;

  const StatusRibbon({super.key, required this.currentPhase});

  Color _getBackgroundColor() {
    switch (currentPhase) {
      case 0:
      case 1:
        return const Color(0xFF1A1F2E);
      case 2:
        return const Color(0xFF2D1810);
      case 3:
      case 4:
        return const Color(0xFF1A2010);
      case 5:
      case 6:
        return const Color(0xFF2D1820);
      case 7:
        return const Color(0xFF102010);
      default:
        return const Color(0xFF1A1F2E);
    }
  }

  Map<String, String> _getPhaseData() {
    final data = {
      0: {"state": "MONITORING", "threats": "0", "council": "STANDBY"},
      1: {"state": "MONITORING", "threats": "2", "council": "STANDBY"},
      2: {"state": "ALERT", "threats": "2", "council": "CONVENING"},
      3: {"state": "DELIBERATING", "threats": "2", "council": "VOTING"},
      4: {"state": "RESPONDING", "threats": "2", "council": "RESOLVED"},
      5: {"state": "REVISING", "threats": "2", "council": "RECONVENING"},
      6: {"state": "CORRECTING", "threats": "1", "council": "CORRECTION ISSUED"},
      7: {"state": "STABLE", "threats": "0", "council": "LEARNING"},
    };
    return data[currentPhase] ?? data[0]!;
  }

  @override
  Widget build(BuildContext context) {
    final phaseData = _getPhaseData();
    final monoStyle = Theme.of(context).textTheme.labelSmall!;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      decoration: BoxDecoration(
        color: _getBackgroundColor(),
        border: Border(
          bottom: BorderSide(
            color: Colors.white.withOpacity(0.1),
            width: 1,
          ),
        ),
      ),
      child: Row(
        children: [
          Expanded(
            child: TranslatedText(
              "SYSTEM STATE: ${phaseData['state']}",
              style: monoStyle,
              overflow: TextOverflow.ellipsis,
            ),
          ),
          Expanded(
            child: TranslatedText(
              "THREATS: ${phaseData['threats']}",
              style: monoStyle.copyWith(color: NazarColors.accent),
              textAlign: TextAlign.center,
            ),
          ),
          Expanded(
            child: TranslatedText(
              "COUNCIL: ${phaseData['council']}",
              style: monoStyle,
              textAlign: TextAlign.right,
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ],
      ),
    );
  }
}
