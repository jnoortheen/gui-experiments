import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_calculator/main.dart';

void main() {
  testWidgets('Calculator basic addition test', (WidgetTester tester) async {
    await tester.pumpWidget(const CalculatorApp());

    expect(find.text('0'), findsWidgets);

    // Tap 7 + 8 =
    await tester.tap(find.text('7'));
    await tester.pump();
    expect(find.text('7'), findsWidgets);

    await tester.tap(find.text('+'));
    await tester.pump();

    await tester.tap(find.text('8'));
    await tester.pump();
    expect(find.text('8'), findsWidgets);

    await tester.tap(find.text('='));
    await tester.pump();

    expect(find.text('15'), findsOneWidget);
  });
}
