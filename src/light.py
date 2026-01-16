"""Light angle and elevation to vector math utilities."""

import math


def light_to_vector(angle_degrees):
    """
    Convert light angle to 2D direction vector.
    
    Args:
        angle_degrees: Light angle in degrees (0-360)
                       - 0° = right
                       - 90° = down
                       - 180° = left
                       - 270° = up
                       
    Returns:
        tuple: (dx, dy) direction vector (normalized)
    """
    # Convert to radians
    angle_rad = math.radians(angle_degrees)
    
    # Calculate direction vector
    # Note: In image coordinates, y increases downward
    # So we use standard math convention but may need to adjust for image space
    dx = math.cos(angle_rad)
    dy = math.sin(angle_rad)
    
    return (dx, dy)


def elevation_to_shadow_length(elevation_degrees, base_length=100, min_length=20, max_length=500):
    """
    Convert light elevation to shadow length.
    
    Lower elevation = longer shadow (light is more horizontal)
    Higher elevation = shorter shadow (light is more vertical)
    
    Args:
        elevation_degrees: Light elevation in degrees (0-90)
                           - 0° = horizontal (very long shadow)
                           - 90° = vertical (very short shadow)
        base_length: Base shadow length multiplier
        min_length: Minimum shadow length in pixels
        max_length: Maximum shadow length in pixels
        
    Returns:
        float: Shadow length in pixels
    """
    # Clamp elevation to valid range
    elevation_degrees = max(1, min(89, elevation_degrees))  # Avoid division by zero
    
    # Convert to radians
    elevation_rad = math.radians(elevation_degrees)
    
    # Calculate shadow length using tangent
    # Lower elevation = smaller tan value = longer shadow
    length = base_length / math.tan(elevation_rad)
    
    # Clamp to reasonable bounds
    length = max(min_length, min(max_length, length))
    
    return length
