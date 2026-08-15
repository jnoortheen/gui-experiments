import 'package:flutter/material.dart';

void main() {
  runApp(const CalculatorApp());
}

class CalculatorApp extends StatelessWidget {
  const CalculatorApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Calculator - Flutter',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.light,
        colorSchemeSeed: Colors.blue,
        useMaterial3: true,
      ),
      darkTheme: ThemeData(
        brightness: Brightness.dark,
        colorSchemeSeed: Colors.blue,
        useMaterial3: true,
      ),
      themeMode: ThemeMode.system,
      home: const CalculatorHomePage(),
    );
  }
}

enum CalcOp { add, subtract, multiply, divide }

class CalculatorHomePage extends StatefulWidget {
  const CalculatorHomePage({super.key});

  @override
  State<CalculatorHomePage> createState() => _CalculatorHomePageState();
}

class _CalculatorHomePageState extends State<CalculatorHomePage> {
  String _currentDisplay = '0';
  double? _operand;
  CalcOp? _activeOp;
  bool _waitingForNextOperand = false;

  double _currentValue() {
    return double.tryParse(_currentDisplay) ?? 0.0;
  }

  void _updateDisplay(String text) {
    setState(() {
      _currentDisplay = text;
    });
  }

  void _calculate() {
    if (_operand == null || _activeOp == null) return;
    final left = _operand!;
    final right = _currentValue();
    double result = 0.0;

    switch (_activeOp!) {
      case CalcOp.add:
        result = left + right;
        break;
      case CalcOp.subtract:
        result = left - right;
        break;
      case CalcOp.multiply:
        result = left * right;
        break;
      case CalcOp.divide:
        if (right == 0.0) {
          _updateDisplay('Error');
          _operand = null;
          _activeOp = null;
          _waitingForNextOperand = true;
          return;
        }
        result = left / right;
        break;
    }

    if (result.isNaN || result.isInfinite) {
      _updateDisplay('Error');
    } else {
      String formatted = result.toStringAsFixed(8);
      while (formatted.contains('.') &&
          (formatted.endsWith('0') || formatted.endsWith('.'))) {
        if (formatted.endsWith('.')) {
          formatted = formatted.substring(0, formatted.length - 1);
          break;
        }
        formatted = formatted.substring(0, formatted.length - 1);
      }
      if (formatted.isEmpty || formatted == '-0') {
        formatted = '0';
      }
      _updateDisplay(formatted);
    }

    _operand = null;
    _activeOp = null;
    _waitingForNextOperand = true;
  }

  void _onDigit(String digit) {
    if (_waitingForNextOperand ||
        _currentDisplay == '0' ||
        _currentDisplay == 'Error') {
      _updateDisplay(digit);
      _waitingForNextOperand = false;
    } else if (_currentDisplay.length < 12) {
      _updateDisplay(_currentDisplay + digit);
    }
  }

  void _onDecimal() {
    if (_waitingForNextOperand || _currentDisplay == 'Error') {
      _updateDisplay('0.');
      _waitingForNextOperand = false;
    } else if (!_currentDisplay.contains('.')) {
      _updateDisplay('$_currentDisplay.');
    }
  }

  void _onOp(CalcOp op) {
    if (_operand != null && !_waitingForNextOperand) {
      _calculate();
    }
    _operand = _currentValue();
    _activeOp = op;
    _waitingForNextOperand = true;
  }

  void _onClear() {
    _updateDisplay('0');
    _operand = null;
    _activeOp = null;
    _waitingForNextOperand = false;
  }

  void _onToggleSign() {
    if (_currentDisplay == '0' || _currentDisplay == 'Error') return;
    if (_currentDisplay.startsWith('-')) {
      _updateDisplay(_currentDisplay.substring(1));
    } else {
      _updateDisplay('-$_currentDisplay');
    }
  }

