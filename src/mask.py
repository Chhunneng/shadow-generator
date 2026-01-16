"""Foreground mask extraction from alpha channel."""

import numpy as np
from PIL import Image


def extract_foreground_mask(foreground_rgba, threshold=128):
    """
    Extract binary mask from foreground image's alpha channel.
    
    Args:
        foreground_rgba: PIL Image in RGBA mode
        threshold: Alpha value threshold (0-255). Pixels above this are considered foreground.
        
    Returns:
        numpy array: Binary mask (1 = subject, 0 = background) as uint8
    """
    # Extract alpha channel
    alpha_channel = np.array(foreground_rgba.split()[3])
    
    # Create binary mask: 1 where alpha > threshold, 0 otherwise
    binary_mask = (alpha_channel > threshold).astype(np.uint8) * 255
    
    return binary_mask


def mask_to_image(mask_array):
    """
    Convert numpy mask array to PIL Image for saving.
    
    Args:
        mask_array: numpy array (binary mask)
        
    Returns:
        PIL Image in 'L' (grayscale) mode
    """
    return Image.fromarray(mask_array, mode='L')
