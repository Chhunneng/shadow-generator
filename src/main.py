#!/usr/bin/env python3
"""CLI entry point for shadow generator."""

import argparse
import os
import sys
from pathlib import Path

from .io_utils import load_foreground_with_auto_removal, load_background, load_depth, save_image
from .mask import extract_foreground_mask, mask_to_image
from .shadow import generate_shadow
from .depth import warp_shadow_with_depth
from .composite import composite_images


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description='Generate realistic shadows by projecting subject silhouettes onto backgrounds.'
    )
    
    parser.add_argument(
        '--foreground',
        type=str,
        required=True,
        help='Path to foreground image (background will be auto-removed if image has no transparency)'
    )
    
    parser.add_argument(
        '--background',
        type=str,
        required=True,
        help='Path to background image'
    )
    
    parser.add_argument(
        '--depth',
        type=str,
        default=None,
        help='Optional path to depth map (grayscale image)'
    )
    
    parser.add_argument(
        '--angle',
        type=float,
        default=135.0,
        help='Light angle in degrees (0-360). Default: 135'
    )
    
    parser.add_argument(
        '--elevation',
        type=float,
        default=30.0,
        help='Light elevation in degrees (0-90). Lower = longer shadow. Default: 30'
    )
    
    parser.add_argument(
        '--output-dir',
        type=str,
        default='output',
        help='Output directory for generated images. Default: output'
    )
    
    args = parser.parse_args()
    
    # Validate inputs
    if not os.path.exists(args.foreground):
        print(f"Error: Foreground image not found: {args.foreground}")
        sys.exit(1)
    
    if not os.path.exists(args.background):
        print(f"Error: Background image not found: {args.background}")
        sys.exit(1)
    
    if args.depth and not os.path.exists(args.depth):
        print(f"Error: Depth map not found: {args.depth}")
        sys.exit(1)
    
    # Validate angle and elevation
    if args.angle < 0 or args.angle > 360:
        print(f"Warning: Angle {args.angle} is outside 0-360 range. Clamping...")
        args.angle = max(0, min(360, args.angle))
    
    if args.elevation < 0 or args.elevation > 90:
        print(f"Warning: Elevation {args.elevation} is outside 0-90 range. Clamping...")
        args.elevation = max(0, min(90, args.elevation))
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    print("Loading images...")
    # Load images (with automatic background removal if needed)
    foreground = load_foreground_with_auto_removal(args.foreground)
    background = load_background(args.background)
    
    print("Extracting foreground mask...")
    # Extract mask
    mask = extract_foreground_mask(foreground)
    
    # Save mask for debugging
    mask_image = mask_to_image(mask)
    mask_path = os.path.join(args.output_dir, 'mask_debug.png')
    save_image(mask_image, mask_path)
    
    print(f"Generating shadow (angle={args.angle}°, elevation={args.elevation}°)...")
    # Generate shadow
    shadow = generate_shadow(mask, args.angle, args.elevation)
    
    # Apply depth warping if depth map provided
    if args.depth:
        print("Applying depth map warping...")
        depth_map = load_depth(args.depth)
        shadow = warp_shadow_with_depth(shadow, depth_map)
    
    # Save shadow only
    shadow_path = os.path.join(args.output_dir, 'shadow_only.png')
    save_image(shadow, shadow_path)
    
    print("Compositing final image...")
    # Composite images
    composite = composite_images(background, shadow, foreground)
    
    # Save composite
    composite_path = os.path.join(args.output_dir, 'composite.png')
    save_image(composite, composite_path)
    
    print("\nDone! Generated files:")
    print(f"  - {mask_path}")
    print(f"  - {shadow_path}")
    print(f"  - {composite_path}")


if __name__ == '__main__':
    main()
