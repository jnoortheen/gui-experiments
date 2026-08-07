use gpui::*;

struct Calculator {
    display: String,
}

impl Render for Calculator {
    fn render(&mut self, _window: &mut Window, _cx: &mut Context<Self>) -> impl IntoElement {
        div()
            .flex()
            .flex_col()
            .size_full()
            .bg(rgb(0x1e1e1e))
            .child(
                div()
                    .p_4()
                    .text_xl()
                    .text_color(white())
                    .child(self.display.clone())
            )
            .child(
                div()
                    .flex()
                    .flex_row()
                    .child(div().p_2().child("7"))
                    .child(div().p_2().child("8"))
                    .child(div().p_2().child("9"))
                    .child(div().p_2().child("/"))
            )
            .child(
                div()
                    .flex()
                    .flex_row()
                    .child(div().p_2().child("4"))
                    .child(div().p_2().child("5"))
                    .child(div().p_2().child("6"))
                    .child(div().p_2().child("*"))
            )
            .child(
                div()
                    .flex()
                    .flex_row()
                    .child(div().p_2().child("1"))
                    .child(div().p_2().child("2"))
                    .child(div().p_2().child("3"))
                    .child(div().p_2().child("-"))
            )
            .child(
                div()
                    .flex()
                    .flex_row()
                    .child(div().p_2().child("0"))
                    .child(div().p_2().child("."))
                    .child(div().p_2().child("="))
                    .child(div().p_2().child("+"))
            )
    }
}

fn main() {
    Application::new().run(|cx: &mut App| {
        let options = WindowOptions {
            window_bounds: Some(WindowBounds::Windowed(Bounds {
                origin: Point::new(px(0.0), px(0.0)),
                size: Size { width: px(300.0), height: px(400.0) }
            })),
            ..Default::default()
        };
        cx.open_window(options, |_window, cx| {
            cx.new(|_cx| Calculator {
                display: "0".into(),
            })
        }).expect("failed to open window");
    });
}