  void _onPercentage() {
    final val = _currentValue() / 100.0;
    String formatted = val.toStringAsFixed(8);
    while (formatted.contains('.') &&
        (formatted.endsWith('0') || formatted.endsWith('.'))) {
      if (formatted.endsWith('.')) {
        formatted = formatted.substring(0, formatted.length - 1);
        break;
      }
      formatted = formatted.substring(0, formatted.length - 1);
    }
    if (formatted.isEmpty) {
      formatted = '0';
    }
    _updateDisplay(formatted);
  }

  Widget _buildButton(
    String label, {
    Color? bgColor,
    Color? fgColor,
    required VoidCallback onPressed,
  }) {
    return Expanded(
      child: Padding(
        padding: const EdgeInsets.all(4.0),
        child: ElevatedButton(
          style: ElevatedButton.styleFrom(
            backgroundColor: bgColor,
            foregroundColor: fgColor,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(8.0),
            ),
            padding: const EdgeInsets.symmetric(vertical: 16.0),
          ),
          onPressed: onPressed,
          child: Text(
            label,
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final opColor = Colors.orange;
    final opFgColor = Colors.white;
    final fnColor = isDark ? Colors.grey.shade700 : Colors.grey.shade300;
    final numColor = isDark ? Colors.grey.shade800 : Colors.grey.shade100;

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(12.0),
          child: Column(
            children: [
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(
                  horizontal: 16.0,
                  vertical: 24.0,
                ),
                decoration: BoxDecoration(
                  color: isDark ? Colors.grey.shade900 : Colors.grey.shade200,
                  borderRadius: BorderRadius.circular(8.0),
                ),
                child: Text(
                  _currentDisplay,
                  textAlign: TextAlign.right,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                    fontSize: 36,
                    fontWeight: FontWeight.w600,
                    fontFamily: 'monospace',
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Expanded(
                child: Column(
                  children: [
                    Expanded(
                      child: Row(
                        children: [
                          _buildButton('C', bgColor: fnColor, onPressed: _onClear),
                          _buildButton('+/-', bgColor: fnColor, onPressed: _onToggleSign),
                          _buildButton('%', bgColor: fnColor, onPressed: _onPercentage),
                          _buildButton('÷', bgColor: opColor, fgColor: opFgColor, onPressed: () => _onOp(CalcOp.divide)),
                        ],
                      ),
                    ),
                    Expanded(
                      child: Row(
                        children: [
                          _buildButton('7', bgColor: numColor, onPressed: () => _onDigit('7')),
                          _buildButton('8', bgColor: numColor, onPressed: () => _onDigit('8')),
                          _buildButton('9', bgColor: numColor, onPressed: () => _onDigit('9')),
                          _buildButton('×', bgColor: opColor, fgColor: opFgColor, onPressed: () => _onOp(CalcOp.multiply)),
                        ],
                      ),
                    ),
                    Expanded(
                      child: Row(
                        children: [
                          _buildButton('4', bgColor: numColor, onPressed: () => _onDigit('4')),
                          _buildButton('5', bgColor: numColor, onPressed: () => _onDigit('5')),
                          _buildButton('6', bgColor: numColor, onPressed: () => _onDigit('6')),
                          _buildButton('-', bgColor: opColor, fgColor: opFgColor, onPressed: () => _onOp(CalcOp.subtract)),
                        ],
                      ),
                    ),
                    Expanded(
                      child: Row(
                        children: [
                          _buildButton('1', bgColor: numColor, onPressed: () => _onDigit('1')),
                          _buildButton('2', bgColor: numColor, onPressed: () => _onDigit('2')),
                          _buildButton('3', bgColor: numColor, onPressed: () => _onDigit('3')),
                          _buildButton('+', bgColor: opColor, fgColor: opFgColor, onPressed: () => _onOp(CalcOp.add)),
                        ],
                      ),
                    ),
                    Expanded(
                      child: Row(
                        children: [
                          _buildButton('0', bgColor: numColor, onPressed: () => _onDigit('0')),
                          _buildButton('.', bgColor: numColor, onPressed: _onDecimal),
                          _buildButton('=', bgColor: opColor, fgColor: opFgColor, onPressed: _calculate),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
