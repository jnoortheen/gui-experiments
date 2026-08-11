use freya::prelude::*;

fn app() -> impl IntoElement {
    rect()
        .width(Size::fill())
        .height(Size::fill())
        .background((30, 30, 30))
        .color(Color::WHITE)
        .padding(Gaps::new_all(20.))
        .child(label().font_size(40.0).text("0"))
        .child(
            rect()
                .direction(Direction::Horizontal)
                .child(Button::new().child("7"))
                .child(Button::new().child("8"))
                .child(Button::new().child("9"))
                .child(Button::new().child("/")),
        )
        .child(
            rect()
                .direction(Direction::Horizontal)
                .child(Button::new().child("4"))
                .child(Button::new().child("5"))
                .child(Button::new().child("6"))
                .child(Button::new().child("*")),
        )
        .child(
            rect()
                .direction(Direction::Horizontal)
                .child(Button::new().child("1"))
                .child(Button::new().child("2"))
                .child(Button::new().child("3"))
                .child(Button::new().child("-")),
        )
        .child(
            rect()
                .direction(Direction::Horizontal)
                .child(Button::new().child("0"))
                .child(Button::new().child("."))
                .child(Button::new().child("="))
                .child(Button::new().child("+")),
        )
}

fn main() {
    launch(LaunchConfig::new().with_window(WindowConfig::new(app)));
}

