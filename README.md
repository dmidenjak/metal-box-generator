# Sheet Metal Box Generator 🛠️

A modern Python utility for generating DXF blueprints for sheet metal boxes with a modular structure and intuitive graphical interface.

## Overview
This application allows users to define box dimensions, configure holes, overlaps, and flanges for each panel individually. It exports precise DXF files ready for CNC cutting or further processing in CAD software.

## Key Features
- **Modern UI**: Dark theme with "Glassmorphism" elements and a visual panel selector.
- **Visual Selector**: Interactive "unfolded box" layout for quick and intuitive panel selection.
- **Modular Splitting**: Advanced options for vertical and horizontal splits.
- **Intelligent Holes**: Automatic hole positioning with precise offset controls.
- **Multi-select**: Configure multiple panels simultaneously.
- **Factory Reset**: Easily revert all settings to factory defaults.
- **QoL Features**: Auto-focus on input fields for a keyboard-first workflow.

## Project Structure
The project is modularized for better maintainability:

- `metalBox.py`: Main entry point and UI logic.
- `models.py`: Data class definitions (`PanelConfig`, `SplitOverlap`).
- `logic.py`: Background calculations for splits and hole positions.
- `dialogs.py`: Detailed panel configuration windows.
- `styles.qss`: Stylesheet for the modern UI.

## Installation & Usage

### Prerequisites
The app requires `PyQt5` for the interface and `ezdxf` for blueprint generation.
```bash
pip install PyQt5 ezdxf
```

### Running the App
```bash
python metalBox.py
```

## Technologies
- **Python 3.x**
- **PyQt5** (GUI)
- **ezdxf** (CAD Export)

---
*Developed for efficient sheet metal box design.*
