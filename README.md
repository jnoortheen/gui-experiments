# Rust GUI Experiments

This repository contains minimal experiments with various GUI frameworks.

## Memory Footprint & Binary Size Comparison

Here is a quick comparison of the memory usage (Resident Set Size) and compiled release binary size for each framework.
These measurements were taken by running each basic example application natively.

- The list is sorted by Unique memory of the process held.

| Framework                                       | Binary Size | Memory (RSS) | Unique (USS) | Notes                                                    |
| ----------------------------------------------- | ----------- | ------------ | ------------ | -------------------------------------------------------- |
| **cxx-qt** (`rust-ui-cxx-qt`)                   | 3 MB        | 66.89 MB     | 11.6 MB      | Qt integration in Rust via CXX and QML                   |
| **objc2** (`rust-ui-objc2`)                     | 1 MB        | 69.92 MB     | 14.3 MB      | Using raw objc2 AppKit bindings                          |
| **iui** (`rust-ui-iui`)                         | 1 MB        | 78.12 MB     | 16.0 MB      |                                                          |
| **druid** (`rust-ui-druid`)                     | 2 MB        | 82.17 MB     | 17.4 MB      |                                                          |
| **wxdragon** (`rust-ui-wxdragon`)               | 8 MB        | 62.17 MB     | 22.2 MB      | Using static wxWidgets bindings                          |
| **fltk** (`rust-ui-fltk`)                       | 2 MB        | 92.17 MB     | 25.4 MB      | Using static FLTK C++ bindings                           |
| **gpui** (`rust-ui-gpui`)                       | 6 MB        | 63.47 MB     | 25.9 MB      | GPU-accelerated UI framework                             |
| **pyside6** (`python-ui-pyside`)                | N/A         | 110.42 MB    | 36.6 MB      | Python PySide6 bindings (no compilation)                 |
| **slint** (`rust-ui-slint`)                     | 4 MB        | 102.25 MB    | 37.0 MB      | Using `winit` software renderer                          |
| **iced (git main)** (`rust-ui-iced`)            | 11 MB       | 92.62 MB     | 38.3 MB      | Latest `iced` from GitHub (`iced-rs/iced` master)        |
| **vizia** (`rust-ui-vizia`)                     | 22 MB       | 105.02 MB    | 45.6 MB      | Declarative UI framework with Skia backend               |
| **eframe** (`eframe_template`)                  | 4 MB        | 99.67 MB     | 60.4 MB      |                                                          |
| **relm4** (`rust-ui-gtk`)                       | 1 MB        | 97.11 MB     | 66.3 MB      | Built with relm4 (requires gtk4 system deps)             |
| **freya** (`rust-ui-freya`)                     | 22 MB       | 97.02 MB     | 67.0 MB      | React-like UI using Dioxus & Skia renderer               |
| **iced (tiny-skia)** (`rust-ui-iced-tiny-skia`) | 6 MB        | 133.80 MB    | 68.0 MB      | Calculator app using iced 0.14 with `tiny-skia` renderer |
| **dearpygui** (`python-ui-dearpygui`)           | N/A         | 100.77 MB    | 80.3 MB      | Python Immediate Mode GUI                                |
| **xilem** (`rust-ui-xilem`)                     | 14 MB       | 109.56 MB    | 235.0 MB     | Modern UI framework by Linebender (Vello/Wgpu backend)   |
