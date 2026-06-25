slint::slint! {
    import { Button, VerticalBox, HorizontalBox } from "std-widgets.slint";

    export component App inherits Window {
        title: "Slint Calculator";
        width: 300px;
        height: 400px;

        in-out property <string> display_text: "0";
        callback button_pressed(string);

        VerticalBox {
            Text {
                text: root.display_text;
                font-size: 24px;
                horizontal-alignment: right;
                vertical-alignment: center;
                height: 50px;
            }

            HorizontalBox {
                Button { text: "7"; clicked => { root.button_pressed("7"); } }
                Button { text: "8"; clicked => { root.button_pressed("8"); } }
                Button { text: "9"; clicked => { root.button_pressed("9"); } }
                Button { text: "/"; clicked => { root.button_pressed("/"); } }
            }
            HorizontalBox {
                Button { text: "4"; clicked => { root.button_pressed("4"); } }
                Button { text: "5"; clicked => { root.button_pressed("5"); } }
                Button { text: "6"; clicked => { root.button_pressed("6"); } }
                Button { text: "*"; clicked => { root.button_pressed("*"); } }
            }
            HorizontalBox {
                Button { text: "1"; clicked => { root.button_pressed("1"); } }
                Button { text: "2"; clicked => { root.button_pressed("2"); } }
                Button { text: "3"; clicked => { root.button_pressed("3"); } }
                Button { text: "-"; clicked => { root.button_pressed("-"); } }
            }
            HorizontalBox {
                Button { text: "0"; clicked => { root.button_pressed("0"); } }
                Button { text: "C"; clicked => { root.button_pressed("C"); } }
                Button { text: "="; clicked => { root.button_pressed("="); } }
                Button { text: "+"; clicked => { root.button_pressed("+"); } }
            }
        }
    }
}

fn main() -> Result<(), slint::PlatformError> {
    let ui = App::new()?;

    let ui_handle = ui.as_weak();
    
    // Very basic logic for calculation
    let mut current_value = String::new();
    let mut previous_value = String::new();
    let mut operator = String::new();

    ui.on_button_pressed(move |btn_text| {
        let ui = ui_handle.unwrap();
        let text = btn_text.as_str();

        match text {
            "C" => {
                current_value.clear();
                previous_value.clear();
                operator.clear();
                ui.set_display_text("0".into());
            }
            "+" | "-" | "*" | "/" => {
                previous_value = current_value.clone();
                current_value.clear();
                operator = text.to_string();
            }
            "=" => {
                if let (Ok(val1), Ok(val2)) = (previous_value.parse::<f64>(), current_value.parse::<f64>()) {
                    let result = match operator.as_str() {
                        "+" => val1 + val2,
                        "-" => val1 - val2,
                        "*" => val1 * val2,
                        "/" => val1 / val2,
                        _ => 0.0,
                    };
                    current_value = result.to_string();
                    ui.set_display_text(current_value.clone().into());
                }
            }
            _ => {
                current_value.push_str(text);
                ui.set_display_text(current_value.clone().into());
            }
        }
    });

    ui.run()
}
