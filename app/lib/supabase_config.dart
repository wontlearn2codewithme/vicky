class SupabaseConfig {
  factory SupabaseConfig.fromEnvironment() => SupabaseConfig.fromValues(
    url: const String.fromEnvironment('SUPABASE_URL'),
    publishableKey: const String.fromEnvironment('SUPABASE_PUBLISHABLE_KEY'),
  );

  factory SupabaseConfig.fromValues({
    required String url,
    required String publishableKey,
  }) {
    final trimmedUrl = url.trim();
    if (trimmedUrl.isEmpty) {
      throw const FormatException('SUPABASE_URL is required.');
    }
    final uri = Uri.tryParse(trimmedUrl);
    if (uri == null || !uri.isAbsolute || uri.host.isEmpty) {
      throw const FormatException(
        'SUPABASE_URL must be a valid absolute HTTP or HTTPS URL.',
      );
    }
    if (uri.scheme != 'http' && uri.scheme != 'https') {
      throw const FormatException('SUPABASE_URL must use HTTP or HTTPS.');
    }
    final trimmedKey = publishableKey.trim();
    if (trimmedKey.isEmpty) {
      throw const FormatException('SUPABASE_PUBLISHABLE_KEY is required.');
    }
    return SupabaseConfig._(url: uri, publishableKey: trimmedKey);
  }

  const SupabaseConfig._({required this.url, required this.publishableKey});

  final Uri url;
  final String publishableKey;
}
