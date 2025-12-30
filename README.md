# OpenPose Annotator

A high-performance Python application for manual keypoint annotation in OpenPose formats. This tool allows users to load images, annotate keypoints via click-and-point, and export results in standard JSON and visual mask formats.

## Key Features

- **Multi-Format Support**: Switch between **BODY_25** and **COCO-18** formats.
- **Advanced Navigation**:
  - **Zoom**: Smooth mouse wheel zooming focused on the cursor.
  - **Pan**: Right-click or middle-click and drag to navigate large images.
- **Enhanced Visualization**:
  - **Opacity**: Bones (lines) are rendered with 70% opacity, allowing you to see through overlapping limbs and maintain context with the background image.
  - **Custom Aesthetics**: Points use format-specific colors (e.g., COCO-18 uses a dedicated joint color palette).
- **Edit Mode**: After finishing an annotation, points become draggable for precise fine-tuning.
- **Quick Controls**:
  - **Undo**: `Ctrl+Z` to remove the last point.
  - **Skip**: `Space` to skip a point that is out of frame.
- **Exports**:
  - **JSON**: Standard OpenPose-compatible JSON output.
  - **Mask**: High-resolution PNG of the skeleton on a black background.

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd open-poser
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```

2. **Select Format**: Use the format dropdown (e.g., `COCO_18`) before starting.
3. **Load Image**: Click "Load Image" to pick your base image.
4. **Annotate**: Follow the on-screen instructions to click each joint.
5. **Adjust**: If needed, drag points to reposition them.
6. **Save**: Export your work using "Save JSON" or "Save Mask".

## File Structure

- `main.py`: Entry point for the application.
- `annotator_gui.py`: Core logic for the GUI, coordinate transforms, and rendering.
- `requirements.txt`: Project dependencies (Pillow).

## Credits
Built with Python, Tkinter, and PIL.
