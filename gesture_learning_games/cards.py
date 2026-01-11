"""
Card classes for the Gesture-Based Word to Picture Matching Game
Includes WordCard and PictureCard classes with drag-and-drop functionality
"""

import cv2
import numpy as np
from utils import draw_rounded_rectangle, draw_text_centered, is_point_in_rect, get_rect_center


class WordCard:
    """
    Represents a word card that can be dragged and matched with pictures.
    """
    
    def __init__(self, word, position, size=(180, 100), card_id=0):
        """
        Initialize a word card.
        
        Args:
            word: The word text to display
            position: Tuple (x, y) for card position
            size: Tuple (width, height) for card size
            card_id: Unique identifier for the card
        """
        self.word = word
        self.original_position = position
        self.position = list(position)  # Current position [x, y]
        self.size = size
        self.card_id = card_id
        self.is_dragging = False
        self.is_matched = False
        self.matched_picture_id = None
        
        # Visual properties
        self.color = (240, 240, 240)  # Light gray background
        self.text_color = (50, 50, 50)  # Dark gray text
        self.border_color = (100, 100, 100)  # Gray border
        self.dragging_color = (200, 255, 200)  # Light green when dragging
        self.matched_color = (150, 255, 150)  # Green when matched
        
    def get_rect(self):
        """Get the rectangle bounds of the card."""
        return (self.position[0], self.position[1], self.size[0], self.size[1])
    
    def get_center(self):
        """Get the center point of the card."""
        return get_rect_center(self.get_rect())
    
    def contains_point(self, point):
        """Check if a point is inside the card."""
        return is_point_in_rect(point, self.get_rect())
    
    def start_drag(self, hand_pos):
        """
        Start dragging the card.
        
        Args:
            hand_pos: Tuple (x, y) of the hand position
        """
        self.is_dragging = True
        # Calculate offset from hand to card CENTER (not top-left)
        card_center_x = self.position[0] + self.size[0] // 2
        card_center_y = self.position[1] + self.size[1] // 2
        self.drag_offset = [
            card_center_x - hand_pos[0],
            card_center_y - hand_pos[1]
        ]
    
    def update_drag(self, hand_pos):
        """
        Update card position while dragging.
        
        Args:
            hand_pos: Tuple (x, y) of the hand position
        """
        if self.is_dragging:
            # Calculate target position (center follows hand)
            target_center_x = hand_pos[0] + self.drag_offset[0]
            target_center_y = hand_pos[1] + self.drag_offset[1]
            
            # Convert center to top-left position
            target_x = target_center_x - self.size[0] // 2
            target_y = target_center_y - self.size[1] // 2
            
            # Smooth interpolation for stable dragging (reduces jitter)
            smoothing = 0.5  # 0 = instant, 1 = no movement
            self.position[0] = int(self.position[0] + (target_x - self.position[0]) * smoothing)
            self.position[1] = int(self.position[1] + (target_y - self.position[1]) * smoothing)
    
    def stop_drag(self):
        """Stop dragging the card."""
        self.is_dragging = False
    
    def reset_position(self):
        """Reset card to its original position."""
        self.position = list(self.original_position)
        self.is_dragging = False
    
    def match_with_picture(self, picture_id):
        """
        Mark the card as matched with a picture.
        
        Args:
            picture_id: ID of the matched picture card
        """
        self.is_matched = True
        self.matched_picture_id = picture_id
        self.is_dragging = False
    
    def draw(self, img):
        """
        Draw the word card on the image.
        
        Args:
            img: Image to draw on
        """
        rect = self.get_rect()
        
        # Choose color based on state
        if self.is_matched:
            bg_color = self.matched_color
            border_color = (0, 200, 0)  # Bright green border
        elif self.is_dragging:
            bg_color = self.dragging_color
            border_color = (0, 180, 0)  # Green border
        else:
            bg_color = self.color
            border_color = self.border_color
        
        # Draw filled rounded rectangle
        draw_rounded_rectangle(img, rect, bg_color, thickness=-1, radius=15, fill=True)
        
        # Draw border
        draw_rounded_rectangle(img, rect, border_color, thickness=3, radius=15)
        
        # Draw word text in center
        center = self.get_center()
        draw_text_centered(img, self.word, center, font_scale=1.0, 
                          color=self.text_color, thickness=2)


