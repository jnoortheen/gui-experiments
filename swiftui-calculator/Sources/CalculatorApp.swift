import SwiftUI

enum Operation {
    case add, subtract, multiply, divide
}

struct CalculatorView: View {
    @State private var currentDisplay = "0"
    @State private var operand: Double? = nil
    @State private var activeOp: Operation? = nil
    @State private var waitingForNextOperand = false

    var body: some View {
        VStack(spacing: 12) {
            // Display area
            HStack {
                Spacer()
                Text(currentDisplay)
                    .font(.system(size: 40, weight: .semibold, design: .monospaced))
                    .lineLimit(1)
                    .minimumScaleFactor(0.5)
                    .padding(.horizontal, 16)
                    .padding(.vertical, 20)
            }
            .background(Color(NSColor.controlBackgroundColor))
            .cornerRadius(8)

            // Button Grid
            VStack(spacing: 8) {
                HStack(spacing: 8) {
                    calcButton("C", color: .gray) { onClear() }
                    calcButton("+/-", color: .gray) { onToggleSign() }
                    calcButton("%", color: .gray) { onPercentage() }
                    calcButton("÷", color: .orange) { onOp(.divide) }
                }
                HStack(spacing: 8) {
                    calcButton("7") { onDigit("7") }
                    calcButton("8") { onDigit("8") }
                    calcButton("9") { onDigit("9") }
                    calcButton("×", color: .orange) { onOp(.multiply) }
                }
                HStack(spacing: 8) {
                    calcButton("4") { onDigit("4") }
                    calcButton("5") { onDigit("5") }
                    calcButton("6") { onDigit("6") }
                    calcButton("-", color: .orange) { onOp(.subtract) }
                }
                HStack(spacing: 8) {
                    calcButton("1") { onDigit("1") }
                    calcButton("2") { onDigit("2") }
                    calcButton("3") { onDigit("3") }
                    calcButton("+", color: .orange) { onOp(.add) }
                }
                HStack(spacing: 8) {
                    calcButton("0") { onDigit("0") }
                    calcButton(".") { onDecimal() }
                    calcButton("=", color: .orange) { calculate() }
                }
            }
        }
        .padding(16)
        .frame(width: 320, height: 420)
    }

    private func calcButton(_ title: String, color: Color = Color(NSColor.controlColor), action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(title)
                .font(.system(size: 20, weight: .medium))
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .buttonStyle(.borderedProminent)
        .tint(color)
        .controlSize(.large)
    }

    private func currentValue() -> Double {
        Double(currentDisplay) ?? 0.0
    }

    private func updateDisplay(_ text: String) {
        currentDisplay = text
    }

    private func calculate() {
        guard let left = operand, let op = activeOp else { return }
        let right = currentValue()
        var result: Double = 0.0

        switch op {
        case .add:
            result = left + right
        case .subtract:
            result = left - right
        case .multiply:
            result = left * right
        case .divide:
            if right == 0.0 {
                updateDisplay("Error")
                operand = nil
                activeOp = nil
                waitingForNextOperand = true
                return
            }
            result = left / right
        }

        if result.isNaN || result.isInfinite {
            updateDisplay("Error")
        } else {
            var formatted = String(format: "%.8f", result)
            while formatted.contains(".") && (formatted.hasSuffix("0") || formatted.hasSuffix(".")) {
                let lastChar = formatted.removeLast()
                if lastChar == "." { break }
            }
            if formatted.isEmpty || formatted == "-0" {
                formatted = "0"
            }
            updateDisplay(formatted)
        }

        operand = nil
        activeOp = nil
        waitingForNextOperand = true
    }

    private func onDigit(_ digit: String) {
        if waitingForNextOperand || currentDisplay == "0" || currentDisplay == "Error" {
            updateDisplay(digit)
            waitingForNextOperand = false
        } else if currentDisplay.count < 12 {
            updateDisplay(currentDisplay + digit)
        }
    }

    private func onDecimal() {
        if waitingForNextOperand || currentDisplay == "Error" {
            updateDisplay("0.")
            waitingForNextOperand = false
        } else if !currentDisplay.contains(".") {
            updateDisplay(currentDisplay + ".")
        }
    }

    private func onOp(_ op: Operation) {
        if operand != nil && !waitingForNextOperand {
            calculate()
        }
        operand = currentValue()
        activeOp = op
        waitingForNextOperand = true
    }

    private func onClear() {
        updateDisplay("0")
        operand = nil
        activeOp = nil
        waitingForNextOperand = false
    }

    private func onToggleSign() {
        if currentDisplay == "0" || currentDisplay == "Error" { return }
        if currentDisplay.hasPrefix("-") {
            updateDisplay(String(currentDisplay.dropFirst()))
        } else {
            updateDisplay("-" + currentDisplay)
        }
    }

    private func onPercentage() {
        let val = currentValue() / 100.0
        var formatted = String(format: "%.8f", val)
        while formatted.contains(".") && (formatted.hasSuffix("0") || formatted.hasSuffix(".")) {
            let lastChar = formatted.removeLast()
            if lastChar == "." { break }
        }
        if formatted.isEmpty {
            formatted = "0"
        }
        updateDisplay(formatted)
    }
}

@main
struct CalculatorApp: App {
    var body: some Scene {
        WindowGroup {
            CalculatorView()
        }
        .windowStyle(.titleBar)
        .windowResizability(.contentSize)
    }
}
