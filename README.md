# GUI Experiments & Memory Footprint Comparison

This repository contains minimal GUI calculator experiments across various frameworks and programming languages.

## Memory Footprint & Binary Size Comparison

Here is a comparison of memory usage (Resident Set Size & Physical Footprint / Unique Set Size) and compiled release binary size for each framework, measured natively on macOS.

The results are grouped by framework architecture (**Native Controls** vs **GPU Based & Custom Renderers**) and sorted by **Unique (USS)** memory usage ascending.

### Native Controls (OS Platform Widgets & C-Bindings)

| Framework          | Binary Size | Memory (RSS) | Unique (USS) | Notes                                        |
| ------------------ | ----------- | ------------ | ------------ | -------------------------------------------- |
| rust-ui-cxx-qt     | 3 MB        | 66.70 MB     | 11.6 MB      | Qt integration in Rust via CXX and QML       |
| rust-ui-objc2      | 0 MB        | 69.02 MB     | 14.1 MB      | Using raw objc2 AppKit bindings              |
| rust-ui-iui        | 1 MB        | 78.20 MB     | 16.1 MB      | libui C bindings                             |
| swiftui-calculator | 0 MB        | 82.52 MB     | 20.2 MB      | Native SwiftUI framework (macOS)             |
| rust-ui-wxdragon   | 8 MB        | 60.81 MB     | 20.8 MB      | Using static wxWidgets bindings              |
| rust-ui-gtk        | 1 MB        | 96.67 MB     | 26.2 MB      | Built with relm4 (requires GTK4 system deps) |
| rust-ui-fltk       | 1 MB        | 95.98 MB     | 26.3 MB      | Using static FLTK C++ bindings               |
| python-ui-pyside   | N/A         | 110.47 MB    | 36.6 MB      | Python PySide6 bindings (Qt6)                |

### GPU Based & Custom Renderers

| Framework              | Binary Size | Memory (RSS) | Unique (USS) | Notes                                                           |
| ---------------------- | ----------- | ------------ | ------------ | --------------------------------------------------------------- |
| rust-ui-slint          | 11 MB       | 92.19 MB     | 25.5 MB      | Using `winit` software renderer                                 |
| rust-ui-gpui           | 5 MB        | 63.12 MB     | 25.8 MB      | GPU-accelerated UI framework by Zed                             |
| rust-ui-freya          | 20 MB       | 90.80 MB     | 32.9 MB      | React-like UI using Dioxus & Skia GPU renderer                  |
| rust-ui-iced           | 10 MB       | 91.83 MB     | 37.9 MB      | Latest `iced` with wgpu renderer                                |
| rust-ui-vizia          | 22 MB       | 97.17 MB     | 44.8 MB      | Declarative UI framework with Skia backend                      |
| flutter-calculator     | 37 MB       | 128.16 MB    | 62.0 MB      | Flutter desktop for macOS (Impeller / Skia GPU renderer)        |
| rust-ui-iced-tiny-skia | 5 MB        | 133.81 MB    | 68.3 MB      | iced with `tiny-skia` software renderer                         |
| python-ui-dearpygui    | N/A         | 100.48 MB    | 78.5 MB      | Python Immediate Mode GUI (OpenGL)                              |
| eframe_template        | 6 MB        | 120.39 MB    | 93.9 MB      | egui immediate mode GPU renderer (wgpu/glow)                    |
| go-ui-fyne             | 30 MB       | 168.92 MB    | 101.0 MB     | Cross-platform GUI in Go using Fyne (OpenGL)                    |
| rust-ui-xilem          | 13 MB       | 108.94 MB    | 227.5 MB     | Modern UI framework by Linebender (Vello/Wgpu backend)          |
| rust-ui-ply-calculator | 2 MB        | 102.89 MB    | 257.5 MB     | Immediate mode GUI built on Ply / Macroquad / Miniquad (OpenGL) |

### Discontinued & Legacy Frameworks

| Framework     | Binary Size | Memory (RSS) | Unique (USS) | Notes                                                                            |
| ------------- | ----------- | ------------ | ------------ | -------------------------------------------------------------------------------- |
| rust-ui-druid | 1 MB        | 82.38 MB     | 17.5 MB      | Discontinued framework (superseded by Xilem); Piet / CoreGraphics native backend |
