import 'dart:math';
import 'dart:typed_data';

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';

import '../constants/theme.dart';
import '../controllers/demo_controller.dart';
import '../services/api_service.dart';
import '../widgets/translated_text.dart';

class FieldReportScreen extends StatefulWidget {
  final VoidCallback onNavigateToWarRoom;

  const FieldReportScreen({super.key, required this.onNavigateToWarRoom});

  @override
  State<FieldReportScreen> createState() => _FieldReportScreenState();
}

class _FieldReportScreenState extends State<FieldReportScreen> {
  final _formKey = GlobalKey<FormState>();
  final _descriptionController = TextEditingController();
  final _locationController = TextEditingController();
  final _socialLinkController = TextEditingController();
  final _imagePicker = ImagePicker();

  bool _isAnalyzingLink = false;
  bool _isAcquiringLocation = false;
  bool _includeSocialEvidence = true;
  bool _forceNewIncident = false;
  String _locationStatus = kIsWeb ? "Satellite simulator ready" : "GPS idle";

  Map<String, dynamic>? _socialPreview;
  XFile? _selectedImage;
  Uint8List? _selectedImageBytes;

  final List<_SectorLock> _demoSectors = const [
    _SectorLock("Sector G-10/3", 33.6844, 73.0479),
    _SectorLock("Sector F-7/2", 33.7297, 73.0617),
    _SectorLock("Sector I-8/1", 33.6811, 73.0833),
    _SectorLock("Blue Area", 33.7166, 73.0718),
  ];

  @override
  void dispose() {
    _descriptionController.dispose();
    _locationController.dispose();
    _socialLinkController.dispose();
    super.dispose();
  }

  Future<void> _analyzeSocialLink() async {
    final url = _socialLinkController.text.trim();
    if (url.isEmpty) {
      _showSnack("Paste a social or news link first.", NazarColors.danger);
      return;
    }

    setState(() {
      _isAnalyzingLink = true;
      _socialPreview = null;
    });

    try {
      final result = await ApiService().analyzeSocialLink(url);
      setState(() {
        _socialPreview = Map<String, dynamic>.from(result["data"] as Map);
        _includeSocialEvidence = true;
      });
      final credibility = ((_socialPreview?["credibility"] as num?) ?? 0) * 100;
      _showSnack(
        "Link analyzed. Credibility ${credibility.toStringAsFixed(0)}%.",
        NazarColors.success,
      );
    } catch (e) {
      _showSnack("Link analysis failed: $e", NazarColors.danger);
    } finally {
      if (mounted) {
        setState(() {
          _isAnalyzingLink = false;
        });
      }
    }
  }

  void _acceptSocialContent() {
    final observation = _socialPreview?["observation"]?.toString().trim() ?? "";
    if (observation.isEmpty) return;

    final existing = _descriptionController.text.trim();
    _descriptionController.text = existing.isEmpty
        ? observation
        : "$existing\n\n$observation";
    final previewLocation = _socialPreview?["location"]?.toString();
    if (_locationController.text.trim().isEmpty &&
        previewLocation != null &&
        previewLocation.isNotEmpty) {
      _locationController.text = previewLocation;
    }
    setState(() {
      _includeSocialEvidence = true;
    });
    _showSnack(
      "Extracted link content added to the report.",
      NazarColors.accent,
    );
  }

