import 'dart:convert';

import 'package:http/http.dart' as http;

class TranslationService {
  static final TranslationService _instance = TranslationService._internal();
  factory TranslationService() => _instance;
  TranslationService._internal();

  final Map<String, String> _cache = {};
  static const Map<String, String> _staticUiTranslations = {
    "Map": "نقشہ",
    "War Room": "وار روم",
    "Cascade": "تسلسل",
    "Ethics": "اخلاقیات",
    "Learning": "سیکھنا",
    "Report": "رپورٹ",
    "Demo Mode": "ڈیمو موڈ",
    "Live Mode": "لائیو موڈ",
    "START DEMO": "ڈیمو شروع کریں",
    "RESET": "دوبارہ ترتیب دیں",
    "START MONITORING": "نگرانی شروع کریں",
    "MONITORING ACTIVE": "نگرانی فعال ہے",
    "STOP": "روکیں",
    "FORCE INCIDENT": "واقعہ بنائیں",
    "SEARCH ONLINE": "آن لائن تلاش کریں",
    "Search Online Crises": "آن لائن بحران تلاش کریں",
    "Enter an optional query to search for online crisis events (e.g., 'heatwave in F-7' or 'floods in G-10').":
        "آن لائن بحرانی واقعات تلاش کرنے کے لیے اختیاری سوال درج کریں۔",
    "CANCEL": "منسوخ کریں",
    "SEARCH": "تلاش کریں",
    "Force incident signal pushed successfully.": "واقعہ سگنل کامیابی سے بھیج دیا گیا۔",
    "Searching online for active crises...": "فعال بحرانوں کے لیے آن لائن تلاش جاری ہے...",
    "No real crisis found for that query.": "اس سوال کے لیے کوئی حقیقی بحران نہیں ملا۔",
  };
  final String baseUrl = "http://localhost:8000";

  Future<String> translate(String text) async {
    final normalized = text.trim();
    if (normalized.isEmpty) return "";
    final cached = _cache[normalized];
    if (cached != null) return cached;
    final staticTranslation = _staticUiTranslations[normalized];
    if (staticTranslation != null) {
      _cache[normalized] = staticTranslation;
      return staticTranslation;
    }

    try {
      final response = await http.post(
        Uri.parse("$baseUrl/api/translate"),
        headers: {"Content-Type": "application/json"},
        body: json.encode({"text": normalized, "target": "ur"}),
      );
      if (response.statusCode == 200) {
        final Map<String, dynamic> data = json.decode(response.body);
        final translated = (data["translated"] ?? normalized).toString();
        _cache[normalized] = translated;
        return translated;
      }
    } catch (_) {
      // UI should never break because translation is unavailable.
    }

    _cache[normalized] = normalized;
    return normalized;
  }

  void clearCache() => _cache.clear();
}
