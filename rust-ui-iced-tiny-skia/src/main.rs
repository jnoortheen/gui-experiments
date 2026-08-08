use iced::widget::{button, column, container, row, text};
use iced::{Element, Length, Theme};

pub fn main() -> iced::Result {
    iced::application(Calculator::default, Calculator::update, Calculator::view)
        .title("Calculator - Iced (tiny-skia)")
        .theme(|_: &Calculator| Theme::Dark)
        .run()
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Operation {
    Add,
    Subtract,
    Multiply,
    Divide,
}

struct Calculator {
    display: String,
    operand: Option<f64>,
    active_operation: Option<Operation>,
    waiting_for_next_operand: bool,
}

impl Default for Calculator {
    fn default() -> Self {
        Self {
            display: String::from("0"),
            operand: None,
            active_operation: None,
            waiting_for_next_operand: false,
        }
    }
}

#[derive(Debug, Clone)]
enum Message {
    Digit(char),
    Decimal,
    Op(Operation),
    Equals,
    Clear,
    ToggleSign,
    Percentage,
}

impl Calculator {
    fn current_value(&self) -> f64 {
        self.display.parse::<f64>().unwrap_or(0.0)
    }

    fn calculate(&mut self) {
        if let (Some(left), Some(op)) = (self.operand, self.active_operation) {
            let right = self.current_value();
            let result = match op {
                Operation::Add => left + right,
                Operation::Subtract => left - right,
                Operation::Multiply => left * right,
                Operation::Divide => {
                    if right == 0.0 {
                        f64::NAN
                    } else {
                        left / right
                    }
                }
            };

            if result.is_nan() {
                self.display = String::from("Error");
            } else {
                let formatted = format!("{:.8}", result);
                let trimmed = formatted.trim_end_matches('0').trim_end_matches('.');
                self.display = trimmed.to_string();
            }
            self.operand = None;
            self.active_operation = None;
            self.waiting_for_next_operand = true;
        }
    }

    fn update(&mut self, message: Message) {
        match message {
            Message::Digit(c) => {
                if self.waiting_for_next_operand || self.display == "0" || self.display == "Error" {
                    self.display = c.to_string();
                    self.waiting_for_next_operand = false;
                } else if self.display.len() < 12 {
                    self.display.push(c);
                }
            }
            Message::Decimal => {
                if self.waiting_for_next_operand || self.display == "Error" {
                    self.display = String::from("0.");
                    self.waiting_for_next_operand = false;
                } else if !self.display.contains('.') {
                    self.display.push('.');
                }
            }
            Message::Op(op) => {
                if self.operand.is_some() && !self.waiting_for_next_operand {
                    self.calculate();
                }
                self.operand = Some(self.current_value());
                self.active_operation = Some(op);
                self.waiting_for_next_operand = true;
            }
            Message::Equals => {
                self.calculate();
            }
            Message::Clear => {
                self.display = String::from("0");
                self.operand = None;
                self.active_operation = None;
                self.waiting_for_next_operand = false;
            }
            Message::ToggleSign => {
                if self.display != "0" && self.display != "Error" {
                    if self.display.starts_with('-') {
                        self.display.remove(0);
                    } else {
                        self.display.insert(0, '-');
                    }
                }
            }
            Message::Percentage => {
                let val = self.current_value() / 100.0;
                self.display = val.to_string();
            }
        }
    }

    fn view(&self) -> Element<'_, Message> {
        let display_text = text(&self.display)
            .size(40)
            .align_x(iced::alignment::Horizontal::Right);

        let display_container = container(display_text)
            .padding(15)
            .width(Length::Fill)
            .align_x(iced::alignment::Horizontal::Right);

        let make_btn = |label: &'static str, msg: Message, flex: u16| {
            button(
                container(text(label).size(22))
                    .width(Length::Fill)
                    .height(Length::Fill)
                    .align_x(iced::alignment::Horizontal::Center)
                    .align_y(iced::alignment::Vertical::Center),
            )
            .on_press(msg)
            .width(Length::FillPortion(flex))
            .height(Length::Fixed(60.0))
        };

        let row1 = row![
            make_btn("C", Message::Clear, 1),
            make_btn("+/-", Message::ToggleSign, 1),
            make_btn("%", Message::Percentage, 1),
            make_btn("÷", Message::Op(Operation::Divide), 1),
        ]
        .spacing(8);

        let row2 = row![
            make_btn("7", Message::Digit('7'), 1),
            make_btn("8", Message::Digit('8'), 1),
            make_btn("9", Message::Digit('9'), 1),
            make_btn("×", Message::Op(Operation::Multiply), 1),
        ]
        .spacing(8);

        let row3 = row![
            make_btn("4", Message::Digit('4'), 1),
            make_btn("5", Message::Digit('5'), 1),
            make_btn("6", Message::Digit('6'), 1),
            make_btn("-", Message::Op(Operation::Subtract), 1),
        ]
        .spacing(8);

        let row4 = row![
            make_btn("1", Message::Digit('1'), 1),
            make_btn("2", Message::Digit('2'), 1),
            make_btn("3", Message::Digit('3'), 1),
            make_btn("+", Message::Op(Operation::Add), 1),
        ]
        .spacing(8);

        let row5 = row![
            make_btn("0", Message::Digit('0'), 2),
            make_btn(".", Message::Decimal, 1),
            make_btn("=", Message::Equals, 1),
        ]
        .spacing(8);

        let calc_body = column![display_container, row1, row2, row3, row4, row5]
            .spacing(8)
            .max_width(320);

        container(calc_body)
            .width(Length::Fill)
            .height(Length::Fill)
            .align_x(iced::alignment::Horizontal::Center)
            .align_y(iced::alignment::Vertical::Center)
            .padding(10)
            .into()
    }
}
