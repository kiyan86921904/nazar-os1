import 'package:flutter/foundation.dart';

import 'translation_service.dart';

class LanguageProvider extends ChangeNotifier {
  bool _isUrdu = false;

  bool get isUrdu => _isUrdu;

  void setUrdu(bool value) {
    if (_isUrdu == value) return;
    _isUrdu = value;
    if (!value) {
      TranslationService().clearCache();
    }
    notifyListeners();
  }

  void toggle() => setUrdu(!_isUrdu);
}
