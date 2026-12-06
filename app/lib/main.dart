import 'package:material_ui/material_ui.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import 'supabase_config.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final config = SupabaseConfig.fromEnvironment();
  await Supabase.initialize(
    url: config.url.toString(),
    publishableKey: config.publishableKey,
  );
  runApp(const VickyApp());
}

class VickyApp extends StatelessWidget {
  const VickyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return const MaterialApp(
      title: 'Vicky',
      home: Scaffold(body: Center(child: Text('Vicky'))),
    );
  }
}