  Future<void> _acquireLocation() async {
    setState(() {
      _isAcquiringLocation = true;
      _locationStatus = kIsWeb
          ? "Requesting satellite lock..."
          : "Checking location permissions...";
    });

    try {
      if (kIsWeb) {
        await Future.delayed(const Duration(milliseconds: 900));
        final lock = _demoSectors[Random().nextInt(_demoSectors.length)];
        _locationController.text = lock.displayText;
        setState(() {
          _locationStatus = "Satellite lock: ${lock.name}";
        });
        _showSnack(
          "Simulated lock resolved to ${lock.name}.",
          NazarColors.success,
        );
        return;
      }

      final serviceEnabled = await Geolocator.isLocationServiceEnabled();
      if (!serviceEnabled) {
        throw Exception("Location services are disabled.");
      }

      LocationPermission permission = await Geolocator.checkPermission();
      if (permission == LocationPermission.denied) {
        permission = await Geolocator.requestPermission();
      }
      if (permission == LocationPermission.denied ||
          permission == LocationPermission.deniedForever) {
        throw Exception("Location permission denied.");
      }

      setState(() {
        _locationStatus = "Acquiring GPS fix...";
      });
      final position = await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.high,
        timeLimit: const Duration(seconds: 10),
      );
      final sector = _nearestSector(position.latitude, position.longitude);
      _locationController.text =
          "${sector.name}, Islamabad (${position.latitude.toStringAsFixed(5)}, ${position.longitude.toStringAsFixed(5)})";
      setState(() {
        _locationStatus = "GPS lock: ${sector.name}";
      });
      _showSnack("GPS resolved to ${sector.name}.", NazarColors.success);
    } catch (e) {
      setState(() {
        _locationStatus = "Location failed: $e";
      });
      _showSnack("Location failed: $e", NazarColors.danger);
    } finally {
      if (mounted) {
        setState(() {
          _isAcquiringLocation = false;
        });
      }
    }
  }

  _SectorLock _nearestSector(double lat, double lon) {
    _SectorLock nearest = _demoSectors.first;
    double bestDistance = double.infinity;
    for (final sector in _demoSectors) {
      final distance =
          pow(lat - sector.latitude, 2) + pow(lon - sector.longitude, 2);
      if (distance < bestDistance) {
        bestDistance = distance.toDouble();
        nearest = sector;
      }
    }
    return nearest;
  }

  Future<void> _pickImage(ImageSource source) async {
    try {
      final picked = await _imagePicker.pickImage(
        source: source,
        maxWidth: 1280,
        maxHeight: 1280,
        imageQuality: 86,
      );
      if (picked == null) return;
      final bytes = await picked.readAsBytes();
      setState(() {
        _selectedImage = picked;
        _selectedImageBytes = bytes;
      });
      _showSnack("Image attached: ${picked.name}", NazarColors.accent);
    } catch (e) {
      _showSnack("Image selection failed: $e", NazarColors.danger);
    }
  }

  Future<void> _submit(DemoController controller) async {
    if (!_formKey.currentState!.validate()) return;

    final socialLink = _includeSocialEvidence
        ? _socialLinkController.text.trim()
        : "";
    try {
      final result = await controller.submitFieldReportAndStartIncident(
        _descriptionController.text.trim(),
        _locationController.text.trim(),
        _selectedImage,
        socialLink: socialLink.isEmpty ? null : socialLink,
        useAsNewIncident: _forceNewIncident ? true : null,
      );
      final action = result?["action"]?.toString() == "new_incident"
          ? "incident pipeline started"
          : "correction signal processed";
      _showSnack("Field report transmitted: $action.", NazarColors.success);
      widget.onNavigateToWarRoom();
    } catch (e) {
      _showSnack("Transmission failed: $e", NazarColors.danger);
    }
  }

  void _showSnack(String message, Color color) {
    if (!mounted) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message), backgroundColor: color));
  }

  @override
  Widget build(BuildContext context) {
    final controller = Provider.of<DemoController>(context);
    final isSubmitting = controller.isProcessingFieldReport;
    final busy = isSubmitting || _isAnalyzingLink || _isAcquiringLocation;

    return Scaffold(
      backgroundColor: NazarColors.primary,
      body: SafeArea(
        child: Form(
          key: _formKey,
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              _buildHeader(),
              const SizedBox(height: 18),
              _buildSocialPanel(isSubmitting),
              const SizedBox(height: 18),
              _buildReportPanel(isSubmitting),
              const SizedBox(height: 18),
              _buildLocationPanel(isSubmitting),
              const SizedBox(height: 18),
              _buildImagePanel(isSubmitting),
              const SizedBox(height: 18),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                value: _forceNewIncident,
                onChanged: isSubmitting
                    ? null
                    : (value) => setState(() => _forceNewIncident = value),
                activeThumbColor: NazarColors.accent,
                title: const TranslatedText(
                  "Force as new incident",
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                subtitle: const TranslatedText(
                  "Leave off to let the backend choose: new incident if idle, correction if an incident is active.",
                  style: TextStyle(color: Colors.white54, fontSize: 12),
                ),
              ),
              const SizedBox(height: 10),
              ElevatedButton.icon(
                onPressed: busy ? null : () => _submit(controller),
                icon: isSubmitting
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: Colors.black,
                        ),
                      )
                    : const Icon(Icons.send_rounded),
                label: TranslatedText(
                  isSubmitting ? "TRANSMITTING" : "TRANSMIT FIELD REPORT",
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: NazarColors.accent,
                  foregroundColor: Colors.black,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  textStyle: const TextStyle(
                    fontFamily: "Courier",
                    fontSize: 13,
                    fontWeight: FontWeight.bold,
                  ),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return const Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(Icons.campaign_rounded, color: NazarColors.accent, size: 26),
            SizedBox(width: 10),
            Expanded(
              child: TranslatedText(
                "CITIZEN SENTINEL",
                style: TextStyle(
                  color: NazarColors.accent,
                  fontFamily: "Courier",
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ],
        ),
        SizedBox(height: 6),
        TranslatedText(
          "Submit text, image, social evidence, and location as a first crisis signal or as ground-truth correction.",
          style: TextStyle(color: Colors.white60, height: 1.35),
        ),
      ],
    );
  }

  Widget _buildSocialPanel(bool isSubmitting) {
    final imageUrl =
        _socialPreview?["image_url"] ?? _socialPreview?["media_path"];
    final confidence =
        ((_socialPreview?["vision_confidence"] as num?) ?? 0) * 100;

    return _section(
      icon: Icons.link_rounded,
      title: "Social / News Link",
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: TextFormField(
                  controller: _socialLinkController,
                  enabled: !isSubmitting && !_isAnalyzingLink,
                  style: const TextStyle(color: Colors.white),
                  decoration: _inputDecoration("Paste URL"),
                ),
              ),
              const SizedBox(width: 10),
              IconButton.filled(
                onPressed: (isSubmitting || _isAnalyzingLink)
                    ? null
                    : _analyzeSocialLink,
                style: IconButton.styleFrom(
                  backgroundColor: NazarColors.accent,
                  foregroundColor: Colors.black,
                ),
                tooltip: "Analyze link",
                icon: _isAnalyzingLink
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: Colors.black,
                        ),
                      )
                    : const Icon(Icons.manage_search_rounded),
              ),
            ],
          ),
          if (_socialPreview != null) ...[
            const SizedBox(height: 12),
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(6),
                  child: SizedBox(
                    width: 86,
                    height: 64,
                    child: imageUrl is String && imageUrl.isNotEmpty
                        ? Image.network(
                            imageUrl,
                            fit: BoxFit.cover,
                            errorBuilder: (_, _, _) => _imageFallback(),
                          )
                        : _imageFallback(),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      TranslatedText(_socialPreview?["observation"]?.toString() ?? "No text extracted.",
                        maxLines: 4,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: Colors.white,
                          height: 1.35,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Wrap(
                        spacing: 8,
                        runSpacing: 8,
                        children: [
                          _pill(
                            "${(((_socialPreview?["credibility"] as num?) ?? 0) * 100).toStringAsFixed(0)}% credible",
                          ),
                          _pill("Vision ${confidence.toStringAsFixed(0)}%"),
                        ],
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: isSubmitting ? null : _acceptSocialContent,
                    icon: const Icon(Icons.add_rounded),
                    label: const TranslatedText("ACCEPT CONTENT"),
                    style: _outlineStyle(),
                  ),
                ),
                const SizedBox(width: 10),
                Tooltip(
                  message: "Include link evidence when submitting",
                  child: Switch(
                    value: _includeSocialEvidence,
                    activeThumbColor: NazarColors.accent,
                    onChanged: isSubmitting
                        ? null
                        : (value) =>
                              setState(() => _includeSocialEvidence = value),
                  ),
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildReportPanel(bool isSubmitting) {
    return _section(
      icon: Icons.notes_rounded,
      title: "Observation",
      child: TextFormField(
        controller: _descriptionController,
        enabled: !isSubmitting,
        minLines: 4,
        maxLines: 7,
        style: const TextStyle(color: Colors.white, height: 1.35),
        decoration: _inputDecoration(
          "Describe what you see: flood, fire, pipe burst, blocked routes...",
        ),
        validator: (value) => value == null || value.trim().isEmpty
            ? "Observation is required."
            : null,
      ),
    );
  }

  Widget _buildLocationPanel(bool isSubmitting) {
    return _section(
      icon: kIsWeb ? Icons.satellite_alt_rounded : Icons.gps_fixed_rounded,
      title: "Location",
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: (isSubmitting || _isAcquiringLocation)
                      ? null
                      : _acquireLocation,
                  icon: _isAcquiringLocation
                      ? const SizedBox(
                          width: 16,
                          height: 16,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : Icon(
                          kIsWeb
                              ? Icons.satellite_alt_rounded
                              : Icons.my_location_rounded,
                        ),
                  label: TranslatedText(kIsWeb ? "SATELLITE LOCK" : "GPS LOCK"),
                  style: _outlineStyle(),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: TranslatedText(_locationStatus,
                  style: const TextStyle(color: Colors.white54, fontSize: 12),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          TextFormField(
            controller: _locationController,
            enabled: !isSubmitting,
            style: const TextStyle(color: Colors.white),
            decoration: _inputDecoration("Sector, address, or coordinates"),
            validator: (value) => value == null || value.trim().isEmpty
                ? "Location is required."
                : null,
          ),
        ],
      ),
    );
  }

  Widget _buildImagePanel(bool isSubmitting) {
    return _section(
      icon: Icons.image_search_rounded,
      title: "Image Evidence",
      child: Column(
        children: [
          if (_selectedImageBytes != null)
            Stack(
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: Image.memory(
                    _selectedImageBytes!,
                    height: 190,
                    width: double.infinity,
                    fit: BoxFit.cover,
                  ),
                ),
                Positioned(
                  top: 8,
                  right: 8,
                  child: IconButton.filled(
                    onPressed: isSubmitting
                        ? null
                        : () => setState(() {
                            _selectedImage = null;
                            _selectedImageBytes = null;
                          }),
                    icon: const Icon(Icons.close_rounded),
                    tooltip: "Remove image",
                  ),
                ),
              ],
            )
          else
            Row(
              children: [
                if (!kIsWeb) ...[
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: isSubmitting
                          ? null
                          : () => _pickImage(ImageSource.camera),
                      icon: const Icon(Icons.photo_camera_rounded),
                      label: const TranslatedText("CAMERA"),
                      style: _outlineStyle(),
                    ),
                  ),
                  const SizedBox(width: 10),
                ],
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: isSubmitting
                        ? null
                        : () => _pickImage(ImageSource.gallery),
                    icon: Icon(
                      kIsWeb
                          ? Icons.upload_file_rounded
                          : Icons.photo_library_rounded,
                    ),
                    label: TranslatedText(kIsWeb ? "FILE PICKER" : "GALLERY"),
                    style: _outlineStyle(),
                  ),
                ),
              ],
            ),
          if (_selectedImage != null) ...[
            const SizedBox(height: 8),
            Align(
              alignment: Alignment.centerLeft,
              child: TranslatedText(_selectedImage!.name,
                style: const TextStyle(color: Colors.white54, fontSize: 12),
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _section({
    required IconData icon,
    required String title,
    required Widget child,
  }) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: NazarColors.surface,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.white.withValues(alpha: 0.08)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, color: NazarColors.accent, size: 18),
              const SizedBox(width: 8),
              TranslatedText(title.toUpperCase(),
                style: const TextStyle(
                  color: Colors.white,
                  fontFamily: "Courier",
                  fontSize: 12,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          child,
        ],
      ),
    );
  }

  InputDecoration _inputDecoration(String hint) {
    return InputDecoration(
      hintText: hint,
      hintStyle: const TextStyle(color: Colors.white30),
      filled: true,
      fillColor: NazarColors.surfaceLight,
      contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(8),
        borderSide: BorderSide.none,
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(8),
        borderSide: const BorderSide(color: NazarColors.accent),
      ),
    );
  }

  ButtonStyle _outlineStyle() {
    return OutlinedButton.styleFrom(
      foregroundColor: Colors.white,
      side: BorderSide(color: Colors.white.withValues(alpha: 0.18)),
      padding: const EdgeInsets.symmetric(vertical: 13),
      textStyle: const TextStyle(
        fontFamily: "Courier",
        fontSize: 12,
        fontWeight: FontWeight.bold,
      ),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
    );
  }

  Widget _pill(String text) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: NazarColors.accent.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: NazarColors.accent.withValues(alpha: 0.25)),
      ),
      child: TranslatedText(text,
        style: const TextStyle(
          color: NazarColors.accent,
          fontFamily: "Courier",
          fontSize: 11,
        ),
      ),
    );
  }

  Widget _imageFallback() {
    return Container(
      color: Colors.white.withValues(alpha: 0.06),
      alignment: Alignment.center,
      child: const Icon(Icons.article_rounded, color: Colors.white38),
    );
  }
}

class _SectorLock {
  final String name;
  final double latitude;
  final double longitude;

  const _SectorLock(this.name, this.latitude, this.longitude);

  String get displayText =>
      "$name, Islamabad (${latitude.toStringAsFixed(4)}, ${longitude.toStringAsFixed(4)})";
}

