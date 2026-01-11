"""
Generate placeholder images for the game assets
This script creates simple colored images with text labels for each word
"""

import cv2
import numpy as np


def create_placeholder_image(word, color, output_path, size=(400, 400)):
    """
    Create a placeholder image with a colored background and text.
    
    Args:
        word: The word to display
        color: BGR color tuple for the background
        output_path: Path to save the image
        size: Image size (width, height)
    """
    # Create image with colored background
    img = np.ones((size[1], size[0], 3), dtype=np.uint8)
    img[:] = color
    
    # Add a border
    border_color = tuple([max(0, c - 50) for c in color])
    cv2.rectangle(img, (10, 10), (size[0] - 10, size[1] - 10), border_color, 20)
    
    # Add text in the center
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 2.5
    thickness = 4
    text_color = (255, 255, 255)
    
    # Get text size
    text_size = cv2.getTextSize(word.upper(), font, font_scale, thickness)[0]
    
    # Calculate position to center text
    text_x = (size[0] - text_size[0]) // 2
    text_y = (size[1] + text_size[1]) // 2
    
    # Draw text shadow
    shadow_offset = 3
    cv2.putText(img, word.upper(), (text_x + shadow_offset, text_y + shadow_offset),
               font, font_scale, (0, 0, 0), thickness + 2)
    
    # Draw text
    cv2.putText(img, word.upper(), (text_x, text_y),
               font, font_scale, text_color, thickness)
    
    # Add simple icon representation
    draw_simple_icon(img, word, size)
    
    # Save image
    cv2.imwrite(output_path, img)
    print(f"Created: {output_path}")


def draw_simple_icon(img, word, size):
    """Draw a simple icon representation for each word."""
    center_x = size[0] // 2
    icon_y = size[1] // 4
    
    if word == "car":
        # Draw a simple car shape
        # Body
        cv2.rectangle(img, (center_x - 80, icon_y - 20), 
                     (center_x + 80, icon_y + 30), (200, 200, 200), -1)
        # Roof
        pts = np.array([[center_x - 50, icon_y - 20], 
                       [center_x - 30, icon_y - 50],
                       [center_x + 30, icon_y - 50],
                       [center_x + 50, icon_y - 20]], np.int32)
        cv2.fillPoly(img, [pts], (200, 200, 200))
        # Wheels
        cv2.circle(img, (center_x - 50, icon_y + 30), 15, (50, 50, 50), -1)
        cv2.circle(img, (center_x + 50, icon_y + 30), 15, (50, 50, 50), -1)
        
    elif word == "bear":
        # Draw a simple bear face
        # Head
        cv2.circle(img, (center_x, icon_y), 50, (139, 90, 60), -1)
        # Ears
        cv2.circle(img, (center_x - 40, icon_y - 40), 20, (139, 90, 60), -1)
        cv2.circle(img, (center_x + 40, icon_y - 40), 20, (139, 90, 60), -1)
        # Eyes
        cv2.circle(img, (center_x - 20, icon_y - 10), 8, (0, 0, 0), -1)
        cv2.circle(img, (center_x + 20, icon_y - 10), 8, (0, 0, 0), -1)
        # Nose
        cv2.circle(img, (center_x, icon_y + 10), 10, (0, 0, 0), -1)
        # Mouth
        cv2.ellipse(img, (center_x, icon_y + 20), (20, 10), 0, 0, 180, (0, 0, 0), 2)
        
    elif word == "laptop":
        # Draw a simple laptop
        # Screen
        cv2.rectangle(img, (center_x - 70, icon_y - 50), 
                     (center_x + 70, icon_y + 10), (60, 60, 60), -1)
        cv2.rectangle(img, (center_x - 60, icon_y - 40), 
                     (center_x + 60, icon_y), (100, 150, 200), -1)
        # Keyboard base
        pts = np.array([[center_x - 80, icon_y + 10], 
                       [center_x - 70, icon_y + 40],
                       [center_x + 70, icon_y + 40],
                       [center_x + 80, icon_y + 10]], np.int32)
        cv2.fillPoly(img, [pts], (80, 80, 80))
        
    elif word == "airplane":
        # Draw a simple airplane
        # Body
        cv2.rectangle(img, (center_x - 10, icon_y - 40), 
                     (center_x + 10, icon_y + 40), (200, 200, 200), -1)
        # Wings
        cv2.rectangle(img, (center_x - 60, icon_y - 10), 
                     (center_x + 60, icon_y + 10), (200, 200, 200), -1)
        # Tail
        pts = np.array([[center_x - 10, icon_y - 40], 
                       [center_x - 30, icon_y - 60],
                       [center_x + 10, icon_y - 40]], np.int32)
        cv2.fillPoly(img, [pts], (200, 200, 200))
        # Windows
        for i in range(-2, 3):
            cv2.circle(img, (center_x, icon_y + i * 15), 5, (100, 150, 255), -1)


def main():
    """Generate all placeholder images."""
    print("Generating placeholder images for the game...")
    print()
    
    # Define words and their colors (BGR format)
    images = [
        ("car", (50, 100, 200), "assets/images/car.png"),      # Red-orange
        ("bear", (100, 150, 100), "assets/images/bear.png"),   # Green
        ("laptop", (200, 150, 50), "assets/images/laptop.png"), # Blue
        ("airplane", (150, 100, 200), "assets/images/airplane.png") # Purple
    ]
    
    # Create each image
    for word, color, path in images:
        create_placeholder_image(word, color, path)
    
    print()
    print("All images generated successfully!")
    print("Images are located in: assets/images/")


if __name__ == "__main__":
    main()
