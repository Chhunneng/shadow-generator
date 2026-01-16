# Shadow Generator

A Python CLI tool that generates realistic shadows by projecting subject silhouettes onto backgrounds. The shadow is derived from the actual foreground mask, not a fake drop shadow, with configurable light direction and elevation.

## Features

- **Automatic Background Removal**: Automatically removes background from foreground images using the `rembg` AI library (works with regular photos, no need for pre-cut images)
- **Realistic Shadow Generation**: Shadow shape matches the subject's silhouette
- **Directional Light Control**: Configure light angle (0-360°) and elevation (0-90°)
- **Contact Shadow**: Sharp, dark shadow near the feet that fades quickly
- **Soft Shadow Falloff**: Shadow becomes softer and lighter as distance increases
- **Optional Depth Map Warping**: Distort shadow based on terrain unevenness

## Installation

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage (Default Settings)

```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG
```

### Basic Usage with Custom Light Settings

```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG \
  --angle 135 \
  --elevation 30
```

### Using JPG Image (Auto Background Removal)

```bash
python -m src.main \
  --foreground data/foreground.JPG \
  --background data/background.JPG \
  --angle 135 \
  --elevation 30
```

### With Depth Map

```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG \
  --depth data/depth.png \
  --angle 135 \
  --elevation 30
```

### Long Shadow (Low Elevation)

```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG \
  --angle 135 \
  --elevation 15
```

### Short Shadow (High Elevation)

```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG \
  --angle 135 \
  --elevation 60
```

### Custom Output Directory

```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG \
  --angle 45 \
  --elevation 25 \
  --output-dir output/my_result
```

### Command-Line Arguments

- `--foreground` (required): Path to foreground image (background will be automatically removed if the image has no transparency)
- `--background` (required): Path to background image
- `--depth` (optional): Path to grayscale depth map (white = closer, black = farther)
- `--angle` (default: 135): Light angle in degrees (0-360)
  - 0° = shadow cast to the right
  - 90° = shadow cast downward
  - 180° = shadow cast to the left
  - 270° = shadow cast upward
- `--elevation` (default: 30): Light elevation in degrees (0-90)
  - Lower elevation (0-30°) = longer shadow (light is more horizontal)
  - Higher elevation (60-90°) = shorter shadow (light is more vertical)
- `--output-dir` (default: `output`): Directory where output images will be saved

## Output Files

The tool generates three output images in the specified output directory:

1. **`mask_debug.png`**: Binary mask showing the extracted foreground silhouette (for debugging)
2. **`shadow_only.png`**: The generated shadow on a transparent background
3. **`composite.png`**: Final composite image with background, shadow, and foreground

## Algorithm Explanation

### Automatic Background Removal

The tool automatically detects if your foreground image needs background removal:

- **Images with transparency**: If your image already has a transparent background (PNG with alpha channel), it will be used as-is
- **Images without transparency**: If your image is a regular photo (JPG, PNG without alpha, etc.), the tool automatically removes the background using the `rembg` AI library

**How it works:**
- The `rembg` library uses a deep learning model to automatically detect and remove backgrounds
- It works well with people, objects, and various subjects without requiring the subject to be centered
- The AI model analyzes the image and creates a mask that identifies the foreground subject
- The background is made transparent, leaving only the subject

**Note**: The `rembg` library will download a model file on first use (requires internet connection). After that, it works offline.

### Shadow Generation Approach

The shadow is generated using a **layered blur approach**:

1. **Mask Extraction**: The foreground's alpha channel is extracted to create a binary mask representing the subject's silhouette.

2. **Light Direction Calculation**: 
   - Light angle is converted to a 2D direction vector using trigonometry
   - Light elevation determines the shadow length (lower elevation = longer shadow)

3. **Layered Shadow Projection**:
   - The mask is projected along the light direction vector
   - Multiple layers are created at increasing distances from the contact point
   - Each layer has:
     - **Opacity**: High near the feet (0.8), decreasing exponentially with distance
     - **Blur radius**: Small near the feet (1px), increasing with distance (up to 30px)
   - Layers are accumulated to create a smooth falloff

4. **Contact Shadow**: The first few layers have minimal blur and high opacity, creating a sharp, dark shadow where the subject touches the ground.

5. **Soft Falloff**: As distance increases, blur radius increases and opacity decreases, creating a natural soft shadow that fades away.

### Depth Map Warping (Optional)

If a depth map is provided:
- The depth map is normalized (white = close, black = far)
- Shadow pixels are vertically displaced based on depth values
- This creates the illusion of shadow bending over uneven terrain
- The effect is visually plausible rather than physically perfect

### Compositing

The final image is composited in this order:
1. Background (bottom layer)
2. Shadow (middle layer, darkens the background using multiply blend)
3. Foreground (top layer, with alpha blending)

## Example Workflow

1. Prepare your images:
   - `foreground.png` or `foreground.jpg`: Subject image (can be a regular photo - background will be auto-removed)
   - `background.JPG`: Background scene
   - `depth.png` (optional): Grayscale depth map

2. Run the generator:
```bash
python -m src.main \
  --foreground data/foreground.png \
  --background data/background.JPG \
  --angle 135 \
  --elevation 25
```

3. Check the output directory for:
   - `composite.png` - Your final image
   - `shadow_only.png` - The shadow layer
   - `mask_debug.png` - The extracted mask

## Technical Details

- **Libraries Used**: Pillow (PIL), NumPy, OpenCV, rembg
- **Shadow Layers**: 50 layers by default for smooth falloff
- **Blur Range**: 1px (contact) to 30px (far shadow)
- **Opacity Range**: 0.8 (contact) to 0.0 (far shadow)

## Notes

- The shadow shape always matches the subject's silhouette - no fake shapes or CSS-style drop shadows
- Focus is on visual plausibility rather than perfect physics
- Lower elevation angles create longer, more dramatic shadows
- Higher elevation angles create shorter, subtler shadows

## Project Structure

```
shadow-generator/
├── data/              # Input images directory (place your images here)
├── output/            # Generated images directory
├── src/               # Source code
│   ├── main.py        # CLI entry point
│   ├── io_utils.py    # Image loading/saving
│   ├── mask.py        # Mask extraction
│   ├── light.py       # Light calculations
│   ├── shadow.py      # Shadow generation
│   ├── depth.py       # Depth map warping
│   ├── composite.py   # Image compositing
│   └── background_removal.py  # Background removal
├── README.md          # This file
├── requirements.txt   # Python dependencies
└── LICENSE            # MIT License
```

## Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
