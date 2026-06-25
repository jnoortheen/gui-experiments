# Rust GUI Experiments

This workspace contains minimal experiments with various Rust GUI frameworks.

## Memory Footprint & Binary Size Comparison

Here is a quick comparison of the memory usage (Resident Set Size) and compiled release binary size for each framework. These measurements were taken by running each basic example application natively.

| Framework                      | Binary Size | Memory (RSS) | Virtual Mem (VSZ) | Unique Mem (USS) | Notes                                                |
| ------------------------------ | ----------- | ------------ | ----------------- | ---------------- | ---------------------------------------------------- |
| **druid** (`rust-ui-druid`)    | 2 MB        | 82.17 MB     | 425,480 MB        | 17.4 MB          |                                                      |
| **iced** (`rust-ui-iced`)      | 8 MB        | 90.89 MB     | 425,544 MB        | 66.0 MB          |                                                      |
| **slint** (`rust-ui-slint`)    | 4 MB        | 102.25 MB    | 425,479 MB        | 37.0 MB          | Using `winit` software renderer                      |
| **eframe** (`eframe_template`) | 4 MB        | 99.67 MB     | 425,517 MB        | 60.4 MB          |                                                      |
| **egui** (`rust-ui-egui`)      | 1 MB        | N/A          | N/A               | N/A              | Exited early during measurement                      |
| **relm4** (`rust-ui-gtk`)      | 1 MB        | 97.11 MB     | 425,511 MB        | 66.3 MB          | Built with relm4 (requires gtk4 system deps)         |
| **iui** (`rust-ui-iui`)        | 1 MB        | 78.12 MB     | 425,474 MB        | 16.0 MB          |                                                      |

> [!NOTE]
> Some frameworks (like GTK) require system dependencies (`pkg-config`, `gtk4`, etc.) which must be installed on your machine to successfully compile.