class PictureCard:
    """
    Represents a picture card that word cards are matched to.
    """
    
    def __init__(self, word, image_path, position, size=(180, 180), card_id=0):
        """
        Initialize a picture card.
        
        Args:
            word: The word this picture represents
            image_path: Path to the image file
            position: Tuple (x, y) for card position
            size: Tuple (width, height) for card size
            card_id: Unique identifier for the card
        """
        self.word = word
        self.image_path = image_path
        self.position = position
        self.size = size
        self.card_id = card_id
        self.is_matched = False
        self.matched_word_id = None
        
        # Load and resize image
        self.load_image()
        
        # Visual properties
        self.color = (255, 255, 255)  # White background
        self.border_color = (150, 150, 150)  # Gray border
        self.matched_color = (150, 255, 150)  # Green when matched
        
    def load_image(self):
        """Load and resize the image for this card."""
        try:
            # Try to load the image
            self.image = cv2.imread(self.image_path)
            if self.image is not None:
                # Resize to fit card with padding
                img_size = (self.size[0] - 40, self.size[1] - 40)
                self.image = cv2.resize(self.image, img_size)
            else:
                # Create placeholder if image not found
                self.create_placeholder()
        except:
            # Create placeholder if error occurs
            self.create_placeholder()
    
    def create_placeholder(self):
        """Create a placeholder image with the word."""
        img_size = (self.size[0] - 40, self.size[1] - 40)
        self.image = np.ones((img_size[1], img_size[0], 3), dtype=np.uint8) * 200
        
        # Draw the word on the placeholder
        center = (img_size[0] // 2, img_size[1] // 2)
        draw_text_centered(self.image, self.word, center, 
                          font_scale=0.8, color=(100, 100, 100), thickness=2)
    
    def get_rect(self):
        """Get the rectangle bounds of the card."""
        return (self.position[0], self.position[1], self.size[0], self.size[1])
    
    def get_center(self):
        """Get the center point of the card."""
        return get_rect_center(self.get_rect())
    
    def contains_point(self, point):
        """Check if a point is inside the card."""
        return is_point_in_rect(point, self.get_rect())
    
    def match_with_word(self, word_id):
        """
        Mark the card as matched with a word.
        
        Args:
            word_id: ID of the matched word card
        """
        self.is_matched = True
        self.matched_word_id = word_id
    
    def draw(self, img):
        """
        Draw the picture card on the image.
        
        Args:
            img: Image to draw on
        """
        x, y, w, h = self.get_rect()
        
        # Choose background color based on state
        bg_color = self.matched_color if self.is_matched else self.color
        border_color = (0, 200, 0) if self.is_matched else self.border_color
        
        # Draw filled rounded rectangle background
        draw_rounded_rectangle(img, self.get_rect(), bg_color, 
                              thickness=-1, radius=15, fill=True)
        
        # Draw border
        draw_rounded_rectangle(img, self.get_rect(), border_color, 
                              thickness=3, radius=15)
        
        # Draw image in center (with padding)
        if self.image is not None:
            img_h, img_w = self.image.shape[:2]
            paste_x = x + (w - img_w) // 2
            paste_y = y + (h - img_h) // 2
            
            # Ensure we don't go out of bounds
            if (paste_y >= 0 and paste_x >= 0 and 
                paste_y + img_h <= img.shape[0] and 
                paste_x + img_w <= img.shape[1]):
                img[paste_y:paste_y + img_h, paste_x:paste_x + img_w] = self.image
