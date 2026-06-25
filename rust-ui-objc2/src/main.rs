#![deny(unsafe_op_in_unsafe_fn)]

use objc2::rc::Retained;
use objc2::{define_class, msg_send, DefinedClass, MainThreadMarker, MainThreadOnly};
use objc2_app_kit::{
    NSApplication, NSApplicationActivationPolicy, NSApplicationDelegate,
    NSWindow, NSWindowStyleMask, NSBackingStoreType,
};
use objc2_foundation::{NSObject, NSObjectProtocol, NSRect, NSSize, NSPoint};
use std::cell::OnceCell;

#[derive(Debug, Default)]
pub struct AppDelegateIvars {
    window: OnceCell<Retained<NSWindow>>,
}

define_class!(
    #[unsafe(super(NSObject))]
    #[thread_kind = MainThreadOnly]
    #[name = "MyAppDelegate"]
    #[ivars = AppDelegateIvars]
    pub struct AppDelegate;

    unsafe impl NSObjectProtocol for AppDelegate {}

    unsafe impl NSApplicationDelegate for AppDelegate {
        #[unsafe(method(applicationDidFinishLaunching:))]
        fn application_did_finish_launching(&self, _notification: &objc2_foundation::NSNotification) {
            let mtm = MainThreadMarker::new().unwrap();
            
            let rect = NSRect::new(NSPoint::new(0.0, 0.0), NSSize::new(300.0, 400.0));
            let style = NSWindowStyleMask::Titled
                | NSWindowStyleMask::Closable
                | NSWindowStyleMask::Resizable;
            
            let window = unsafe {
                NSWindow::initWithContentRect_styleMask_backing_defer(
                    mtm.alloc::<NSWindow>(),
                    rect,
                    style,
                    NSBackingStoreType::Buffered,
                    false,
                )
            };
            
            window.setTitle(objc2_foundation::NSString::from_str("objc2 Calculator").as_ref());
            window.makeKeyAndOrderFront(None);
            
            self.ivars().window.set(window).unwrap();
        }
    }
);

fn main() {
    let mtm = MainThreadMarker::new().unwrap();
    let app = NSApplication::sharedApplication(mtm);
    app.setActivationPolicy(NSApplicationActivationPolicy::Regular);

    let delegate: Retained<AppDelegate> = unsafe {
        msg_send![super(AppDelegate::alloc(mtm).set_ivars(AppDelegateIvars::default())), init]
    };
    app.setDelegate(Some(objc2::runtime::ProtocolObject::from_ref(&*delegate)));
    
    app.run();
}
