# Rust GUI Experiments

This repository contains minimal experiments with various GUI frameworks.

## Memory Footprint & Binary Size Comparison

Here is a quick comparison of the memory usage (Resident Set Size) and compiled release binary size for each framework.
These measurements were taken by running each basic example application natively.

- The list is sorted by Unique memory of the process held.

| Framework | Binary Size | Memory (RSS) | Unique (USS) | Notes |
| --- | --- | --- | --- | --- |
| **cxx-qt** (`rust-ui-cxx-qt`) | 2 MB | 66.62 MB | 11.6 MB | Qt integration in Rust via CXX and QML |
| **objc2** (`rust-ui-objc2`) | 0 MB | 64.52 MB | 14.0 MB | Using raw objc2 AppKit bindings |
| **iui** (`rust-ui-iui`) | 1 MB | 78.12 MB | 16.1 MB |  |
| **druid** (`rust-ui-druid`) | 1 MB | 82.78 MB | 17.7 MB |  |
| **wxdragon** (`rust-ui-wxdragon`) | 8 MB | 56.62 MB | 20.9 MB | Using static wxWidgets bindings |
| **slint** (`rust-ui-slint`) | 11 MB | 92.16 MB | 25.4 MB | Using `winit` software renderer |
| **gpui** (`rust-ui-gpui`) | 5 MB | 63.12 MB | 26.0 MB | GPU-accelerated UI framework |
| **relm4** (`rust-ui-gtk`) | 1 MB | 96.66 MB | 26.2 MB | Built with relm4 (requires gtk4 system deps) |
| **fltk** (`rust-ui-fltk`) | 1 MB | 103.22 MB | 27.5 MB | Using static FLTK C++ bindings |
| **pyside6** (`python-ui-pyside`) | N/A | 109.20 MB | 36.1 MB | Python PySide6 bindings (no compilation) |
| **iced (git main)** (`rust-ui-iced`) | 10 MB | 91.70 MB | 37.8 MB | Latest `iced` from GitHub (`iced-rs/iced` master) |
| **vizia** (`rust-ui-vizia`) | 22 MB | 97.47 MB | 44.9 MB | Declarative UI framework with Skia backend |
| **eframe** (`eframe_template`) | 3 MB | 92.11 MB | 59.3 MB |  |
| **freya** (`rust-ui-freya`) | 22 MB | 96.67 MB | 67.1 MB | React-like UI using Dioxus & Skia renderer |
| **iced (tiny-skia)** (`rust-ui-iced-tiny-skia`) | 5 MB | 133.20 MB | 67.9 MB | Calculator app using iced 0.14 with `tiny-skia` renderer |
| **dearpygui** (`python-ui-dearpygui`) | N/A | 100.50 MB | 78.5 MB | Python Immediate Mode GUI |
| **fyne** (`go-ui-fyne`) | 30 MB | 168.14 MB | 95.0 MB | Cross-platform GUI in Go using Fyne |
| **xilem** (`rust-ui-xilem`) | 13 MB | 108.89 MB | 224.6 MB | Modern UI framework by Linebender (Vello/Wgpu backend) |
