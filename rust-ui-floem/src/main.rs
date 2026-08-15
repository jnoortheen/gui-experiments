use floem::{
    peniko::Color,
    prelude::*,
    reactive::create_rw_signal,
    text::Weight,
    unit::UnitExt,
    views::{button, container, h_stack, label, v_stack, Decorators},
    IntoView,
};

#[derive(Clone, Copy, PartialEq, Debug)]
enum Op {
    Add,
    Subtract,
    Multiply,
    Divide,
}

fn app_view() -> impl IntoView {
    let display = create_rw_signal("0".to_string());
    let operand = create_rw_signal(None::<f64>);
    let active_op = create_rw_signal(None::<Op>);
    let waiting_for_next = create_rw_signal(false);

    let on_digit = move |digit: &'static str| {
        let cur = display.get();
        if waiting_for_next.get() || cur == "0" || cur == "Error" {
            display.set(digit.to_string());
            waiting_for_next.set(false);
        } else if cur.len() < 12 {
            display.set(format!("{cur}{digit}"));
        }
    };

    let on_decimal = move || {
        let cur = display.get();
        if waiting_for_next.get() || cur == "Error" {
            display.set("0.".to_string());
            waiting_for_next.set(false);
        } else if !cur.contains('.') {
            display.set(format!("{cur}."));
        }
    };

    let calculate = move || {
        let (Some(left), Some(op)) = (operand.get(), active_op.get()) else {
            return;
        };
        let right = display.get().parse::<f64>().unwrap_or(0.0);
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
        if operand.get().is_some() && !waiting_for_next.get() {
            calculate();
        }
        let cur_val = display.get().parse::<f64>().unwrap_or(0.0);
        operand.set(Some(cur_val));
        active_op.set(Some(op));
        waiting_for_next.set(true);
    };

    let on_clear = move || {
        display.set("0".to_string());
        operand.set(None);
        active_op.set(None);
        waiting_for_next.set(false);
    };

    let on_toggle_sign = move || {
        let cur = display.get();
        if cur == "0" || cur == "Error" {
            return;
        }
        if let Some(stripped) = cur.strip_prefix('-') {
            display.set(stripped.to_string());
        } else {
            display.set(format!("-{cur}"));
        }
    };

    let on_percentage = move || {
        let val = display.get().parse::<f64>().unwrap_or(0.0) / 100.0;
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
    };

    let calc_btn = |text: &'static str, bg: Color, action: Box<dyn Fn() + 'static>| {
        button(text)
            .action(move || action())
            .style(move |s| {
                s.flex_grow(1.0_f32)
                    .height(100.pct())
                    .background(bg)
                    .color(Color::WHITE)
                    .border_radius(6.0)
                    .font_size(18.0)
                    .font_weight(Weight::BOLD)
                    .items_center()
                    .justify_center()
            })
    };

    let num_bg = Color::rgb8(59, 59, 59);
    let op_bg = Color::rgb8(243, 156, 18);
    let fn_bg = Color::rgb8(80, 80, 80);

    let display_view = container(label(move || display.get()).style(|s| {
        s.font_size(32.0)
            .color(Color::WHITE)
            .font_weight(Weight::BOLD)
    }))
    .style(|s| {
        s.width(100.pct())
            .height(70.px())
            .padding(16.px())
            .background(Color::rgb8(45, 45, 45))
            .border_radius(8.px())
            .justify_end()
            .items_center()
    });

    let grid_view = v_stack((
        h_stack((
            calc_btn("C", fn_bg, Box::new(on_clear)),
            calc_btn("+/-", fn_bg, Box::new(on_toggle_sign)),
            calc_btn("%", fn_bg, Box::new(on_percentage)),
            calc_btn("÷", op_bg, Box::new(move || on_op(Op::Divide))),
        ))
        .style(|s| s.flex_grow(1.0_f32).gap(6.px())),
        h_stack((
            calc_btn("7", num_bg, Box::new(move || on_digit("7"))),
            calc_btn("8", num_bg, Box::new(move || on_digit("8"))),
            calc_btn("9", num_bg, Box::new(move || on_digit("9"))),
            calc_btn("×", op_bg, Box::new(move || on_op(Op::Multiply))),
        ))
        .style(|s| s.flex_grow(1.0_f32).gap(6.px())),
        h_stack((
            calc_btn("4", num_bg, Box::new(move || on_digit("4"))),
            calc_btn("5", num_bg, Box::new(move || on_digit("5"))),
            calc_btn("6", num_bg, Box::new(move || on_digit("6"))),
            calc_btn("-", op_bg, Box::new(move || on_op(Op::Subtract))),
        ))
        .style(|s| s.flex_grow(1.0_f32).gap(6.px())),
        h_stack((
            calc_btn("1", num_bg, Box::new(move || on_digit("1"))),
            calc_btn("2", num_bg, Box::new(move || on_digit("2"))),
            calc_btn("3", num_bg, Box::new(move || on_digit("3"))),
            calc_btn("+", op_bg, Box::new(move || on_op(Op::Add))),
        ))
        .style(|s| s.flex_grow(1.0_f32).gap(6.px())),
        h_stack((
            calc_btn("0", num_bg, Box::new(move || on_digit("0"))),
            calc_btn(".", num_bg, Box::new(on_decimal)),
            calc_btn("=", op_bg, Box::new(calculate)),
        ))
        .style(|s| s.flex_grow(1.0_f32).gap(6.px())),
    ))
    .style(|s| s.flex_grow(1.0_f32).gap(6.px()));

    v_stack((display_view, grid_view)).style(|s| {
        s.width(100.pct())
            .height(100.pct())
            .padding(12.px())
            .gap(8.px())
            .background(Color::rgb8(32, 32, 32))
    })
}

fn main() {
    floem::launch(app_view);
}
