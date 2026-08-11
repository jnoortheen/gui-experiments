# GUI Experiments & Memory Footprint Comparison

This repository contains minimal GUI calculator experiments across various frameworks and programming languages.

## Memory Footprint & Binary Size Comparison

Here is a comparison of memory usage (Resident Set Size & Physical Footprint / Unique Set Size) and compiled release binary size for each framework, measured natively on macOS.

The results are grouped by framework architecture (**Native Controls** vs **GPU Based & Custom Renderers**) and sorted by **Unique (USS)** memory usage ascending.

### Native Controls (OS Platform Widgets & C-Bindings)

| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |
| --- | --- | --- | --- | --- |
| rust-ui-cxx-qt | 2 MB | 66.86 MB | 11.8 MB | Qt integration in Rust via CXX and QML |
| rust-ui-objc2 | 0 MB | 69.02 MB | 14.0 MB | Using raw objc2 AppKit bindings |
| rust-ui-iui | 1 MB | 78.23 MB | 16.1 MB | libui C bindings |
| rust-ui-druid | 1 MB | 82.38 MB | 17.5 MB | Piet / native platform backend (CoreGraphics) |
| swiftui-calculator | 0 MB | 82.48 MB | 20.2 MB | Native SwiftUI framework (macOS) |
| rust-ui-wxdragon | 8 MB | 61.08 MB | 21.1 MB | Using static wxWidgets bindings |
| rust-ui-fltk | 1 MB | 91.23 MB | 25.0 MB | Using static FLTK C++ bindings |
| rust-ui-gtk | 1 MB | 96.88 MB | 26.3 MB | Built with relm4 (requires GTK4 system deps) |
| python-ui-pyside | N/A | 110.50 MB | 37.1 MB | Python PySide6 bindings (Qt6) |

### GPU Based & Custom Renderers

| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |
| --- | --- | --- | --- | --- |
| rust-ui-slint | 11 MB | 92.53 MB | 25.6 MB | Using `winit` software renderer |
| rust-ui-gpui | 5 MB | 63.09 MB | 25.8 MB | GPU-accelerated UI framework by Zed |
| rust-ui-iced | 10 MB | 91.88 MB | 38.0 MB | Latest `iced` with wgpu renderer |
| rust-ui-vizia | 22 MB | 97.56 MB | 45.0 MB | Declarative UI framework with Skia backend |
| rust-ui-freya | 22 MB | 97.00 MB | 67.2 MB | React-like UI using Dioxus & Skia GPU renderer |
| rust-ui-iced-tiny-skia | 5 MB | 133.45 MB | 68.1 MB | iced with `tiny-skia` software renderer |
| python-ui-dearpygui | N/A | 100.42 MB | 80.4 MB | Python Immediate Mode GUI (OpenGL) |
| go-ui-fyne | 30 MB | 169.38 MB | 92.3 MB | Cross-platform GUI in Go using Fyne (OpenGL) |
| eframe_template | 3 MB | 92.78 MB | 102.0 MB | egui immediate mode GPU renderer (wgpu/glow) |
| rust-ui-xilem | 13 MB | 108.98 MB | 224.6 MB | Modern UI framework by Linebender (Vello/Wgpu backend) |
| rust-ui-ply-calculator | 2 MB | 109.70 MB | 462.2 MB | Immediate mode GUI built on Ply / Macroquad / Miniquad (OpenGL) |
