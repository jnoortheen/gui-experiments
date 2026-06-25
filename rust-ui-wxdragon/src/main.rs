use wxdragon::prelude::*;

fn main() {
    let _ = wxdragon::main(|_| {
        let frame = Frame::builder()
            .with_title("wxDragon Calculator")
            .with_size(Size::new(300, 400))
            .build();

        let sizer = BoxSizer::builder(Orientation::Vertical).build();

        // Using Button for display as it is safe and its builder API is known
        let display = Button::builder(&frame).with_label("0").build();
        sizer.add(&display, 1, SizerFlag::Expand | SizerFlag::All, 5);

        let buttons = [
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["C", "0", "=", "+"]
        ];

        for row in buttons {
            let hsizer = BoxSizer::builder(Orientation::Horizontal).build();
            for label in row {
                let btn = Button::builder(&frame).with_label(label).build();
                hsizer.add(&btn, 1, SizerFlag::Expand | SizerFlag::All, 5);
            }
            sizer.add_sizer(&hsizer, 1, SizerFlag::Expand | SizerFlag::All, 5);
        }

        frame.set_sizer(sizer, true);
        frame.show(true);
        frame.centre();
    });
}
