package main

import (
	"fmt"
	"math"
	"strconv"
	"strings"

	"fyne.io/fyne/v2"
	"fyne.io/fyne/v2/app"
	"fyne.io/fyne/v2/container"
	"fyne.io/fyne/v2/widget"
)

type operation int

const (
	opNone operation = iota
	opAdd
	opSubtract
	opMultiply
	opDivide
)

type calculator struct {
	display                 *widget.Label
	currentDisplay          string
	operand                 float64
	hasOperand              bool
	activeOp                operation
	waitingForNextOperand   bool
}

func newCalculator(display *widget.Label) *calculator {
	return &calculator{
		display:        display,
		currentDisplay: "0",
	}
}

func (c *calculator) currentValue() float64 {
	val, err := strconv.ParseFloat(c.currentDisplay, 64)
	if err != nil {
		return 0.0
	}
	return val
}

func (c *calculator) updateDisplay(text string) {
	c.currentDisplay = text
	c.display.SetText(text)
}

func (c *calculator) calculate() {
	if !c.hasOperand || c.activeOp == opNone {
		return
	}

	right := c.currentValue()
	left := c.operand
	var result float64

	switch c.activeOp {
	case opAdd:
		result = left + right
	case opSubtract:
		result = left - right
	case opMultiply:
		result = left * right
	case opDivide:
		if right == 0.0 {
			c.updateDisplay("Error")
			c.hasOperand = false
			c.activeOp = opNone
			c.waitingForNextOperand = true
			return
		}
		result = left / right
	}

	if math.IsNaN(result) || math.IsInf(result, 0) {
		c.updateDisplay("Error")
	} else {
		formatted := fmt.Sprintf("%.8f", result)
		formatted = strings.TrimRight(formatted, "0")
		formatted = strings.TrimRight(formatted, ".")
		if formatted == "" || formatted == "-0" {
			formatted = "0"
		}
		c.updateDisplay(formatted)
	}

	c.hasOperand = false
	c.activeOp = opNone
	c.waitingForNextOperand = true
}

func (c *calculator) onDigit(digit string) {
	if c.waitingForNextOperand || c.currentDisplay == "0" || c.currentDisplay == "Error" {
		c.updateDisplay(digit)
		c.waitingForNextOperand = false
	} else if len(c.currentDisplay) < 12 {
		c.updateDisplay(c.currentDisplay + digit)
	}
}

func (c *calculator) onDecimal() {
	if c.waitingForNextOperand || c.currentDisplay == "Error" {
		c.updateDisplay("0.")
		c.waitingForNextOperand = false
	} else if !strings.Contains(c.currentDisplay, ".") {
		c.updateDisplay(c.currentDisplay + ".")
	}
}

func (c *calculator) onOp(op operation) {
	if c.hasOperand && !c.waitingForNextOperand {
		c.calculate()
	}
	c.operand = c.currentValue()
	c.hasOperand = true
	c.activeOp = op
	c.waitingForNextOperand = true
}

func (c *calculator) onClear() {
	c.updateDisplay("0")
	c.operand = 0.0
	c.hasOperand = false
	c.activeOp = opNone
	c.waitingForNextOperand = false
}

func (c *calculator) onToggleSign() {
	if c.currentDisplay == "0" || c.currentDisplay == "Error" {
		return
	}
	if strings.HasPrefix(c.currentDisplay, "-") {
		c.updateDisplay(strings.TrimPrefix(c.currentDisplay, "-"))
	} else {
		c.updateDisplay("-" + c.currentDisplay)
	}
}

func (c *calculator) onPercentage() {
	val := c.currentValue() / 100.0
	formatted := fmt.Sprintf("%.8f", val)
	formatted = strings.TrimRight(formatted, "0")
	formatted = strings.TrimRight(formatted, ".")
	if formatted == "" {
		formatted = "0"
	}
	c.updateDisplay(formatted)
}

func main() {
	myApp := app.NewWithID("com.experiment.go-ui-fyne")
	myWindow := myApp.NewWindow("Calculator - Go (Fyne)")

	display := widget.NewLabelWithStyle("0", fyne.TextAlignTrailing, fyne.TextStyle{Bold: true})
	calc := newCalculator(display)

	btnC := widget.NewButton("C", func() { calc.onClear() })
	btnSign := widget.NewButton("+/-", func() { calc.onToggleSign() })
	btnPercent := widget.NewButton("%", func() { calc.onPercentage() })
	btnDiv := widget.NewButton("÷", func() { calc.onOp(opDivide) })

	btn7 := widget.NewButton("7", func() { calc.onDigit("7") })
	btn8 := widget.NewButton("8", func() { calc.onDigit("8") })
	btn9 := widget.NewButton("9", func() { calc.onDigit("9") })
	btnMul := widget.NewButton("×", func() { calc.onOp(opMultiply) })

	btn4 := widget.NewButton("4", func() { calc.onDigit("4") })
	btn5 := widget.NewButton("5", func() { calc.onDigit("5") })
	btn6 := widget.NewButton("6", func() { calc.onDigit("6") })
	btnSub := widget.NewButton("-", func() { calc.onOp(opSubtract) })

	btn1 := widget.NewButton("1", func() { calc.onDigit("1") })
	btn2 := widget.NewButton("2", func() { calc.onDigit("2") })
	btn3 := widget.NewButton("3", func() { calc.onDigit("3") })
	btnAdd := widget.NewButton("+", func() { calc.onOp(opAdd) })

	btn0 := widget.NewButton("0", func() { calc.onDigit("0") })
	btnDot := widget.NewButton(".", func() { calc.onDecimal() })
	btnEquals := widget.NewButton("=", func() { calc.calculate() })

	grid := container.NewGridWithColumns(4,
		btnC, btnSign, btnPercent, btnDiv,
		btn7, btn8, btn9, btnMul,
		btn4, btn5, btn6, btnSub,
		btn1, btn2, btn3, btnAdd,
		btn0, btnDot, btnEquals, widget.NewLabel(""),
	)

	content := container.NewVBox(
		display,
		grid,
	)

	myWindow.SetContent(content)
	myWindow.Resize(fyne.NewSize(320, 400))
	myWindow.ShowAndRun()
}
