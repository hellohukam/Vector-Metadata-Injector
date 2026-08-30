# Vector Metadata Injector Pro

A specialized offline desktop tool to inject standard SEO and accessibility metadata (`<title>`, `<desc>`) directly into bulk SVG files.

## Features
* **Bulk Processing:** Process thousands of SVGs in a single click.
* **Auto-Numbering:** Automatically appends sequential numbering to base titles (e.g., "Stock Illustration - 001").
* **Clean Overwrite:** Safely removes existing (and often bloated/incorrect) titles and descriptions before injecting the new clean ones.
* **Thread-Safe GUI:** Responsive interface built with Tkinter, fully protected against locking up during heavy I/O operations.

## Usage
1. Open `VectorMetadataInjector.exe`.
2. Select your `SVG Directory`.
3. Input your desired base `<title>` and `<desc>`.
4. Click **INJECT METADATA**.
5. The processed SVGs will be exported to a new `Injected_SVGs/` folder within the target directory.
