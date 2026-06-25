# Slint Calculator

A minimal calculator application built with the Slint GUI toolkit in Rust, featuring a software renderer (`winit` backend).

## Memory Footprint

The memory footprint of this basic calculator when compiled in release mode is approximately:
- **Resident Set Size (RSS)**: ~102 MB (102,112 KB)

> [!NOTE]
> This measurement was recorded after a 5-second sleep to ensure the UI fully loaded, using the `ps -o rss` command. It uses the `winit` software renderer to avoid dependency conflicts across this workspace.

## Running the App

To run the app:
```bash
cargo run --release
```
