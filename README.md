# GUI Experiments & Memory Footprint Comparison

This repository contains minimal GUI calculator experiments across various frameworks and programming languages.

## Memory Footprint & Binary Size Comparison

Here is a comparison of memory usage (Resident Set Size & Physical Footprint / Unique Set Size, Peak Memory) and compiled release binary size for each framework, measured natively on macOS after sustaining the process for 10s.

The results are grouped by framework architecture (**Native Controls** vs **GPU Based & Custom Renderers**) and sorted by **Unique (USS)** memory usage ascending.

### Native Controls (OS Platform Widgets & C-Bindings)

| Framework          | Version | Released   | Binary Size | Memory (RSS) | Unique (USS) | Peak Memory | Notes                                        |
| ------------------ | ------- | ---------- | ----------- | ------------ | ------------ | ----------- | -------------------------------------------- |
| rust-ui-cxx-qt     | 0.9.1   | 2026-07-03 | 3 MB        | 66.70 MB     | 11.6 MB      | 11.7 MB     | Qt integration in Rust via CXX and QML       |
| rust-ui-objc2      | 0.6.4   | 2026-02-26 | 0 MB        | 69.02 MB     | 14.1 MB      | N/A         | Using raw objc2 AppKit bindings              |
| rust-ui-iui        | 0.5.0   | 2026-09-04 | 1 MB        | 77.61 MB     | 15.5 MB      | 15.6 MB     | libui C bindings                             |
| swiftui-calculator | System  | N/A        | 0 MB        | 82.52 MB     | 20.2 MB      | N/A         | Native SwiftUI framework (macOS)             |
| rust-ui-wxdragon   | 0.9.18  | 2026-07-28 | 8 MB        | 60.81 MB     | 20.8 MB      | N/A         | Using static wxWidgets bindings              |
| rust-ui-gtk        | 0.11.0  | 2026-04-08 | 1 MB        | 96.67 MB     | 26.2 MB      | N/A         | Built with relm4 (requires GTK4 system deps) |
| rust-ui-fltk       | 1.5.23  | 2026-05-03 | 1 MB        | 95.98 MB     | 26.3 MB      | N/A         | Using static FLTK C++ bindings               |
| python-ui-pyside   | 6.11.1  | 2026-05-13 | N/A         | 110.47 MB    | 36.6 MB      | N/A         | Python PySide6 bindings (Qt6)                |

### GPU Based & Custom Renderers

| Framework              | Version       | Released   | Binary Size | Memory (RSS) | Unique (USS) | Peak Memory | Notes                                                             |
| ---------------------- | ------------- | ---------- | ----------- | ------------ | ------------ | ----------- | ----------------------------------------------------------------- |
| rust-ui-slint          | 1.17.1        | 2026-07-07 | 11 MB       | 92.19 MB     | 25.5 MB      | N/A         | Using `winit` software renderer                                   |
| rust-ui-gpui           | 0.2.2         | 2025-10-22 | 5 MB        | 63.12 MB     | 25.8 MB      | N/A         | GPU-accelerated UI framework by Zed                               |
| rust-ui-freya          | 0.4.1         | 2026-08-02 | 20 MB       | 90.80 MB     | 32.9 MB      | N/A         | React-like UI using Dioxus & Skia GPU renderer                    |
| go-ui-mygo             | 1.0.0-beta.13 | 2026-12-13 | 16 MB       | 102.98 MB    | 33.4 MB      | 36.4 MB     | Cross-platform GUI in Go using MyGo (pure Go, GPU renderer)       |
| rust-ui-iced           | 0.15.0-dev    | 2026-08-06 | 10 MB       | 91.83 MB     | 37.9 MB      | N/A         | Latest `iced` with wgpu renderer                                  |
| rust-ui-vizia          | 0.4.0         | 2026-04-23 | 22 MB       | 97.17 MB     | 44.8 MB      | N/A         | Declarative UI framework with Skia backend                        |
| flutter-calculator     | 3.47.2        | 2026-08-26 | 37 MB       | 125.08 MB    | 60.4 MB      | 140.9 MB    | Flutter desktop for macOS (Impeller / Skia GPU renderer)          |
| rust-ui-floem          | 0.2.0         | 2024-11-14 | 11 MB       | 109.44 MB    | 64.6 MB      | 141.9 MB    | Reactive GUI framework in Rust by Lapce (vger renderer)           |
| rust-ui-iced-tiny-skia | 0.14.0        | 2025-12-07 | 5 MB        | 133.81 MB    | 68.3 MB      | N/A         | iced with `tiny-skia` software renderer                           |
| python-ui-dearpygui    | 2.3.1         | 2026-05-01 | N/A         | 100.48 MB    | 78.5 MB      | N/A         | Python Immediate Mode GUI (OpenGL)                                |
| eframe_template        | 0.31.1        | 2025-03-05 | 6 MB        | 120.39 MB    | 93.9 MB      | N/A         | egui immediate mode GPU renderer (wgpu/glow)                      |
| go-ui-fyne             | 2.8.0         | 2026-07-08 | 30 MB       | 168.92 MB    | 101.0 MB     | N/A         | Cross-platform GUI in Go using Fyne (OpenGL)                      |
| rust-ui-xilem          | 0.4.0         | 2026-08-07 | 13 MB       | 108.94 MB    | 227.5 MB     | N/A         | Modern UI framework by Linebender (Vello/Wgpu backend)            |
| rust-ui-dioxus-native  | 0.8.0-alpha.1 | 2026-07-31 | 26 MB       | 107.72 MB    | 229.4 MB     | 255.4 MB    | Dioxus Native with Blitz rendering engine (Stylo + Taffy + Vello) |
| rust-ui-ply-calculator | 1.1.1         | 2026-04-07 | 2 MB        | 102.89 MB    | 257.5 MB     | N/A         | Immediate mode GUI built on Ply / Macroquad / Miniquad (OpenGL)   |

### Discontinued & Legacy Frameworks

| Framework     | Version | Released   | Binary Size | Memory (RSS) | Unique (USS) | Peak Memory | Notes                                                                            |
| ------------- | ------- | ---------- | ----------- | ------------ | ------------ | ----------- | -------------------------------------------------------------------------------- |
| rust-ui-druid | 0.7.0   | 2021-01-02 | 1 MB        | 82.38 MB     | 17.5 MB      | N/A         | Discontinued framework (superseded by Xilem); Piet / CoreGraphics native backend |

## General Notes

- Flutter:
  - the UI looks nice. LLMs were able to generate nice boilerplates.
  - the memory usage gets reduced after some time to around 60MB on macOS

- dioxus
  - It can be considered a slimmed down version of electron or tauri
  - It embed blitz browser engine and uses html/css for UI elements.
  - GPU renderers are used underhood.

- Floem:
  - used v0.2.0 which was release 2 years ago (as on Aug 2026)
  - the development seems to have slowed.
  - this is used for the lapce editor
