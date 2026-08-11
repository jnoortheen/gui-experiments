# overview

there seems to be predominantly two ways to build cross-platform GUI libraries.

1. Use C-bindings for platform specific widgets.
   - This has better memory usage pattern.
   - results in small binary sizes
   - Examples:
     - macOS: AppKit, UIKit
     - Windows: Win32
     - Linux: GTK, X11, Wayland
2. Use a graphic rendering library and implement widgets on top of it.
   - This seems to require more memory and drain more battery.
   - Vulkan, Metal, Direct3D
