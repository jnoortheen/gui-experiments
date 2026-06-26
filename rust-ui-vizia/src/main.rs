use vizia::prelude::*;

fn main() {
    Application::new(|cx| {
        Label::new(cx, "0")
            .font_size(40.0)
            .width(Percentage(100.0))
            .height(Pixels(50.0))
            .background_color(Color::rgb(20, 20, 20))
            .color(Color::rgb(255, 255, 255));
        
        HStack::new(cx, |cx| {
            Button::new(cx, |cx| Label::new(cx, "7")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "8")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "9")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "/")).on_press(|_| {});
        });
        HStack::new(cx, |cx| {
            Button::new(cx, |cx| Label::new(cx, "4")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "5")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "6")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "*")).on_press(|_| {});
        });
        HStack::new(cx, |cx| {
            Button::new(cx, |cx| Label::new(cx, "1")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "2")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "3")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "-")).on_press(|_| {});
        });
        HStack::new(cx, |cx| {
            Button::new(cx, |cx| Label::new(cx, "0")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, ".")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "=")).on_press(|_| {});
            Button::new(cx, |cx| Label::new(cx, "+")).on_press(|_| {});
        });
    })
    .title("Vizia Calculator")
    .inner_size((300, 400))
    .run();
}
