import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'constants/theme.dart';
import 'controllers/demo_controller.dart';
import 'services/language_provider.dart';
import 'screens/cascade_screen.dart';
import 'screens/city_map_screen.dart';
import 'screens/ethics_screen.dart';
import 'screens/learning_screen.dart';
import 'screens/war_room_screen.dart';
import 'screens/field_report_screen.dart';
import 'widgets/status_ribbon.dart';
import 'widgets/translated_text.dart';

void main() {
  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => DemoController()),
        ChangeNotifierProvider(create: (_) => LanguageProvider()),
      ],
      child: const NazarApp(),
    ),
  );
}

class NazarApp extends StatelessWidget {
  const NazarApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'NAZAR OS',
      theme: nazarTheme,
      debugShowCheckedModeBanner: false,
      home: const MainDashboard(),
    );
  }
}

class MainDashboard extends StatefulWidget {
  const MainDashboard({super.key});

  @override
  State<MainDashboard> createState() => _MainDashboardState();
}

class _MainDashboardState extends State<MainDashboard> {
  int _selectedIndex = 0;
  late final List<Widget> _screens;

  @override
  void initState() {
    super.initState();
    _screens = [
      const CityMapScreen(),
      const WarRoomScreen(),
      const CascadeScreen(),
      const EthicsScreen(),
      const LearningScreen(),
      FieldReportScreen(onNavigateToWarRoom: () {
        setState(() {
          _selectedIndex = 1; // War Room tab index
        });
      }),
    ];
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<DemoController>(
      builder: (context, controller, child) {
        final isUrdu = context.watch<LanguageProvider>().isUrdu;
        return Scaffold(
          backgroundColor: NazarColors.primary,
          body: SafeArea(
            child: Column(
              children: [
                // 1. Status Phase Ribbon
                StatusRibbon(currentPhase: controller.currentPhase),
                
                // 2. Responsive Operational Dashboard Mode Bar
                _buildModeDashboard(controller),
                
                // 3. Main Dashboard Screen Content
                Expanded(
                  child: Scaffold(
                    body: _screens[_selectedIndex],
                    bottomNavigationBar: BottomNavigationBar(
                      currentIndex: _selectedIndex,
                      onTap: (index) => setState(() => _selectedIndex = index),
                      type: BottomNavigationBarType.fixed,
                      backgroundColor: NazarColors.surface,
                      selectedItemColor: NazarColors.accent,
                      unselectedItemColor: NazarColors.textGrey,
                      selectedLabelStyle: const TextStyle(fontWeight: FontWeight.bold, fontSize: 11),
                      unselectedLabelStyle: const TextStyle(fontSize: 10),
                      items: [
                        BottomNavigationBarItem(
                          icon: const Icon(Icons.map_outlined),
                          activeIcon: const Icon(Icons.map),
                          label: isUrdu ? "نقشہ" : "Map",
                        ),
                        BottomNavigationBarItem(
                          icon: const Icon(Icons.gavel_outlined),
                          activeIcon: const Icon(Icons.gavel),
                          label: isUrdu ? "وار روم" : "War Room",
                        ),
                        BottomNavigationBarItem(
                          icon: const Icon(Icons.timeline_outlined),
                          activeIcon: const Icon(Icons.timeline),
                          label: isUrdu ? "تسلسل" : "Cascade",
                        ),
                        BottomNavigationBarItem(
                          icon: const Icon(Icons.balance_outlined),
                          activeIcon: const Icon(Icons.balance),
                          label: isUrdu ? "اخلاقیات" : "Ethics",
                        ),
                        BottomNavigationBarItem(
                          icon: const Icon(Icons.school_outlined),
                          activeIcon: const Icon(Icons.school),
                          label: isUrdu ? "سیکھنا" : "Learning",
                        ),
                        BottomNavigationBarItem(
                          icon: const Icon(Icons.campaign_outlined),
                          activeIcon: const Icon(Icons.campaign),
                          label: isUrdu ? "رپورٹ" : "Report",
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _buildModeDashboard(DemoController controller) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: NazarColors.surface,
        border: Border(bottom: BorderSide(color: Colors.white.withOpacity(0.08), width: 1)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Row 1: Mode Switcher Wrap
          Wrap(
            spacing: 8,
            runSpacing: 8,
            alignment: WrapAlignment.center,
            children: [
              _buildModeTabButton(
                icon: Icons.slideshow,
                label: "Demo Mode",
                isActive: controller.operationMode == "demo",
                onTap: () => controller.switchMode("demo"),
              ),
              _buildModeTabButton(
                icon: Icons.sensors,
                label: "Live Mode",
                isActive: controller.operationMode == "live",
                onTap: () => controller.switchMode("live"),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Consumer<LanguageProvider>(
            builder: (context, language, _) {
              return Center(
                child: SegmentedButton<bool>(
                  segments: const [
                    ButtonSegment<bool>(value: false, label: Text("English")),
                    ButtonSegment<bool>(value: true, label: Text("Urdu / اردو")),
                  ],
                  selected: {language.isUrdu},
                  onSelectionChanged: (selection) => language.setUrdu(selection.first),
                  style: ButtonStyle(
                    foregroundColor: WidgetStateProperty.all(Colors.white),
                    backgroundColor: WidgetStateProperty.resolveWith((states) {
                      return states.contains(WidgetState.selected)
                          ? NazarColors.accent.withOpacity(0.25)
                          : NazarColors.surfaceLight;
                    }),
                    side: WidgetStateProperty.all(
                      BorderSide(color: NazarColors.accent.withOpacity(0.35)),
                    ),
                  ),
                ),
              );
            },
          ),
          const SizedBox(height: 10),

          // Row 2: Mode Specific Interactive Control Actions Dashboard (Using Wrap for Responsive Safety)
          if (controller.operationMode == "demo")
            Wrap(
              spacing: 8,
              runSpacing: 8,
              alignment: WrapAlignment.center,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                ElevatedButton.icon(
                  onPressed: () {
                    if (controller.currentPhase == 0) {
                      controller.startDemo();
                    } else {
                      controller.resetDemo();
                    }
                  },
                  icon: Icon(
                    controller.currentPhase == 0 ? Icons.play_arrow : Icons.refresh,
                    size: 14,
                    color: Colors.white,
                  ),
                  label: TranslatedText(
                    controller.currentPhase == 0 ? "START DEMO" : "RESET",
                    style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: Colors.white),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: controller.currentPhase == 0 ? NazarColors.success : NazarColors.danger,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  ),
                ),
                ElevatedButton.icon(
                  onPressed: () => controller.cycleNextScenario(),
                  icon: const Icon(Icons.skip_next, size: 14, color: Colors.white),
                  label: TranslatedText(
                    "SCENARIO ${controller.currentScenarioIndex + 1}",
                    style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: Colors.white),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: NazarColors.surfaceLight,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  ),
                ),
              ],
            )
          else
            Wrap(
              spacing: 8,
              runSpacing: 8,
              alignment: WrapAlignment.center,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                ElevatedButton.icon(
                  onPressed: controller.isLiveMonitoringActive ? null : () => controller.startLiveMonitoring(),
                  icon: Icon(
                    Icons.radio_button_checked,
                    size: 14,
                    color: controller.isLiveMonitoringActive ? Colors.white54 : Colors.redAccent,
                  ),
                  label: TranslatedText(
                    controller.isLiveMonitoringActive ? "MONITORING ACTIVE" : "START MONITORING",
                    style: TextStyle(
                      fontWeight: FontWeight.bold,
                      fontSize: 11,
                      color: controller.isLiveMonitoringActive ? Colors.white54 : Colors.white,
                    ),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: controller.isLiveMonitoringActive
                        ? NazarColors.surfaceLight.withOpacity(0.5)
                        : NazarColors.success,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  ),
                ),
                if (controller.isLiveMonitoringActive) ...[
                  ElevatedButton.icon(
                    onPressed: () => controller.stopLiveMonitoring(),
                    icon: const Icon(Icons.stop, size: 14, color: Colors.white),
                    label: const TranslatedText(
                      "STOP",
                      style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: Colors.white),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: NazarColors.danger,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                    ),
                  ),
                  ElevatedButton.icon(
                    onPressed: () async {
                      await controller.forceIncident();
                      if (mounted) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: TranslatedText("Force incident signal pushed successfully."),
                            backgroundColor: NazarColors.success,
                          ),
                        );
                      }
                    },
                    icon: const Icon(Icons.flash_on, size: 14, color: Colors.white),
                    label: const TranslatedText(
                      "FORCE INCIDENT",
                      style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: Colors.white),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: NazarColors.accent,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                    ),
                  ),
                ],
                ElevatedButton.icon(
                  onPressed: () async {
                    final TextEditingController queryController = TextEditingController();
                    showDialog(
                      context: context,
                      builder: (context) {
                        return AlertDialog(
                          backgroundColor: NazarColors.surface,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(12),
                            side: BorderSide(color: Colors.white.withOpacity(0.08), width: 1),
                          ),
                          title: Row(
                            children: const [
                              Icon(Icons.search, color: NazarColors.accent, size: 20),
                              SizedBox(width: 8),
                              TranslatedText(
                                "Search Online Crises",
                                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.white),
                              ),
                            ],
                          ),
                          content: Column(
                            mainAxisSize: MainAxisSize.min,
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              const TranslatedText(
                                "Enter an optional query to search for online crisis events (e.g., 'heatwave in F-7' or 'floods in G-10').",
                                style: TextStyle(color: NazarColors.textGrey, fontSize: 12),
                              ),
                              const SizedBox(height: 16),
                              TextField(
                                controller: queryController,
                                style: const TextStyle(color: Colors.white, fontSize: 14),
                                decoration: InputDecoration(
                                  hintText: context.watch<LanguageProvider>().isUrdu
                                      ? "مثلاً، ہیٹ ویو، سیلاب، زلزلہ..."
                                      : "e.g., heatwave, flood, earthquake...",
                                  hintStyle: const TextStyle(color: NazarColors.textGrey, fontSize: 13),
                                  filled: true,
                                  fillColor: NazarColors.surfaceLight,
                                  border: OutlineInputBorder(
                                    borderRadius: BorderRadius.circular(8),
                                    borderSide: BorderSide.none,
                                  ),
                                  focusedBorder: OutlineInputBorder(
                                    borderRadius: BorderRadius.circular(8),
                                    borderSide: const BorderSide(color: NazarColors.accent, width: 1),
                                  ),
                                  contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                                ),
                              ),
                            ],
                          ),
                          actions: [
                            TextButton(
                              onPressed: () => Navigator.pop(context),
                              child: const TranslatedText(
                                "CANCEL",
                                style: TextStyle(color: NazarColors.textGrey, fontWeight: FontWeight.bold, fontSize: 12),
                              ),
                            ),
                            ElevatedButton(
                              onPressed: () async {
                                final String query = queryController.text.trim();
                                Navigator.pop(context);
                                if (mounted) {
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(
                                      content: TranslatedText(query.isEmpty
                                          ? "Searching online for active crises..."
                                          : "Searching online for: '$query'..."),
                                      backgroundColor: NazarColors.accent,
                                    ),
                                  );
                                }
                                try {
                                  await controller.searchOnlineCrises(query.isEmpty ? null : query);
                                } catch (e) {
                                  if (e.toString().contains("no_crisis_found")) {
                                    if (mounted) {
                                      ScaffoldMessenger.of(context).showSnackBar(
                                        const SnackBar(
                                          content: TranslatedText("No real crisis found for that query."),
                                          backgroundColor: NazarColors.danger,
                                        ),
                                      );
                                    }
                                  }
                                }
                              },
                              style: ElevatedButton.styleFrom(
                                backgroundColor: NazarColors.accent,
                                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                              ),
                              child: const TranslatedText(
                                "SEARCH",
                                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 12, color: Colors.black),
                              ),
                            ),
                          ],
                        );
                      },
                    );
                  },
                  icon: const Icon(Icons.search, size: 12, color: Colors.white),
                  label: const TranslatedText(
                    "SEARCH ONLINE",
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 11, color: Colors.white),
                  ),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: NazarColors.accent,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                  ),
                ),
              ],
            ),
        ],
      ),
    );
  }

  Widget _buildModeTabButton({
    required IconData icon,
    required String label,
    required bool isActive,
    required VoidCallback onTap,
  }) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(8),
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 250),
        width: 140,
        padding: const EdgeInsets.symmetric(vertical: 10),
        decoration: BoxDecoration(
          color: isActive ? NazarColors.accent.withOpacity(0.15) : Colors.transparent,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: isActive ? NazarColors.accent : Colors.white.withOpacity(0.08)),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, size: 14, color: isActive ? NazarColors.accent : NazarColors.textGrey),
            const SizedBox(width: 8),
            TranslatedText(
              label,
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 12,
                color: isActive ? Colors.white : NazarColors.textGrey,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

