import 'package:app/supabase_config.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('accepts valid HTTP and HTTPS Supabase configuration', () {
    final http = SupabaseConfig.fromValues(
      url: 'http://10.0.2.2:55321',
      publishableKey: 'local-publishable-key',
    );
    final https = SupabaseConfig.fromValues(
      url: 'https://project.supabase.co',
      publishableKey: 'hosted-publishable-key',
    );

    expect(http.url, Uri.parse('http://10.0.2.2:55321'));
    expect(http.publishableKey, 'local-publishable-key');
    expect(https.url, Uri.parse('https://project.supabase.co'));
    expect(https.publishableKey, 'hosted-publishable-key');
  });

  test('rejects malformed URLs without exposing credential values', () {
    const secret = 'secret-publishable-key';

    expect(
      () => SupabaseConfig.fromValues(
        url: 'not a valid URL',
        publishableKey: secret,
      ),
      throwsA(
        isA<FormatException>()
            .having(
              (error) => error.message,
              'message',
              contains('SUPABASE_URL'),
            )
            .having(
              (error) => error.message,
              'message',
              isNot(contains(secret)),
            ),
      ),
    );
  });

  test('rejects unsupported Supabase URL schemes', () {
    expect(
      () => SupabaseConfig.fromValues(
        url: 'ftp://supabase.example',
        publishableKey: 'publishable-key',
      ),
      throwsA(
        isA<FormatException>().having(
          (error) => error.message,
          'message',
          contains('HTTP or HTTPS'),
        ),
      ),
    );
  });

  test('rejects an empty publishable key with an actionable error', () {
    expect(
      () => SupabaseConfig.fromValues(
        url: 'https://project.supabase.co',
        publishableKey: ' ',
      ),
      throwsA(
        isA<FormatException>().having(
          (error) => error.message,
          'message',
          contains('SUPABASE_PUBLISHABLE_KEY is required'),
        ),
      ),
    );
  });

  test('rejects a missing Supabase URL with an actionable error', () {
    expect(
      () => SupabaseConfig.fromValues(
        url: ' ',
        publishableKey: 'publishable-key',
      ),
      throwsA(
        isA<FormatException>().having(
          (error) => error.message,
          'message',
          contains('SUPABASE_URL is required'),
        ),
      ),
    );
  });
}
