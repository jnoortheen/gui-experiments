use fltk::{app, button::Button, enums::Color, frame::Frame, prelude::*, window::Window};

fn main() {
    let app = app::App::default();
    let mut wind = Window::default()
        .with_size(300, 400)
        .with_label("FLTK Calculator");
        
    let mut disp = Frame::new(10, 10, 280, 50, "0");
    disp.set_color(Color::Black);
    disp.set_label_color(Color::White);
    
    let btn_w = 60;
    let btn_h = 60;
    let padding = 10;
    let start_x = 10;
    let mut start_y = 70;
    
    // Row 1
    Button::new(start_x, start_y, btn_w, btn_h, "7");
    Button::new(start_x + btn_w + padding, start_y, btn_w, btn_h, "8");
    Button::new(start_x + (btn_w + padding) * 2, start_y, btn_w, btn_h, "9");
    Button::new(start_x + (btn_w + padding) * 3, start_y, btn_w, btn_h, "/");

    start_y += btn_h + padding;
    // Row 2
    Button::new(start_x, start_y, btn_w, btn_h, "4");
    Button::new(start_x + btn_w + padding, start_y, btn_w, btn_h, "5");
    Button::new(start_x + (btn_w + padding) * 2, start_y, btn_w, btn_h, "6");
    Button::new(start_x + (btn_w + padding) * 3, start_y, btn_w, btn_h, "*");

    start_y += btn_h + padding;
    // Row 3
    Button::new(start_x, start_y, btn_w, btn_h, "1");
    Button::new(start_x + btn_w + padding, start_y, btn_w, btn_h, "2");
    Button::new(start_x + (btn_w + padding) * 2, start_y, btn_w, btn_h, "3");
    Button::new(start_x + (btn_w + padding) * 3, start_y, btn_w, btn_h, "-");

    start_y += btn_h + padding;
    // Row 4
    Button::new(start_x, start_y, btn_w, btn_h, "0");
    Button::new(start_x + btn_w + padding, start_y, btn_w, btn_h, ".");
    Button::new(start_x + (btn_w + padding) * 2, start_y, btn_w, btn_h, "=");
    Button::new(start_x + (btn_w + padding) * 3, start_y, btn_w, btn_h, "+");

    wind.end();
    wind.show();
    
    app.run().unwrap();
}
