import 'package:app/main.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('displays the Vicky placeholder', (tester) async {
    await tester.pumpWidget(const VickyApp());

    expect(find.text('Vicky'), findsOneWidget);
  });
}
