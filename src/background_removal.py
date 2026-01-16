"""Automatic background removal using rembg AI library."""

from PIL import Image
from rembg import remove


def remove_background(image):
    """
    Remove background from image using rembg AI library.
    
    rembg uses a deep learning model to automatically detect and remove
    backgrounds with high accuracy. It works well with people, objects,
    and various subjects.
    
    Args:
        image: PIL Image in RGB or RGBA mode
        
    Returns:
        PIL Image in RGBA mode with transparent background
    """
    # Convert to RGB if needed (rembg works with RGB)
    if image.mode == 'RGBA':
        # Convert RGBA to RGB for processing
        rgb_image = image.convert('RGB')
    else:
        rgb_image = image
    
    # Remove background using rembg
    # The remove() function returns a PIL Image with RGBA mode
    output = remove(rgb_image)
    
    return output
