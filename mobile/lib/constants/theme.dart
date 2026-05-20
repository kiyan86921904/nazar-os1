import 'package:flutter/material.dart';

/// NAZAR OS - Design System & Theme
/// Dark mode, high-contrast, professional aesthetics.
class NazarColors {
  static const Color primary = Color(0xFF0A0E1A);
  static const Color surface = Color(0xFF141824);
  static const Color accent = Color(0xFFF59E0B);
  static const Color success = Color(0xFF10B981);
  static const Color danger = Color(0xFFEF4444);
  static const Color info = Color(0xFF3B82F6);
  static const Color textWhite = Colors.white;
  static const Color textGrey = Color(0xFF94A3B8);
  static const Color surfaceLight = Color(0xFF1E2438);
}

final ThemeData nazarTheme = ThemeData(
  brightness: Brightness.dark,
  primaryColor: NazarColors.primary,
  scaffoldBackgroundColor: NazarColors.primary,
  cardColor: NazarColors.surface,
  colorScheme: const ColorScheme.dark(
    primary: NazarColors.accent,
    secondary: NazarColors.accent,
    surface: NazarColors.surface,
    background: NazarColors.primary,
    error: NazarColors.danger,
    onPrimary: Colors.black,
    onSecondary: Colors.black,
    onSurface: NazarColors.textWhite,
    onBackground: NazarColors.textWhite,
  ),
  textTheme: const TextTheme(
    displayLarge: TextStyle(
      fontSize: 24,
      fontWeight: FontWeight.bold,
      color: NazarColors.textWhite,
    ),
    titleLarge: TextStyle(
      fontSize: 18,
      fontWeight: FontWeight.bold,
      color: NazarColors.textWhite,
    ),
    bodyLarge: TextStyle(
      fontSize: 14,
      color: NazarColors.textWhite,
    ),
    bodyMedium: TextStyle(
      fontSize: 14,
      color: NazarColors.textWhite,
    ),
    bodySmall: TextStyle(
      fontSize: 12,
      color: NazarColors.textGrey,
    ),
    labelSmall: TextStyle(
      fontSize: 11,
      fontFamily: 'Courier',
      color: NazarColors.textWhite,
    ),
  ),
  appBarTheme: const AppBarTheme(
    backgroundColor: NazarColors.primary,
    elevation: 0,
    centerTitle: true,
  ),
);
