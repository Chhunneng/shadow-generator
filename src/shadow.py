"""Core shadow generation with layered blur approach."""

import numpy as np
from PIL import Image
import cv2
from .light import light_to_vector, elevation_to_shadow_length


def generate_shadow(mask, angle, elevation, num_layers=50, max_blur=30):
    """
    Generate realistic shadow from mask using layered blur approach.
    
    The shadow is created by:
    1. Projecting the mask along the light direction
    2. Applying increasing blur and decreasing opacity with distance
    3. Accumulating multiple layers to create soft falloff
    
    Args:
        mask: numpy array - Binary mask (255 = subject, 0 = background)
        angle: float - Light angle in degrees (0-360)
        elevation: float - Light elevation in degrees (0-90)
        num_layers: int - Number of shadow layers (more = smoother falloff)
        max_blur: int - Maximum blur radius for farthest shadow
        
    Returns:
        PIL Image: Shadow as RGBA image (black shadow on transparent background)
    """
    # Get light direction and shadow length
    direction = light_to_vector(angle)
    shadow_length = elevation_to_shadow_length(elevation)
    
    # Convert mask to float for processing
    mask_float = mask.astype(np.float32) / 255.0
    
    # Create base shadow (black image with alpha)
    height, width = mask.shape
    shadow = np.zeros((height, width, 4), dtype=np.float32)  # RGBA
    
    # Calculate step size for layers
    step_size = shadow_length / num_layers
    
    # Generate shadow layers
    for i in range(num_layers):
        # Calculate distance from contact point
        distance = i * step_size
        
        # Calculate offset based on direction and distance
        offset_x = direction[0] * distance
        offset_y = direction[1] * distance
        
        # Shift the mask
        shifted_mask = shift_image(mask_float, offset_x, offset_y)
        
        # Calculate opacity: high near feet, low far away
        # Use exponential falloff for more realistic look
        opacity = 0.8 * np.exp(-distance / (shadow_length * 0.3))
        opacity = max(0.0, min(1.0, opacity))
        
        # Calculate blur radius: small near feet, large far away
        blur_radius = 1 + (max_blur - 1) * (distance / shadow_length)
        blur_radius = int(max(1, min(max_blur, blur_radius)))
        
        # Apply Gaussian blur (must be odd number)
        if blur_radius > 1:
            if blur_radius % 2 == 0:
                blur_radius += 1
            blurred = cv2.GaussianBlur(shifted_mask, (blur_radius, blur_radius), 0)
        else:
            blurred = shifted_mask
        
        # Apply opacity
        faded = blurred * opacity
        
        # Add to shadow (accumulate layers)
        # For RGB channels, use the faded mask value
        shadow[:, :, 0] = np.maximum(shadow[:, :, 0], faded * 0.0)  # R (black)
        shadow[:, :, 1] = np.maximum(shadow[:, :, 1], faded * 0.0)  # G (black)
        shadow[:, :, 2] = np.maximum(shadow[:, :, 2], faded * 0.0)  # B (black)
        shadow[:, :, 3] = np.maximum(shadow[:, :, 3], faded)  # Alpha
    
    # Normalize alpha channel to 0-255 range
    shadow[:, :, 3] = np.clip(shadow[:, :, 3] * 255, 0, 255)
    
    # Convert to uint8
    shadow = shadow.astype(np.uint8)
    
    # Create PIL Image
    shadow_image = Image.fromarray(shadow, mode='RGBA')
    
    return shadow_image


def shift_image(image, offset_x, offset_y):
    """
    Shift image by offset amount.
    
    Args:
        image: numpy array (2D float)
        offset_x: Horizontal offset in pixels
        offset_y: Vertical offset in pixels
        
    Returns:
        numpy array: Shifted image
    """
    height, width = image.shape
    
    # Create transformation matrix for translation
    M = np.float32([[1, 0, offset_x], [0, 1, offset_y]])
    
    # Apply translation
    shifted = cv2.warpAffine(image, M, (width, height), 
                             borderMode=cv2.BORDER_CONSTANT, 
                             borderValue=0.0)
    
    return shifted
