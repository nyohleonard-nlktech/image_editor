# Pixel Studio — Python Image Editor

A desktop image editor built with Python, Tkinter, and Pillow.

## Features
- Open local images.
- Adjust brightness, contrast, blur, and sharpness.
- Apply image filters/effects.
- Add text overlays and choose text color.
- Save edited images.

## Requirements
- Python 3.9+
- Tkinter (may require a separate OS package on Linux).
- Pillow.

## Setup
```bash
git clone https://github.com/nyohleonard-nlktech/image_editor.git
cd image_editor
python -m venv .venv
```

Activate the environment:
```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install and run:
```bash
python -m pip install --upgrade pip
pip install Pillow
python image_editor.py
```

## Usage
1. Select Open Image.
2. Adjust the available controls.
3. Apply a filter or add text.
4. Select Save Image and choose an output path.

## Implementation
The current application logic is concentrated in image_editor.py. The PixelStudio class builds the Tkinter interface and manages the original image, working image, preview, and editing actions.

This is a desktop application, not a web service. Large images may require substantial memory. Keep an untouched copy of important source images.

No license file is present. All rights reserved unless an explicit license is added.
