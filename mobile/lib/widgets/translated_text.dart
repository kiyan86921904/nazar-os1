import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../services/language_provider.dart';
import '../services/translation_service.dart';

class TranslatedText extends StatelessWidget {
  final String text;
  final TextStyle? style;
  final TextAlign? textAlign;
  final TextOverflow? overflow;
  final int? maxLines;
  final bool uppercase;

  const TranslatedText(
    this.text, {
    super.key,
    this.style,
    this.textAlign,
    this.overflow,
    this.maxLines,
    this.uppercase = false,
  });

  @override
  Widget build(BuildContext context) {
    final isUrdu = context.watch<LanguageProvider>().isUrdu;
    final displayText = uppercase ? text.toUpperCase() : text;
    if (!isUrdu || displayText.trim().isEmpty) {
      return Text(
        displayText,
        style: style,
        textAlign: textAlign,
        overflow: overflow,
        maxLines: maxLines,
      );
    }

    return FutureBuilder<String>(
      future: TranslationService().translate(displayText),
      builder: (context, snapshot) {
        return Text(
          snapshot.data ?? displayText,
          style: style,
          textAlign: textAlign ?? TextAlign.right,
          textDirection: TextDirection.rtl,
          overflow: overflow,
          maxLines: maxLines,
        );
      },
    );
  }
}
