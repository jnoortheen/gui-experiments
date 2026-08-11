# GUI Experiments & Memory Footprint Comparison

This repository contains minimal GUI calculator experiments across various frameworks and programming languages.

## Memory Footprint & Binary Size Comparison

Here is a comparison of memory usage (Resident Set Size & Physical Footprint / Unique Set Size) and compiled release binary size for each framework, measured natively on macOS.

The results are grouped by framework architecture (**Native Controls** vs **GPU Based & Custom Renderers**) and sorted by **Unique (USS)** memory usage ascending.

### Native Controls (OS Platform Widgets & C-Bindings)

| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |
| --- | --- | --- | --- | --- |
| rust-ui-cxx-qt | 2 MB | 66.77 MB | 11.7 MB | Qt integration in Rust via CXX and QML |
| rust-ui-objc2 | 0 MB | 69.16 MB | 14.2 MB | Using raw objc2 AppKit bindings |
| rust-ui-druid | 1 MB | 82.14 MB | 17.3 MB | Piet / native platform backend (CoreGraphics) |
| rust-ui-iui | 1 MB | 81.58 MB | 17.5 MB | libui C bindings |
| swiftui-calculator | 0 MB | 82.56 MB | 20.2 MB | Native SwiftUI framework (macOS) |
| rust-ui-wxdragon | 8 MB | 61.05 MB | 21.1 MB | Using static wxWidgets bindings |
| rust-ui-fltk | 1 MB | 91.14 MB | 24.9 MB | Using static FLTK C++ bindings |
| rust-ui-gtk | 1 MB | 96.80 MB | 26.3 MB | Built with relm4 (requires GTK4 system deps) |
| python-ui-pyside | N/A | 110.64 MB | 37.2 MB | Python PySide6 bindings (Qt6) |

### GPU Based & Custom Renderers

| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |
| --- | --- | --- | --- | --- |
| rust-ui-gpui | 5 MB | 63.19 MB | 25.9 MB | GPU-accelerated UI framework by Zed |
| rust-ui-slint | 11 MB | 92.91 MB | 26.0 MB | Using `winit` software renderer |
| rust-ui-iced | 10 MB | 91.70 MB | 37.8 MB | Latest `iced` with wgpu renderer |
| rust-ui-vizia | 22 MB | 98.12 MB | 45.4 MB | Declarative UI framework with Skia backend |
| rust-ui-freya | 22 MB | 96.78 MB | 67.2 MB | React-like UI using Dioxus & Skia GPU renderer |
| rust-ui-iced-tiny-skia | 5 MB | 133.08 MB | 67.8 MB | iced with `tiny-skia` software renderer |
| python-ui-dearpygui | N/A | 100.28 MB | 78.3 MB | Python Immediate Mode GUI (OpenGL) |
| go-ui-fyne | 30 MB | 168.67 MB | 83.2 MB | Cross-platform GUI in Go using Fyne (OpenGL) |
| eframe_template | 3 MB | 92.48 MB | 104.3 MB | egui immediate mode GPU renderer (wgpu/glow) |
| rust-ui-xilem | 13 MB | 109.23 MB | 232.1 MB | Modern UI framework by Linebender (Vello/Wgpu backend) |
| rust-ui-ply-calculator | 2 MB | 102.39 MB | 257.2 MB | Immediate mode GUI built on Ply / Macroquad / Miniquad (OpenGL) |
