"""
Utility functions for the Gesture-Based Word to Picture Matching Game
Includes distance calculations, collision detection, and drawing helpers
"""

import cv2
import numpy as np
import math


def calculate_distance(point1, point2):
    """
    Calculate Euclidean distance between two points.
    
    Args:
        point1: Tuple (x, y) for first point
        point2: Tuple (x, y) for second point
    
    Returns:
        float: Distance between the two points
    """
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def is_point_in_rect(point, rect):
    """
    Check if a point is inside a rectangle.
    
    Args:
        point: Tuple (x, y) for the point
        rect: Tuple (x, y, width, height) for the rectangle
    
    Returns:
        bool: True if point is inside rectangle
    """
    x, y = point
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def draw_rounded_rectangle(img, rect, color, thickness=2, radius=15, fill=False):
    """
    Draw a rounded rectangle on the image.
    
    Args:
        img: Image to draw on
        rect: Tuple (x, y, width, height)
        color: BGR color tuple
        thickness: Line thickness (default: 2)
        radius: Corner radius (default: 15)
        fill: Whether to fill the rectangle (default: False)
    
    Returns:
        None (modifies image in place)
    """
    x, y, w, h = rect
    
    line_thickness = thickness if not fill else -1
    
    # Draw corners
    cv2.ellipse(img, (x + radius, y + radius), (radius, radius), 180, 0, 90, color, line_thickness)
    cv2.ellipse(img, (x + w - radius, y + radius), (radius, radius), 270, 0, 90, color, line_thickness)
    cv2.ellipse(img, (x + radius, y + h - radius), (radius, radius), 90, 0, 90, color, line_thickness)
    cv2.ellipse(img, (x + w - radius, y + h - radius), (radius, radius), 0, 0, 90, color, line_thickness)
    
    # Draw lines (only if not filling)
    if not fill:
        cv2.line(img, (x + radius, y), (x + w - radius, y), color, thickness)
        cv2.line(img, (x + radius, y + h), (x + w - radius, y + h), color, thickness)
        cv2.line(img, (x, y + radius), (x, y + h - radius), color, thickness)
        cv2.line(img, (x + w, y + radius), (x + w, y + h - radius), color, thickness)
    
    # Fill the interior if requested
    if fill:
        cv2.rectangle(img, (x + radius, y), (x + w - radius, y + h), color, -1)
        cv2.rectangle(img, (x, y + radius), (x + w, y + h - radius), color, -1)


def draw_text_centered(img, text, center_pos, font_scale=0.8, color=(255, 255, 255), 
                       thickness=2, bg_color=None, padding=10):
    """
    Draw text centered at a given position with optional background.
    
    Args:
        img: Image to draw on
        text: Text string to draw
        center_pos: Tuple (x, y) for center position
        font_scale: Font scale (default: 0.8)
        color: Text color (default: white)
        thickness: Text thickness (default: 2)
        bg_color: Background color (default: None)
        padding: Background padding (default: 10)
    
    Returns:
        None (modifies image in place)
    """
    font = cv2.FONT_HERSHEY_SIMPLEX
    text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
    
    # Calculate text position (bottom-left corner for cv2.putText)
    text_x = center_pos[0] - text_size[0] // 2
    text_y = center_pos[1] + text_size[1] // 2
    
    # Draw background if specified
    if bg_color is not None:
        bg_rect = (
            text_x - padding,
            text_y - text_size[1] - padding,
            text_size[0] + 2 * padding,
            text_size[1] + 2 * padding
        )
        cv2.rectangle(img, 
                     (bg_rect[0], bg_rect[1]), 
                     (bg_rect[0] + bg_rect[2], bg_rect[1] + bg_rect[3]),
                     bg_color, -1)
    
    # Draw text
    cv2.putText(img, text, (text_x, text_y), font, font_scale, color, thickness)


def check_collision(rect1, rect2):
    """
    Check if two rectangles collide (overlap).
    
    Args:
        rect1: Tuple (x, y, width, height)
        rect2: Tuple (x, y, width, height)
    
    Returns:
        bool: True if rectangles overlap
    """
    x1, y1, w1, h1 = rect1
    x2, y2, w2, h2 = rect2
    
    # Check if rectangles don't overlap (then negate)
    if (x1 + w1 < x2 or x2 + w2 < x1 or 
        y1 + h1 < y2 or y2 + h2 < y1):
        return False
    return True


def get_rect_center(rect):
    """
    Get the center point of a rectangle.
    
    Args:
        rect: Tuple (x, y, width, height)
    
    Returns:
        Tuple (center_x, center_y)
    """
    x, y, w, h = rect
    return (x + w // 2, y + h // 2)


def interpolate_position(current_pos, target_pos, smoothing_factor=0.3):
    """
    Smoothly interpolate between current and target position.
    
    Args:
        current_pos: Tuple (x, y) current position
        target_pos: Tuple (x, y) target position
        smoothing_factor: Interpolation factor 0-1 (default: 0.3)
    
    Returns:
        Tuple (new_x, new_y)
    """
    new_x = int(current_pos[0] + (target_pos[0] - current_pos[0]) * smoothing_factor)
    new_y = int(current_pos[1] + (target_pos[1] - current_pos[1]) * smoothing_factor)
    return (new_x, new_y)


def create_gradient_background(width, height, color1, color2):
    """
    Create a vertical gradient background.
    
    Args:
        width: Image width
        height: Image height
        color1: Top color (BGR tuple)
        color2: Bottom color (BGR tuple)
    
    Returns:
        numpy array: Gradient image
    """
    gradient = np.zeros((height, width, 3), dtype=np.uint8)
    
    for y in range(height):
        ratio = y / height
        b = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        r = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        gradient[y, :] = [b, g, r]
    
    return gradient
