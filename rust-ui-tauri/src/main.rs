#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::sync::Mutex;
use tauri::State;

#[derive(Clone, Copy, PartialEq, Debug)]
enum Op {
    Add,
    Subtract,
    Multiply,
    Divide,
}

impl Op {
    fn from_str(s: &str) -> Option<Self> {
        match s {
            "+" => Some(Self::Add),
            "-" => Some(Self::Subtract),
            "*" | "×" => Some(Self::Multiply),
            "/" | "÷" => Some(Self::Divide),
            _ => None,
        }
    }
}

struct Calculator {
    display: String,
    operand: Option<f64>,
    active_op: Option<Op>,
    waiting_for_next: bool,
}

impl Default for Calculator {
    fn default() -> Self {
        Self {
            display: "0".to_string(),
            operand: None,
            active_op: None,
            waiting_for_next: false,
        }
    }
}

fn format_number(val: f64) -> String {
    if val.is_nan() || val.is_infinite() {
        return "Error".to_string();
    }
    let mut formatted = format!("{val:.8}");
    if formatted.contains('.') {
        while formatted.ends_with('0') {
            formatted.pop();
        }
        if formatted.ends_with('.') {
            formatted.pop();
        }
    }
    if formatted.is_empty() || formatted == "-0" {
        "0".to_string()
    } else {
        formatted
    }
}

impl Calculator {
    fn press_digit(&mut self, digit: &str) -> String {
        if self.waiting_for_next || self.display == "0" || self.display == "Error" {
            self.display = digit.to_string();
            self.waiting_for_next = false;
        } else if self.display.len() < 12 {
            self.display.push_str(digit);
        }
        self.display.clone()
    }

    fn press_decimal(&mut self) -> String {
        if self.waiting_for_next || self.display == "Error" {
            self.display = "0.".to_string();
            self.waiting_for_next = false;
        } else if !self.display.contains('.') {
            self.display.push('.');
        }
        self.display.clone()
    }

    fn calculate(&mut self) -> String {
        let (Some(left), Some(op)) = (self.operand, self.active_op) else {
            return self.display.clone();
        };
        let right = self.display.parse::<f64>().unwrap_or(0.0);
        let result = match op {
            Op::Add => left + right,
            Op::Subtract => left - right,
            Op::Multiply => left * right,
            Op::Divide => {
                if right == 0.0 {
                    self.display = "Error".to_string();
                    self.operand = None;
                    self.active_op = None;
                    self.waiting_for_next = true;
                    return self.display.clone();
                }
                left / right
            }
        };

        self.display = format_number(result);
        self.operand = None;
        self.active_op = None;
        self.waiting_for_next = true;
        self.display.clone()
    }

    fn press_op(&mut self, op: Op) -> String {
        if self.operand.is_some() && !self.waiting_for_next {
            self.calculate();
        }
        let cur_val = self.display.parse::<f64>().unwrap_or(0.0);
        self.operand = Some(cur_val);
        self.active_op = Some(op);
        self.waiting_for_next = true;
        self.display.clone()
    }

    fn press_clear(&mut self) -> String {
        *self = Self::default();
        self.display.clone()
    }

    fn press_toggle_sign(&mut self) -> String {
        if self.display == "0" || self.display == "Error" {
            return self.display.clone();
        }
        if let Some(stripped) = self.display.strip_prefix('-') {
            self.display = stripped.to_string();
        } else {
            self.display = format!("-{}", self.display);
        }
        self.display.clone()
    }

    fn press_percent(&mut self) -> String {
        let val = self.display.parse::<f64>().unwrap_or(0.0) / 100.0;
        self.display = format_number(val);
        self.display.clone()
    }
}

struct CalcState(Mutex<Calculator>);

#[tauri::command]
fn calc_action(state: State<CalcState>, action: String, value: Option<String>) -> String {
    let mut calc = state.0.lock().unwrap();
    match action.as_str() {
        "digit" => calc.press_digit(value.as_deref().unwrap_or("0")),
        "decimal" => calc.press_decimal(),
        "op" => match value.as_deref().and_then(Op::from_str) {
            Some(op) => calc.press_op(op),
            None => calc.display.clone(),
        },
        "equals" => calc.calculate(),
        "clear" => calc.press_clear(),
        "toggle_sign" => calc.press_toggle_sign(),
        "percent" => calc.press_percent(),
        _ => calc.display.clone(),
    }
}

fn main() {
    tauri::Builder::default()
        .manage(CalcState(Mutex::new(Calculator::default())))
        .invoke_handler(tauri::generate_handler![calc_action])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_basic_arithmetic() {
        let mut calc = Calculator::default();
        assert_eq!(calc.press_digit("1"), "1");
        assert_eq!(calc.press_digit("2"), "12");
        calc.press_op(Op::Add);
        assert_eq!(calc.press_digit("8"), "8");
        assert_eq!(calc.calculate(), "20");

        calc.press_op(Op::Divide);
        calc.press_digit("0");
        assert_eq!(calc.calculate(), "Error");

        assert_eq!(calc.press_clear(), "0");
        calc.press_digit("5");
        assert_eq!(calc.press_toggle_sign(), "-5");
        assert_eq!(calc.press_percent(), "-0.05");
    }
}
