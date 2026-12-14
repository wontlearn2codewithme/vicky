import 'dart:io';

import 'package:app/main.dart' as app;
import 'package:app/supabase_config.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('starts the app against a live Supabase backend', (tester) async {
    await app.main();
    await tester.pumpAndSettle();

    expect(find.text('Vicky'), findsOneWidget);

    final config = SupabaseConfig.fromEnvironment();
    final client = HttpClient()
      ..connectionTimeout = const Duration(seconds: 10);
    try {
      // The PostgREST OpenAPI root requires a secret key when legacy keys are
      // disabled (hosted default); auth health accepts publishable keys everywhere.
      final request = await client.getUrl(
        config.url.resolve('/auth/v1/health'),
      );
      request.headers.set('apikey', config.publishableKey);
      final response = await request.close();
      await response.drain<void>();

      expect(response.statusCode, HttpStatus.ok);
    } finally {
      client.close();
    }
  });
}
