#[cxx_qt::bridge]
pub mod qobject {
    unsafe extern "C++" {
        include!("cxx-qt-lib/qstring.h");
        type QString = cxx_qt_lib::QString;
    }

    extern "RustQt" {
        #[qobject]
        #[qml_element]
        #[qproperty(QString, display)]
        type MyObject = super::MyObjectRust;
    }
}

pub struct MyObjectRust {
    display: cxx_qt_lib::QString,
}

impl Default for MyObjectRust {
    fn default() -> Self {
        Self {
            display: cxx_qt_lib::QString::from("0"),
        }
    }
}
