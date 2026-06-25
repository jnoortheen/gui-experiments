use relm4::{gtk, ComponentParts, ComponentSender, RelmApp, SimpleComponent};
use relm4::gtk::prelude::*;

struct AppModel {}

#[relm4::component]
impl SimpleComponent for AppModel {
    type Init = ();
    type Input = ();
    type Output = ();

    view! {
        gtk::Window {
            set_title: Some("My Relm4 App"),
            set_default_width: 300,
            set_default_height: 200,
        }
    }

    fn init(
        _init: Self::Init,
        root: Self::Root,
        _sender: ComponentSender<Self>,
    ) -> ComponentParts<Self> {
        let model = AppModel {};
        let widgets = view_output!();
        ComponentParts { model, widgets }
    }

    fn update(&mut self, _message: Self::Input, _sender: ComponentSender<Self>) {}
}

fn main() {
    let app = RelmApp::new("org.relm4.example");
    app.run::<AppModel>(());
}