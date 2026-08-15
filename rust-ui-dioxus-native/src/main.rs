use dioxus::prelude::*;

fn main() {
    dioxus_native::launch(app);
}

#[derive(Clone, Copy, PartialEq)]
enum Op {
    Add,
    Subtract,
    Multiply,
    Divide,
}

fn app() -> Element {
    let display = use_signal(|| "0".to_string());
    let operand = use_signal(|| None::<f64>);
    let active_op = use_signal(|| None::<Op>);
    let waiting_for_next = use_signal(|| false);

    let on_digit = move |digit: &'static str| {
        let mut display = display;
        let mut waiting_for_next = waiting_for_next;
        let cur = display();
        if *waiting_for_next.read() || cur == "0" || cur == "Error" {
            display.set(digit.to_string());
            waiting_for_next.set(false);
        } else if cur.len() < 12 {
            display.set(format!("{cur}{digit}"));
        }
    };

    let on_decimal = move |_| {
        let mut display = display;
        let mut waiting_for_next = waiting_for_next;
        let cur = display();
        if *waiting_for_next.read() || cur == "Error" {
            display.set("0.".to_string());
            waiting_for_next.set(false);
        } else if !cur.contains('.') {
            display.set(format!("{cur}."));
        }
    };

    let calculate = move || {
        let mut display = display;
        let mut operand = operand;
        let mut active_op = active_op;
        let mut waiting_for_next = waiting_for_next;

        let (Some(left), Some(op)) = (*operand.read(), *active_op.read()) else {
            return;
        };
        let right = display.read().parse::<f64>().unwrap_or(0.0);
        let result = match op {
            Op::Add => left + right,
            Op::Subtract => left - right,
            Op::Multiply => left * right,
            Op::Divide => {
                if right == 0.0 {
                    display.set("Error".to_string());
                    operand.set(None);
                    active_op.set(None);
                    waiting_for_next.set(true);
                    return;
                }
                left / right
            }
        };

        if result.is_nan() || result.is_infinite() {
            display.set("Error".to_string());
        } else {
            let mut formatted = format!("{:.8}", result);
            if formatted.contains('.') {
                while formatted.ends_with('0') {
                    formatted.pop();
                }
                if formatted.ends_with('.') {
                    formatted.pop();
                }
            }
            if formatted.is_empty() || formatted == "-0" {
                formatted = "0".to_string();
            }
            display.set(formatted);
        }

        operand.set(None);
        active_op.set(None);
        waiting_for_next.set(true);
    };

    let on_op = move |op: Op| {
        let mut operand = operand;
        let mut active_op = active_op;
        let mut waiting_for_next = waiting_for_next;

        if operand.read().is_some() && !*waiting_for_next.read() {
            calculate();
        }
        let cur_val = display.read().parse::<f64>().unwrap_or(0.0);
        operand.set(Some(cur_val));
        active_op.set(Some(op));
        waiting_for_next.set(true);
    };

    rsx! {
        style {
            r#"
            * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; user-select: none; }}
            body, html {{ width: 100%; height: 100%; background: #202020; color: #ffffff; }}
            .calculator {{ display: flex; flex-direction: column; width: 100%; height: 100%; padding: 12px; gap: 8px; }}
            .display {{ background: #2d2d2d; border-radius: 8px; padding: 16px; font-size: 32px; font-weight: bold; text-align: right; overflow: hidden; }}
            .grid {{ display: flex; flex-direction: column; flex: 1; gap: 6px; }}
            .row {{ display: flex; flex-direction: row; flex: 1; gap: 6px; }}
            button {{ flex: 1; border: none; border-radius: 6px; font-size: 18px; font-weight: 500; cursor: pointer; color: #ffffff; background: #3b3b3b; }}
            button.op {{ background: #f39c12; }}
            button.fn {{ background: #505050; }}
            "#
        }
        div { class: "calculator",
            div { class: "display", "{display}" }
            div { class: "grid",
                div { class: "row",
                    button {
                        class: "fn",
                        onclick: move |_| {
                            let mut display = display;
                            let mut operand = operand;
                            let mut active_op = active_op;
                            let mut waiting_for_next = waiting_for_next;
                            display.set("0".to_string());
                            operand.set(None);
                            active_op.set(None);
                            waiting_for_next.set(false);
                        },
                        "C"
                    }
                    button {
                        class: "fn",
                        onclick: move |_| {
                            let mut display = display;
                            let cur = display();
                            if cur == "0" || cur == "Error" {
                                return;
                            }
                            if let Some(stripped) = cur.strip_prefix('-') {
                                display.set(stripped.to_string());
                            } else {
                                display.set(format!("-{cur}"));
                            }
                        },
                        "+/-"
                    }
                    button {
                        class: "fn",
                        onclick: move |_| {
                            let mut display = display;
                            let val = display.read().parse::<f64>().unwrap_or(0.0) / 100.0;
                            let mut formatted = format!("{:.8}", val);
                            if formatted.contains('.') {
                                while formatted.ends_with('0') {
                                    formatted.pop();
                                }
                                if formatted.ends_with('.') {
                                    formatted.pop();
                                }
                            }
                            if formatted.is_empty() {
                                formatted = "0".to_string();
                            }
                            display.set(formatted);
                        },
                        "%"
                    }
                    button { class: "op", onclick: move |_| on_op(Op::Divide), "÷" }
                }
                div { class: "row",
                    button { onclick: move |_| on_digit("7"), "7" }
                    button { onclick: move |_| on_digit("8"), "8" }
                    button { onclick: move |_| on_digit("9"), "9" }
                    button { class: "op", onclick: move |_| on_op(Op::Multiply), "×" }
                }
                div { class: "row",
                    button { onclick: move |_| on_digit("4"), "4" }
                    button { onclick: move |_| on_digit("5"), "5" }
                    button { onclick: move |_| on_digit("6"), "6" }
                    button { class: "op", onclick: move |_| on_op(Op::Subtract), "-" }
                }
                div { class: "row",
                    button { onclick: move |_| on_digit("1"), "1" }
                    button { onclick: move |_| on_digit("2"), "2" }
                    button { onclick: move |_| on_digit("3"), "3" }
                    button { class: "op", onclick: move |_| on_op(Op::Add), "+" }
                }
                div { class: "row",
                    button { onclick: move |_| on_digit("0"), "0" }
                    button { onclick: on_decimal, "." }
                    button { class: "op", onclick: move |_| calculate(), "=" }
                }
            }
        }
    }
}
