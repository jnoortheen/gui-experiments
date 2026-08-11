use cxx_qt_build::{CxxQtBuilder, QmlModule};

fn main() {
    let qml_module = QmlModule::new("com.kdab.cxx_qt.demo")
        .qml_file("qml/main.qml");

    CxxQtBuilder::new_qml_module(qml_module)
        .file("src/cxxqt_object.rs")
        .build();
}



