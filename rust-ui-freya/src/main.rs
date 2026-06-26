use freya::prelude::*;

fn app() -> Element {
    rsx!(
        rect {
            width: "100%",
            height: "100%",
            background: "rgb(30, 30, 30)",
            color: "white",
            padding: "20",
            label {
                font_size: "40",
                "0"
            }
            rect {
                direction: "horizontal",
                Button { label { "7" } }
                Button { label { "8" } }
                Button { label { "9" } }
                Button { label { "/" } }
            }
            rect {
                direction: "horizontal",
                Button { label { "4" } }
                Button { label { "5" } }
                Button { label { "6" } }
                Button { label { "*" } }
            }
            rect {
                direction: "horizontal",
                Button { label { "1" } }
                Button { label { "2" } }
                Button { label { "3" } }
                Button { label { "-" } }
            }
            rect {
                direction: "horizontal",
                Button { label { "0" } }
                Button { label { "." } }
                Button { label { "=" } }
                Button { label { "+" } }
            }
        }
    )
}

fn main() {
    launch(app);
}
