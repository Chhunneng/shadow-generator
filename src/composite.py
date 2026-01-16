"""Final image compositing utilities."""

from PIL import Image
import numpy as np


def composite_images(background, shadow, foreground, position='center'):
    """
    Composite background, shadow, and foreground in correct order.
    
    Layer order:
    1. Background (bottom)
    2. Shadow (middle, darkens background)
    3. Foreground (top, with alpha)
    
    Args:
        background: PIL Image - Background in RGBA mode
        shadow: PIL Image - Shadow in RGBA mode
        foreground: PIL Image - Foreground in RGBA mode (kept at original size)
        position: str - Position to place foreground ('center', 'top-left', 'top-right', 'bottom-left', 'bottom-right')
        
    Returns:
        PIL Image: Final composite in RGBA mode
    """
    # Get background dimensions
    bg_width, bg_height = background.size
    
    # Convert to numpy arrays for easier manipulation
    bg_array = np.array(background).astype(np.float32)
    shadow_array = np.array(shadow).astype(np.float32)
    fg_array = np.array(foreground).astype(np.float32)
    
    # Normalize to 0-1 range
    bg_array = bg_array / 255.0
    shadow_array = shadow_array / 255.0
    fg_array = fg_array / 255.0
    
    # Start with background
    result = bg_array.copy()
    
    # Calculate position to place foreground (preserve original size)
    fg_height, fg_width = fg_array.shape[:2]
    shadow_height, shadow_width = shadow_array.shape[:2]
    
    if position == 'center':
        x_offset = (bg_width - fg_width) // 2
        y_offset = (bg_height - fg_height) // 2
    elif position == 'top-left':
        x_offset = 0
        y_offset = 0
    elif position == 'top-right':
        x_offset = bg_width - fg_width
        y_offset = 0
    elif position == 'bottom-left':
        x_offset = 0
        y_offset = bg_height - fg_height
    elif position == 'bottom-right':
        x_offset = bg_width - fg_width
        y_offset = bg_height - fg_height
    else:  # default to center
        x_offset = (bg_width - fg_width) // 2
        y_offset = (bg_height - fg_height) // 2
    
    # Clamp offsets to ensure foreground fits within background
    x_offset = max(0, min(x_offset, bg_width - fg_width))
    y_offset = max(0, min(y_offset, bg_height - fg_height))
    
    # Place shadow at the same position as foreground (shadow is same size as foreground)
    # Calculate shadow position (same as foreground position)
    shadow_x_offset = x_offset
    shadow_y_offset = y_offset
    
    # Calculate the region where shadow will be placed
    shadow_x_end = min(shadow_x_offset + shadow_width, bg_width)
    shadow_y_end = min(shadow_y_offset + shadow_height, bg_height)
    
    # Calculate the portion of shadow to use (in case it's partially outside)
    shadow_x_start = max(0, -shadow_x_offset)
    shadow_y_start = max(0, -shadow_y_offset)
    shadow_x_end_local = shadow_x_start + (shadow_x_end - shadow_x_offset)
    shadow_y_end_local = shadow_y_start + (shadow_y_end - shadow_y_offset)
    
    # Extract the relevant portion of shadow
    shadow_portion_alpha = shadow_array[shadow_y_start:shadow_y_end_local, shadow_x_start:shadow_x_end_local, 3:4]
    
    # Get the background region where shadow will be placed
    bg_shadow_region = result[shadow_y_offset:shadow_y_end, shadow_x_offset:shadow_x_end, :3]
    
    # Apply shadow using multiply blend mode (darkens background)
    # Shadow alpha determines how much to darken
    shadow_factor = 1.0 - (shadow_portion_alpha * 0.7)  # 0.7 = shadow darkness
    darkened_region = bg_shadow_region * shadow_factor
    
    # Place the darkened region back into result
    result[shadow_y_offset:shadow_y_end, shadow_x_offset:shadow_x_end, :3] = darkened_region
    
    # Extract foreground alpha and RGB
    fg_alpha = fg_array[:, :, 3:4]
    fg_rgb = fg_array[:, :, :3]
    
    # Calculate the region where foreground will be placed
    x_end = min(x_offset + fg_width, bg_width)
    y_end = min(y_offset + fg_height, bg_height)
    
    # Calculate the portion of foreground to use (in case it's partially outside)
    fg_x_start = max(0, -x_offset)
    fg_y_start = max(0, -y_offset)
    fg_x_end = fg_x_start + (x_end - x_offset)
    fg_y_end = fg_y_start + (y_end - y_offset)
    
    # Extract the relevant portion of foreground
    fg_portion_alpha = fg_alpha[fg_y_start:fg_y_end, fg_x_start:fg_x_end]
    fg_portion_rgb = fg_rgb[fg_y_start:fg_y_end, fg_x_start:fg_x_end]
    
    # Get the background region where foreground will be placed
    bg_region = result[y_offset:y_end, x_offset:x_end, :3]
    
    # Alpha blend foreground onto background region
    blended_region = fg_portion_rgb * fg_portion_alpha + bg_region * (1 - fg_portion_alpha)
    
    # Place the blended region back into result
    result[y_offset:y_end, x_offset:x_end, :3] = blended_region
    
    # Update alpha channel
    result[y_offset:y_end, x_offset:x_end, 3:4] = np.maximum(
        result[y_offset:y_end, x_offset:x_end, 3:4],
        fg_portion_alpha
    )
    
    # Convert back to 0-255 range
    result = np.clip(result * 255.0, 0, 255).astype(np.uint8)
    
    # Create final PIL Image
    composite = Image.fromarray(result, mode='RGBA')
    
    return composite
