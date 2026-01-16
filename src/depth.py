"""Depth map warping for shadow distortion."""

import numpy as np
from PIL import Image
import cv2


def warp_shadow_with_depth(shadow, depth_map, warp_strength=20):
    """
    Warp shadow based on depth map to simulate uneven terrain.
    
    White areas in depth map = closer (raise shadow)
    Black areas in depth map = farther (lower shadow)
    
    Args:
        shadow: PIL Image - Shadow in RGBA mode
        depth_map: PIL Image - Depth map in grayscale mode
        warp_strength: float - Strength of warping effect in pixels
        
    Returns:
        PIL Image: Warped shadow in RGBA mode
    """
    # Convert to numpy arrays
    shadow_array = np.array(shadow)
    depth_array = np.array(depth_map.convert('L'))
    
    # Normalize depth map to 0-1 range
    depth_normalized = depth_array.astype(np.float32) / 255.0
    
    # Resize depth map to match shadow if needed
    if depth_normalized.shape != shadow_array.shape[:2]:
        depth_normalized = cv2.resize(depth_normalized, 
                                     (shadow_array.shape[1], shadow_array.shape[0]))
    
    # Create displacement map
    # White (close) = positive displacement (upward in image space)
    # Black (far) = negative displacement (downward in image space)
    # We'll apply vertical displacement based on depth
    
    height, width = shadow_array.shape[:2]
    
    # Create coordinate maps
    x_coords, y_coords = np.meshgrid(np.arange(width), np.arange(height))
    
    # Calculate displacement: white areas move up, black areas move down
    # Invert depth so white (close) moves shadow up
    displacement = (depth_normalized - 0.5) * 2 * warp_strength
    
    # Apply vertical displacement
    new_y_coords = y_coords.astype(np.float32) - displacement
    new_x_coords = x_coords.astype(np.float32)
    
    # Clamp coordinates to valid range
    new_y_coords = np.clip(new_y_coords, 0, height - 1)
    new_x_coords = np.clip(new_x_coords, 0, width - 1)
    
    # Create remap arrays
    map_x = new_x_coords.astype(np.float32)
    map_y = new_y_coords.astype(np.float32)
    
    # Apply remapping for each channel
    warped_shadow = np.zeros_like(shadow_array)
    for channel in range(4):  # RGBA
        warped_shadow[:, :, channel] = cv2.remap(
            shadow_array[:, :, channel],
            map_x, map_y,
            interpolation=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=0
        )
    
    # Convert back to PIL Image
    warped_image = Image.fromarray(warped_shadow, mode='RGBA')
    
    return warped_image
