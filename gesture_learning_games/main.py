"""
Main game application with menu system.
Handles game states, UI rendering, and hand gesture input for multiple games.
"""

import cv2
import time
import random
import numpy as np
from hand_tracking import HandTracker
from cards import WordCard, PictureCard
from utils import check_collision, calculate_distance, is_point_in_rect

class GestureMatchingGame:
    """Main game class with menu and multiple game modes."""
    
    def __init__(self):
        """Initialize the game with menu system."""
        # Initialize video capture
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Get actual frame dimensions
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Initialize hand tracker
        self.hand_tracker = HandTracker()
        
        # Game state management
        self.current_state = "menu"  # "menu", "game1", "game2"
        
        # Menu setup
        self.setup_menu()
        
        # Initialize all games
        self.init_word_game()
        self.init_color_game()
        self.init_shape_game()
        self.init_math_quiz()
        self.init_balloon_game()
        self.init_math_quiz()
    
    def setup_menu(self):
        """Setup menu buttons and layout with modern design."""
        button_width = 360
        button_height = 84
        button_spacing = 20
        
        # Calculate to fit all 5 buttons vertically centered
        total_height = 5 * button_height + 4 * button_spacing
        start_y = (self.height - total_height) // 2 + 60
        
        # Define all 5 game buttons with modern color scheme
        self.menu_buttons = [
            {
                "label": "WORD MATCH",
                "subtitle": "Match words to pictures",
                "icon_type": "text",
                "position": (self.width // 2 - button_width // 2, start_y),
                "size": (button_width, button_height),
                "color": (243, 150, 33),  # Vibrant blue
                "hover_color": (255, 179, 71),
                "game": "game1",
                "is_hovered": False
            },
            {
                "label": "COLOR MATCH",
                "subtitle": "Match color names",
                "icon_type": "palette",
                "position": (self.width // 2 - button_width // 2, start_y + button_height + button_spacing),
                "size": (button_width, button_height),
                "color": (176, 39, 156),  # Vibrant purple
                "hover_color": (206, 93, 186),
                "game": "game2",
                "is_hovered": False
            },
            {
                "label": "SHAPE MATCH",
                "subtitle": "Match geometric shapes",
                "icon_type": "shapes",
                "position": (self.width // 2 - button_width // 2, start_y + 2 * (button_height + button_spacing)),
                "size": (button_width, button_height),
                "color": (80, 175, 76),  # Vibrant green
                "hover_color": (129, 199, 132),
                "game": "game3",
                "is_hovered": False
            },
            {
                "label": "MATH QUIZ",
                "subtitle": "Answer with gestures",
                "icon_type": "math",
                "position": (self.width // 2 - button_width // 2, start_y + 3 * (button_height + button_spacing)),
                "size": (button_width, button_height),
                "color": (0, 152, 255),  # Vibrant orange
                "hover_color": (77, 182, 255),
                "game": "game4",
                "is_hovered": False
            },
            {
                "label": "BALLOON HUNT",
                "subtitle": "Pop floating balloons",
                "icon_type": "balloon",
                "position": (self.width // 2 - button_width // 2, start_y + 4 * (button_height + button_spacing)),
                "size": (button_width, button_height),
                "color": (54, 67, 244),  # Vibrant red
                "hover_color": (100, 119, 246),
                "game": "game5",
                "is_hovered": False
            }
        ]
    def init_word_game(self):
        """Initialize Game 1: Word-Picture Matching."""
        # Word-picture pairs
        self.word_picture_pairs = [
            ("car", "assets/images/car.png"),
            ("bear", "assets/images/bear.png"),
            ("laptop", "assets/images/laptop.png"),
            ("airplane", "assets/images/airplane.png")
        ]
        
        # Game 1 state
        self.word_cards = []
        self.picture_cards = []
        self.word_game_score = 0
        self.word_game_start_time = None
        self.word_game_matches = 0
        self.word_game_total_matches = len(self.word_picture_pairs)
        self.word_game_incorrect_attempts = 0
        self.word_game_feedback_message = None
        self.word_game_feedback_start_time = None
        self.word_game_dragging_card = None
        
        # Game 1 reset button
        self.word_game_reset_button = {
            'position': (self.width // 2 - 100, self.height - 80),
            'size': (200, 60),
            'is_hovered': False
        }
        
        # Create Game 1 cards
        self.create_word_cards()
    
    def init_color_game(self):
        """Initialize Game 2: Color Matching."""
        # Color pairs (name, BGR color)
        self.color_pairs = [
            ("RED", (0, 0, 255)),
            ("BLUE", (255, 0, 0)),
            ("GREEN", (0, 255, 0)),
            ("YELLOW", (0, 255, 255))
        ]
        
        # Game 2 state
        self.color_word_cards = []
        self.color_circle_cards = []
        self.color_game_score = 0
        self.color_game_start_time = None
        self.color_game_matches = 0
        self.color_game_total_matches = len(self.color_pairs)
        self.color_game_incorrect_attempts = 0
        self.color_game_feedback_message = None
        self.color_game_feedback_start_time = None
        self.color_game_dragging_card = None
        
        # Game 2 reset button
        self.color_game_reset_button = {
            'position': (self.width // 2 - 100, self.height - 80),
            'size': (200, 60),
            'is_hovered': False
        }
        
        # Create Game 2 cards
        self.create_color_cards()
    

    
    def init_math_game(self):
        """Initialize math quiz game."""
        self.math_questions = [
            {
                "question": "What is 5 + 3?",
                "choices": ["6", "8", "9", "7"],
                "correct": 2  # Index of correct answer (8)
            },
            {
                "question": "What is 12 - 4?",
                "choices": ["6", "7", "8", "9"],
                "correct": 3  # Index of correct answer (8)
            },
            {
                "question": "What is 6 × 2?",
                "choices": ["10", "11", "12", "14"],
                "correct": 3  # Index of correct answer (12)
            }
        ]
        
        self.math_current_question = 0
        self.math_score = 0
        self.math_mistakes = 0
        self.math_start_time = time.time()
        self.math_feedback_msg = ""
        self.math_feedback_timer = 0
        self.math_game_complete = False
        self.math_selected_choice = None
        self.math_selection_timer = 0
        
        # Add back button for math quiz
        button_width = 200
        button_height = 60
        self.math_back_button = {
            'position': (self.width - button_width - 20, 20),
            'size': (button_width, button_height),
            'is_hovered': False
        }


    def init_math_game(self):
        """Initialize math quiz game."""
        self.math_questions = [
            {
                "question": "What is 5 + 3?",
                "choices": ["6", "8", "9", "7"],
                "correct": 2  # Index of correct answer (8)
            },
            {
                "question": "What is 12 - 4?",
                "choices": ["6", "7", "8", "9"],
                "correct": 3  # Index of correct answer (8)
            },
            {
                "question": "What is 6 × 2?",
                "choices": ["10", "11", "12", "14"],
                "correct": 3  # Index of correct answer (12)
            }
        ]
        
        self.math_current_question = 0
        self.math_score = 0
        self.math_mistakes = 0
        self.math_start_time = time.time()
        self.math_feedback_msg = ""
        self.math_feedback_timer = 0
        self.math_game_complete = False
        self.math_selected_choice = None
        self.math_selection_timer = 0
        
        # Add back button for math quiz
        button_width = 200
        button_height = 60
        self.math_back_button = {
            'position': (self.width - button_width - 20, 20),
            'size': (button_width, button_height),
            'is_hovered': False
        }


    def create_word_cards(self):
        """Create and position word and picture cards for Game 1."""
        # Word cards on the RIGHT side
        word_spacing = 140
        word_start_y = 80
        word_x = self.width - 220
        
        self.word_cards = []
        for i, (word, image_path) in enumerate(self.word_picture_pairs):
            position = (word_x, word_start_y + i * word_spacing)
            word_card = WordCard(word, position, size=(200, 90), card_id=i)
            self.word_cards.append(word_card)
        
        # Picture cards on the LEFT side (randomized)
        picture_pairs = list(self.word_picture_pairs)
        random.shuffle(picture_pairs)
        
        picture_spacing = 140
        picture_start_y = 80
        picture_x = 20
        
        self.picture_cards = []
        for i, (word, image_path) in enumerate(picture_pairs):
            position = (picture_x, picture_start_y + i * picture_spacing)
            picture_card = PictureCard(word, image_path, position, 
                                      size=(180, 120), card_id=i)
            self.picture_cards.append(picture_card)
    
    def create_color_cards(self):
        """Create and position color cards for Game 2."""
        # Color word cards on the RIGHT side
        word_spacing = 140
        word_start_y = 80
        word_x = self.width - 220
        
        self.color_word_cards = []
        for i, (color_name, color_bgr) in enumerate(self.color_pairs):
            position = (word_x, word_start_y + i * word_spacing)
            word_card = WordCard(color_name, position, size=(200, 90), card_id=i)
            word_card.color_value = color_bgr  # Store color for reference
            self.color_word_cards.append(word_card)
        
        # Color circles on the LEFT side (randomized)
        color_pairs_shuffled = list(self.color_pairs)
        random.shuffle(color_pairs_shuffled)
        
        circle_spacing = 140
        circle_start_y = 100
        circle_x = 100
        
        self.color_circle_cards = []
        for i, (color_name, color_bgr) in enumerate(color_pairs_shuffled):
            card = {
                'color_name': color_name,
                'color_bgr': color_bgr,
                'position': (circle_x, circle_start_y + i * circle_spacing),
                'size': (150, 100),
                'is_matched': False,
                'matched_word_id': None,
                'card_id': i
            }
            self.color_circle_cards.append(card)    
    def init_shape_game(self):
        """Initialize Game 3: Shape Matching."""
        # Shape pairs (name, shape_type)
        self.shape_pairs = [
            ("TRIANGLE", "triangle"),
            ("SQUARE", "square"),
            ("RECTANGLE", "rectangle"),
            ("HEXAGON", "hexagon"),
            ("CIRCLE", "circle")
        ]
        
        # Game 3 state
        self.shape_word_cards = []
        self.shape_visual_cards = []
        self.shape_game_score = 0
        self.shape_game_start_time = None
        self.shape_game_matches = 0
        self.shape_game_total_matches = len(self.shape_pairs)
        self.shape_game_incorrect_attempts = 0
        self.shape_game_feedback_message = None
        self.shape_game_feedback_start_time = None
        self.shape_game_dragging_card = None
        
        # Game 3 reset button
        self.shape_game_reset_button = {
            'position': (self.width // 2 - 100, self.height - 80),
            'size': (200, 60),
            'is_hovered': False
        }
        
        # Create Game 3 cards
        self.create_shape_cards()

    
    def create_shape_cards(self):
        """Create and position shape cards for Game 3."""
        # Shape word cards on the RIGHT side
        word_spacing = 110
        word_start_y = 50
        word_x = self.width - 220
        
        self.shape_word_cards = []
        for i, (shape_name, shape_type) in enumerate(self.shape_pairs):
            position = (word_x, word_start_y + i * word_spacing)
            word_card = WordCard(shape_name, position, size=(200, 80), card_id=i)
            word_card.shape_type = shape_type
            self.shape_word_cards.append(word_card)
        
        # Shape visuals on the LEFT side (randomized)
        shape_pairs_shuffled = list(self.shape_pairs)
        random.shuffle(shape_pairs_shuffled)
        
        shape_spacing = 110
        shape_start_y = 60
        shape_x = 100
        
        self.shape_visual_cards = []
        for i, (shape_name, shape_type) in enumerate(shape_pairs_shuffled):
            card = {
                'shape_name': shape_name,
                'shape_type': shape_type,
                'position': (shape_x, shape_start_y + i * shape_spacing),
                'size': (140, 90),
                'is_matched': False,
                'matched_word_id': None,
                'card_id': i
            }
            self.shape_visual_cards.append(card)
    
    def init_shape_game(self):
        """Initialize Game 3: Shape Matching."""
        # Shape pairs (name, shape_type)
        self.shape_pairs = [
            ("TRIANGLE", "triangle"),
            ("SQUARE", "square"),
            ("RECTANGLE", "rectangle"),
            ("HEXAGON", "hexagon"),
            ("CIRCLE", "circle")
        ]
        
        # Game 3 state
        self.shape_word_cards = []
        self.shape_visual_cards = []
        self.shape_game_score = 0
        self.shape_game_start_time = None
        self.shape_game_matches = 0
        self.shape_game_total_matches = len(self.shape_pairs)
        self.shape_game_incorrect_attempts = 0
        self.shape_game_feedback_message = None
        self.shape_game_feedback_start_time = None
        self.shape_game_dragging_card = None
        
        # Game 3 reset button
        self.shape_game_reset_button = {
            'position': (self.width // 2 - 100, self.height - 80),
            'size': (200, 60),
            'is_hovered': False
        }
        
        # Create Game 3 cards
        self.create_shape_cards()

    
    def create_shape_cards(self):
        """Create and position shape cards for Game 3."""
        # Shape word cards on the RIGHT side
        word_spacing = 110
        word_start_y = 50
        word_x = self.width - 220
        
        self.shape_word_cards = []
        for i, (shape_name, shape_type) in enumerate(self.shape_pairs):
            position = (word_x, word_start_y + i * word_spacing)
            word_card = WordCard(shape_name, position, size=(200, 80), card_id=i)
            word_card.shape_type = shape_type
            self.shape_word_cards.append(word_card)
        
        # Shape visuals on the LEFT side (randomized)
        shape_pairs_shuffled = list(self.shape_pairs)
        random.shuffle(shape_pairs_shuffled)
        
        shape_spacing = 110
        shape_start_y = 60
        shape_x = 100
        
        self.shape_visual_cards = []
        for i, (shape_name, shape_type) in enumerate(shape_pairs_shuffled):
            card = {
                'shape_name': shape_name,
                'shape_type': shape_type,
                'position': (shape_x, shape_start_y + i * shape_spacing),
                'size': (140, 90),
                'is_matched': False,
                'matched_word_id': None,
                'card_id': i
            }
            self.shape_visual_cards.append(card)

    

    
    def init_math_quiz(self):
        """Initialize Math Quiz game with 3 questions."""
        self.math_questions = [
            {
                'question': '5 + 3 = ?',
                'options': ['6', '7', '8', '9'],
                'correct': 3,  # option 3 = 8
                'answered': False,
                'user_answer': None
            },
            {
                'question': '12 - 4 = ?',
                'options': ['6', '7', '8', '9'],
                'correct': 3,  # option 3 = 8
                'answered': False,
                'user_answer': None
            },
            {
                'question': '3 × 4 = ?',
                'options': ['9', '10', '11', '12'],
                'correct': 4,  # option 4 = 12
                'answered': False,
                'user_answer': None
            }
        ]
        self.math_current_question = 0
        self.math_score = 0
        self.math_feedback_msg = None
        self.math_feedback_timer = 0
        self.math_selected_choice = 0
        self.math_mistakes = 0
        self.math_game_complete = False
        self.math_start_time = time.time()
        
        # Back button
        button_width = 150
        button_height = 50
        self.math_back_button = {
            'position': (self.width - button_width - 20, 20),
            'size': (button_width, button_height),
            'is_hovered': False
        }


    def init_balloon_game(self):
        """Initialize Game 5: Balloon Hunt."""
        import random
        import time
        
        # Game 5 state
        self.balloons = []
        self.balloon_game_score = 0
        self.balloon_game_start_time = None
        self.balloon_game_popped = 0
        self.balloon_spawn_timer = 0
        self.balloon_spawn_interval = 1.5  # seconds between spawns
        
        # Balloon colors (BGR format)
        self.balloon_colors = [
            (0, 0, 255),    # Red
            (255, 0, 0),    # Blue
            (0, 255, 0),    # Green
            (0, 255, 255),  # Yellow
            (255, 0, 255),  # Magenta
            (128, 0, 128),  # Purple
            (0, 165, 255),  # Orange
        ]
        
        # Game 5 back button
        self.balloon_game_back_button = {
            'position': (20, 20),
            'size': (120, 50),
            'is_hovered': False
        }
        
        # Spawn initial balloons
        for _ in range(3):
            self.spawn_balloon()
    
    def spawn_balloon(self):
        """Spawn a new balloon at random position."""
        import random
        balloon = {
            'x': random.randint(50, self.width - 50),
            'y': self.height + 50,  # Start below screen
            'radius': random.randint(30, 50),
            'color': random.choice(self.balloon_colors),
            'speed': random.uniform(1.5, 3.5),  # Float speed
            'sway_offset': random.uniform(0, 6.28),  # Random phase for sway
            'sway_amplitude': random.randint(20, 40),
            'popped': False
        }
        self.balloons.append(balloon)
    
    def update_balloons(self):
        """Update balloon positions and remove off-screen balloons."""
        import time
        import math
        
        current_time = time.time()
        
        # Spawn new balloons periodically
        if current_time - self.balloon_spawn_timer > self.balloon_spawn_interval:
            self.spawn_balloon()
            self.balloon_spawn_timer = current_time
        
        # Update balloon positions
        for balloon in self.balloons[:]:
            if not balloon['popped']:
                # Float upward
                balloon['y'] -= balloon['speed']
                
                # Add horizontal sway
                sway_time = current_time + balloon['sway_offset']
                balloon['x'] += math.sin(sway_time) * 0.5
                
                # Remove if off screen
                if balloon['y'] < -100:
                    self.balloons.remove(balloon)

    def handle_menu_input(self, hands_data):
        """Handle hand input in menu state."""
        if not hands_data:
            # Reset all hover states
            for button in self.menu_buttons:
                button['is_hovered'] = False
            return
        
        # Use right hand for menu selection
        for hand_data in hands_data:
            if not hand_data['is_pinching']:
                continue
            
            pinch_x, pinch_y = hand_data['pinch_position']
            
            # Check button clicks
            for button in self.menu_buttons:
                x, y = button['position']
                w, h = button['size']
                
                # Check hover
                if is_point_in_rect((pinch_x, pinch_y), (x, y, w, h)):
                    button['is_hovered'] = True
                    
                    # Switch to game on pinch
                    if button['game'] == 'game1':
                        self.current_state = "game1"
                        self.word_game_start_time = time.time()
                    elif button['game'] == 'game2':
                        self.current_state = "game2"
                        self.color_game_start_time = time.time()
                    elif button['game'] == 'game3':
                        self.current_state = "game3"
                        self.shape_game_start_time = time.time()
                    elif button['game'] == 'game4':
                        self.current_state = "game4"
                        self.init_math_quiz()
                    elif button['game'] == 'game5':
                        self.current_state = "game5"
                        self.balloon_game_start_time = None
                    break
                else:
                    button['is_hovered'] = False
    
    def handle_word_game_input(self, hands_data):
        """Handle input for word matching game."""
        # Check back button first
        for hand_data in hands_data:
            if hand_data['is_pinching']:
                px, py = hand_data['pinch_position']
                button = self.word_game_reset_button
                bx, by = button['position']
                bw, bh = button['size']
                if bx <= px <= bx + bw and by <= py <= by + bh:
                    self.current_state = "menu"
                    self.init_word_game()
                    return
        
        if not hands_data:
            if self.word_game_dragging_card:
                self.word_game_dragging_card.reset_position()
                self.word_game_dragging_card = None
            return
        
        # Get pinching hand data
        pinching_hands = [h for h in hands_data if h['is_pinching']]
        if not pinching_hands:
            if self.word_game_dragging_card:
                self.word_game_dragging_card.reset_position()
                self.word_game_dragging_card = None
            return
        
        hand = pinching_hands[0]
        pinch_x, pinch_y = hand['pinch_position']
        
        # Start dragging
        if not self.word_game_dragging_card:
            for card in self.word_cards:
                if card.contains_point((pinch_x, pinch_y)):
                    self.word_game_dragging_card = card
                    card.start_drag((pinch_x, pinch_y))
                    break
        
        # Continue dragging
        if self.word_game_dragging_card:
            self.word_game_dragging_card.update_drag((pinch_x, pinch_y))
            
            # Check for matches with pictures
            for picture in self.picture_cards:
                # Create tuples for collision check
                card_rect = (self.word_game_dragging_card.position[0], self.word_game_dragging_card.position[1], 
                           self.word_game_dragging_card.size[0], self.word_game_dragging_card.size[1])
                picture_rect = (picture.position[0], picture.position[1], picture.size[0], picture.size[1])
                if check_collision(card_rect, picture_rect):
                    if self.word_game_dragging_card.word == picture.word:
                        self.word_game_matches += 1
                        self.word_game_feedback_message = {'text': 'CORRECT! +10 Points', 'is_correct': True}
                        self.word_game_feedback_start_time = time.time()
                        self.word_cards.remove(self.word_game_dragging_card)
                        self.picture_cards.remove(picture)
                        self.word_game_dragging_card = None
                        break
                    else:
                        self.word_game_incorrect_attempts += 1
                        self.word_game_feedback_message = {'text': 'WRONG! Try Again', 'is_correct': False}
                        self.word_game_feedback_start_time = time.time()
                        self.word_game_dragging_card.reset_position()
                        self.word_game_dragging_card = None
                        break


    def handle_color_game_input(self, hands_data):
        """Handle input for color matching game."""
        # Check back button first
        for hand_data in hands_data:
            if hand_data['is_pinching']:
                px, py = hand_data['pinch_position']
                button = self.color_game_reset_button
                bx, by = button['position']
                bw, bh = button['size']
                if bx <= px <= bx + bw and by <= py <= by + bh:
                    self.current_state = "menu"
                    self.init_color_game()
                    return
        
        if not hands_data:
            if self.color_game_dragging_card:
                self.color_game_dragging_card.reset_position()
                self.color_game_dragging_card = None
            return
        
        # Get pinching hand data
        pinching_hands = [h for h in hands_data if h['is_pinching']]
        if not pinching_hands:
            if self.color_game_dragging_card:
                self.color_game_dragging_card.reset_position()
                self.color_game_dragging_card = None
            return
        
        hand = pinching_hands[0]
        pinch_x, pinch_y = hand['pinch_position']
        
        # Start dragging
        if not self.color_game_dragging_card:
            for card in self.color_word_cards:
                if card.contains_point((pinch_x, pinch_y)):
                    self.color_game_dragging_card = card
                    card.start_drag((pinch_x, pinch_y))
                    break
        
        # Continue dragging
        if self.color_game_dragging_card:
            self.color_game_dragging_card.update_drag((pinch_x, pinch_y))
            
            # Check for matches with color circles
            for circle in self.color_circle_cards:
                cx, cy = circle['position']
                card_cx = self.color_game_dragging_card.position[0] + self.color_game_dragging_card.size[0] // 2
                card_cy = self.color_game_dragging_card.position[1] + self.color_game_dragging_card.size[1] // 2
                distance = calculate_distance((card_cx, card_cy), (cx, cy))
                
                if distance < 100:
                    if self.color_game_dragging_card.word == circle['color_name']:
                        self.color_game_matches += 1
                        self.color_game_feedback_message = {'text': 'CORRECT! +10 Points', 'is_correct': True}
                        self.color_game_feedback_start_time = time.time()
                        self.color_word_cards.remove(self.color_game_dragging_card)
                        self.color_circle_cards.remove(circle)
                        self.color_game_dragging_card = None
                        break
                    else:
                        self.color_game_incorrect_attempts += 1
                        self.color_game_feedback_message = {'text': 'WRONG! Try Again', 'is_correct': False}
                        self.color_game_feedback_start_time = time.time()
                        self.color_game_dragging_card.reset_position()
                        self.color_game_dragging_card = None
                        break


    def handle_shape_game_input(self, hands_data):
        """Handle input for shape matching game."""
        # Check back button first
        for hand_data in hands_data:
            if hand_data['is_pinching']:
                px, py = hand_data['pinch_position']
                button = self.shape_game_reset_button
                bx, by = button['position']
                bw, bh = button['size']
                if bx <= px <= bx + bw and by <= py <= by + bh:
                    self.current_state = "menu"
                    self.init_shape_game()
                    return
        
        if not hands_data:
            if self.shape_game_dragging_card:
                self.shape_game_dragging_card.reset_position()
                self.shape_game_dragging_card = None
            return
        
        # Get pinching hand data
        pinching_hands = [h for h in hands_data if h['is_pinching']]
        if not pinching_hands:
            if self.shape_game_dragging_card:
                self.shape_game_dragging_card.reset_position()
                self.shape_game_dragging_card = None
            return
        
        hand = pinching_hands[0]
        pinch_x, pinch_y = hand['pinch_position']
        
        # Start dragging
        if not self.shape_game_dragging_card:
            for card in self.shape_word_cards:
                if card.contains_point((pinch_x, pinch_y)):
                    self.shape_game_dragging_card = card
                    card.start_drag((pinch_x, pinch_y))
                    break
        
        # Continue dragging
        if self.shape_game_dragging_card:
            self.shape_game_dragging_card.update_drag((pinch_x, pinch_y))
            
            # Check for matches with shapes
            for shape in self.shape_visual_cards:
                sx, sy = shape['position']
                sw, sh = shape['size']
                card_cx = self.shape_game_dragging_card.position[0] + self.shape_game_dragging_card.size[0] // 2
                card_cy = self.shape_game_dragging_card.position[1] + self.shape_game_dragging_card.size[1] // 2
                
                if sx <= card_cx <= sx + sw and sy <= card_cy <= sy + sh:
                    if self.shape_game_dragging_card.word == shape['shape_name']:
                        self.shape_game_matches += 1
                        self.shape_game_feedback_message = {'text': 'CORRECT! +10 Points', 'is_correct': True}
                        self.shape_game_feedback_start_time = time.time()
                        self.shape_word_cards.remove(self.shape_game_dragging_card)
                        self.shape_visual_cards.remove(shape)
                        self.shape_game_dragging_card = None
                        break
                    else:
                        self.shape_game_incorrect_attempts += 1
                        self.shape_game_feedback_message = {'text': 'WRONG! Try Again', 'is_correct': False}
                        self.shape_game_feedback_start_time = time.time()
                        self.shape_game_dragging_card.reset_position()
                        self.shape_game_dragging_card = None
                        break


    def check_word_game_reset_button(self, x, y):
        """Check if reset button is clicked in Game 1."""
        btn_x, btn_y = self.word_game_reset_button['position']
        btn_w, btn_h = self.word_game_reset_button['size']
        
        if is_point_in_rect((x, y), (btn_x, btn_y, btn_w, btn_h)):
            self.word_game_reset_button['is_hovered'] = True
            # Check if all cards matched (game complete)
            if self.word_game_matches >= self.word_game_total_matches:
                # Return to menu
                self.current_state = "menu"
                # Reset game state
                self.word_game_score = 0
                self.word_game_matches = 0
                self.word_game_incorrect_attempts = 0
                self.create_word_cards()
                return True
        else:
            self.word_game_reset_button['is_hovered'] = False
        
        return False
    
    def check_color_game_reset_button(self, x, y):
        """Check if reset button is clicked in Game 2."""
        btn_x, btn_y = self.color_game_reset_button['position']
        btn_w, btn_h = self.color_game_reset_button['size']
        
        if is_point_in_rect((x, y), (btn_x, btn_y, btn_w, btn_h)):
            self.color_game_reset_button['is_hovered'] = True
            # Check if all cards matched (game complete)
            if self.color_game_matches >= self.color_game_total_matches:
                # Return to menu
                self.current_state = "menu"
                # Reset game state
                self.color_game_score = 0
                self.color_game_matches = 0
                self.color_game_incorrect_attempts = 0
                self.create_color_cards()
                return True
        else:
            self.color_game_reset_button['is_hovered'] = False
        
        return False
    
    def check_word_match(self, word_card):
        """Check if word card matches any picture card."""
        for picture_card in self.picture_cards:
            if picture_card.is_matched:
                continue
            
            if check_collision(word_card.get_rect(), picture_card.get_rect()):
                if word_card.word.lower() == picture_card.word.lower():
                    # Correct match!
                    self.make_word_match(word_card, picture_card)
                    self.word_game_score += 10
                    self.word_game_matches += 1
                    self.show_word_feedback("CORRECT! +10", True)
                    return
                else:
                    # Wrong match
                    self.word_game_incorrect_attempts += 1
                    self.show_word_feedback("WRONG! Try Again", False)
                    word_card.reset_position()
                    return
        
        # No collision - return to original position
        word_card.reset_position()
    
    def check_color_match(self, word_card):
        """Check if color word card matches any color circle card."""
        for circle_card in self.color_circle_cards:
            if circle_card['is_matched']:
                continue
            
            x, y = circle_card['position']
            w, h = circle_card['size']
            circle_rect = (x, y, w, h)
            
            if check_collision(word_card.get_rect(), circle_rect):
                if word_card.word == circle_card['color_name']:
                    # Correct match!
                    self.make_color_match(word_card, circle_card)
                    self.color_game_score += 10
                    self.color_game_matches += 1
                    self.show_color_feedback("CORRECT! +10", True)
                    return
                else:
                    # Wrong match
                    self.color_game_incorrect_attempts += 1
                    self.show_color_feedback("WRONG! Try Again", False)
                    word_card.reset_position()
                    return
        
        # No collision - return to original position
        word_card.reset_position()
    
    def make_word_match(self, word_card, picture_card):
        """Snap word card to picture card center."""
        # Calculate exact center position
        pic_center_x = picture_card.position[0] + picture_card.size[0] // 2
        pic_center_y = picture_card.position[1] + picture_card.size[1] // 2
        
        # Position word card at center
        new_x = pic_center_x - word_card.size[0] // 2
        new_y = pic_center_y - word_card.size[1] // 2
        
        word_card.position = (new_x, new_y)
        word_card.is_matched = True
        picture_card.is_matched = True
    
    def make_color_match(self, word_card, circle_card):
        """Snap word card to color circle center."""
        # Calculate exact center position
        circle_center_x = circle_card['position'][0] + circle_card['size'][0] // 2
        circle_center_y = circle_card['position'][1] + circle_card['size'][1] // 2
        
        # Position word card at center
        new_x = circle_center_x - word_card.size[0] // 2
        new_y = circle_center_y - word_card.size[1] // 2
        
        word_card.position = (new_x, new_y)
        word_card.is_matched = True
        circle_card['is_matched'] = True
        circle_card['matched_word_id'] = word_card.card_id
    
    def check_shape_match(self, word_card):
        """Check if shape word card matches any shape visual card."""
        for shape_card in self.shape_visual_cards:
            if shape_card['is_matched']:
                continue
            
            x, y = shape_card['position']
            w, h = shape_card['size']
            shape_rect = (x, y, w, h)
            
            if check_collision(word_card.get_rect(), shape_rect):
                if word_card.word == shape_card['shape_name']:
                    # Correct match!
                    self.make_shape_match(word_card, shape_card)
                    self.shape_game_score += 10
                    self.shape_game_matches += 1
                    self.show_shape_feedback("CORRECT! +10", True)
                    return
                else:
                    # Wrong match
                    self.shape_game_incorrect_attempts += 1
                    self.show_shape_feedback("WRONG! Try Again", False)
                    word_card.reset_position()
                    return
        
        # No collision - return to original position
        word_card.reset_position()
    
    def make_shape_match(self, word_card, shape_card):
        """Snap word card to shape card center."""
        # Calculate exact center position
        shape_center_x = shape_card['position'][0] + shape_card['size'][0] // 2
        shape_center_y = shape_card['position'][1] + shape_card['size'][1] // 2
        
        # Position word card at center
        new_x = shape_center_x - word_card.size[0] // 2
        new_y = shape_center_y - word_card.size[1] // 2
        
        word_card.position = (new_x, new_y)
        word_card.is_matched = True
        shape_card['is_matched'] = True
        shape_card['matched_word_id'] = word_card.card_id
    
    def show_shape_feedback(self, message, is_correct):
        """Show feedback message for Game 3."""
        self.shape_game_feedback_message = {
            'text': message,
            'is_correct': is_correct
        }
        self.shape_game_feedback_start_time = time.time()

    
    def show_word_feedback(self, message, is_correct):
        """Show feedback message for Game 1."""
        self.word_game_feedback_message = {
            'text': message,
            'is_correct': is_correct
        }
        self.word_game_feedback_start_time = time.time()
    
    def show_color_feedback(self, message, is_correct):
        """Show feedback message for Game 2."""
        self.color_game_feedback_message = {
            'text': message,
            'is_correct': is_correct
        }
        self.color_game_feedback_start_time = time.time()
    

    
    def handle_math_game_input(self, hands_data):
        """Handle input for math quiz game."""
        # Check back button first
        for hand_data in hands_data:
            if hand_data['is_pinching']:
                px, py = hand_data['pinch_position']
                button = self.math_back_button
                bx, by = button['position']
                bw, bh = button['size']
                if bx <= px <= bx + bw and by <= py <= by + bh:
                    self.current_state = "menu"
                    self.init_math_quiz()
                    return
        
        if self.math_game_complete:
            return
        
        # Detect gesture choices
        if not hands_data:
            return
        
        # Get current question
        current_q = self.math_questions[self.math_current_question]
        if current_q.get('answered'):
            return
        
        # Define detection zone (center square 350x350)
        frame_h, frame_w = 720, 1280
        detect_size = 350
        detect_x1 = (frame_w - detect_size) // 2
        detect_y1 = (frame_h - detect_size) // 2
        detect_x2 = detect_x1 + detect_size
        detect_y2 = detect_y1 + detect_size
        
        # Check each hand for gestures ONLY if hand is in detection zone
        for hand_data in hands_data:
            # Get hand center position (wrist or palm center)
            if not hand_data.get('landmarks'):
                continue
            
            # Use wrist position (landmark 0) to check if hand is in zone
            wrist = hand_data['landmarks'][0]
            # landmarks are already tuples (x, y, z)
            hand_x, hand_y = int(wrist[0] * frame_w), int(wrist[1] * frame_h)
            
            # Check if hand is inside detection zone
            if not (detect_x1 <= hand_x <= detect_x2 and detect_y1 <= hand_y <= detect_y2):
                continue  # Hand outside detection zone
            
            # Now detect gesture inside the zone
            gesture_choice = self.hand_tracker.detect_choice_gesture(hand_data)
            
            if gesture_choice:
                # User made a gesture - only process if not already selected
                if self.math_selected_choice == 0:
                    print(f"Gesture detected: {gesture_choice}, Correct answer: {current_q['correct']}")
                    
                    # Set selection immediately for visual feedback
                    self.math_selected_choice = gesture_choice
                    self.math_feedback_timer = time.time()
                    
                    # Check if correct
                    if gesture_choice == current_q['correct']:
                        # Correct answer
                        self.math_score += 10
                        self.math_feedback_msg = "CORRECT! +10 Points"
                        current_q['answered'] = True
                        current_q['user_answer'] = gesture_choice
                        print(f"Correct! Score: {self.math_score}")
                        
                        # Move to next question after a delay
                        import threading
                        def next_question():
                            time.sleep(2.0)  # Wait 2 seconds to show feedback
                            if self.math_current_question < len(self.math_questions) - 1:
                                self.math_current_question += 1
                                self.math_selected_choice = 0
                                self.math_feedback_msg = ""
                            else:
                                # Game complete
                                self.math_game_complete = True
                        
                        threading.Thread(target=next_question, daemon=True).start()
                    else:
                        # Wrong answer
                        self.math_mistakes += 1
                        self.math_feedback_msg = "WRONG! Try Again"
                        current_q['answered'] = False
                        print(f"Wrong! Mistakes: {self.math_mistakes}")
                        
                        # Reset after showing feedback
                        import threading
                        def reset_choice():
                            time.sleep(2.0)  # Show feedback for 2 seconds
                            self.math_selected_choice = 0
                            self.math_feedback_msg = ""
                        
                        threading.Thread(target=reset_choice, daemon=True).start()
                    
                    break



    def draw_menu(self, frame):
        """Draw modern menu screen with gradient background."""
        # Create gradient background
        for y in range(self.height):
            alpha = y / self.height
            # Dark blue to purple gradient
            color = (
                int(25 + (35 - 25) * alpha),   # B
                int(20 + (25 - 20) * alpha),   # G
                int(35 + (45 - 35) * alpha)    # R
            )
            cv2.line(frame, (0, y), (self.width, y), color, 1)
        
        # Add subtle overlay for depth
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), 
                     (15, 15, 20), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        # Modern title with glow effect
        title = "AI-Assisted Learning for Children with Hand Motor Disabilities"
        title_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 1.08, 3)[0]
        title_x = (self.width - title_size[0]) // 2
        title_y = 80
        
        # Title glow
        for offset in range(8, 0, -2):
            alpha = 0.15
            glow_color = (int(100 * alpha), int(180 * alpha), int(255 * alpha))
            cv2.putText(frame, title, (title_x, title_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.17, glow_color, offset)
        
        # Main title
        cv2.putText(frame, title, (title_x, title_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.17, (255, 255, 255), 3)
        
        # Modern subtitle
        subtitle = "Use hand gestures to play"
        subtitle_size = cv2.getTextSize(subtitle, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        subtitle_x = (self.width - subtitle_size[0]) // 2
        cv2.putText(frame, subtitle, (subtitle_x, 140), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (180, 200, 220), 2)
        
        # Draw buttons
        for button in self.menu_buttons:
            self.draw_menu_button(frame, button)
    
    def draw_menu_button(self, frame, button):
        """Draw a 3D styled menu button with depth and lighting effects."""
        x, y = button['position']
        w, h = button['size']
        corner_radius = 15
        
        # Determine colors based on hover state
        if button['is_hovered']:
            bg_color = button['hover_color']
            shadow_offset = 3
            shadow_alpha = 0.5
            scale = 1.03
            depth = 8
        else:
            bg_color = button['color']
            shadow_offset = 6
            shadow_alpha = 0.4
            scale = 1.0
            depth = 12
        
        # Apply scale for hover effect
        scaled_w = int(w * scale)
        scaled_h = int(h * scale)
        scaled_x = x - (scaled_w - w) // 2
        scaled_y = y - (scaled_h - h) // 2
        
        # Draw multi-layer shadow for 3D depth
        shadow_overlay = frame.copy()
        for i in range(5):
            offset = shadow_offset + i * 3
            alpha_layer = shadow_alpha * (1 - i * 0.15)
            self._draw_rounded_rect(shadow_overlay, 
                                   (scaled_x + offset, scaled_y + offset),
                                   (scaled_w, scaled_h),
                                   corner_radius, (0, 0, 0), -1)
        cv2.addWeighted(shadow_overlay, 0.6, frame, 0.4, 0, frame)
        
        # Draw 3D base layer (darker, shifted down-right)
        base_color = tuple(max(0, int(c * 0.5)) for c in bg_color)
        for i in range(depth):
            offset_factor = (depth - i) / depth
            base_offset_x = int(offset_factor * 3)
            base_offset_y = int(offset_factor * 3)
            layer_color = tuple(int(base_color[j] + (bg_color[j] - base_color[j]) * (i / depth)) for j in range(3))
            self._draw_rounded_rect(frame, 
                                   (scaled_x + base_offset_x, scaled_y + base_offset_y),
                                   (scaled_w, scaled_h),
                                   corner_radius, layer_color, -1)
        
        # Draw main button surface
        self._draw_rounded_rect(frame, (scaled_x, scaled_y), 
                               (scaled_w, scaled_h),
                               corner_radius, bg_color, -1)
        
        # Draw 3D lighting gradient (top-to-bottom)
        gradient_overlay = frame.copy()
        for i in range(scaled_h):
            alpha = i / scaled_h
            # Top lighter (highlight), bottom darker (shadow)
            if alpha < 0.5:
                # Top half - add highlight
                brightness = 1.0 + (0.5 - alpha) * 0.3
            else:
                # Bottom half - add shadow
                brightness = 1.0 - (alpha - 0.5) * 0.4
            
            overlay_color = tuple(min(255, int(c * brightness)) for c in bg_color)
            cv2.line(gradient_overlay, 
                    (scaled_x + corner_radius, scaled_y + i),
                    (scaled_x + scaled_w - corner_radius, scaled_y + i),
                    overlay_color, 1)
        cv2.addWeighted(gradient_overlay, 0.5, frame, 0.5, 0, frame)
        
        # Draw top highlight for 3D effect
        highlight_overlay = frame.copy()
        highlight_height = int(scaled_h * 0.35)
        for i in range(highlight_height):
            alpha = 1.0 - (i / highlight_height)
            highlight_alpha = alpha * 0.25
            highlight_color = (255, 255, 255)
            for j in range(3):
                cv2.line(highlight_overlay,
                        (scaled_x + corner_radius, scaled_y + i + 2),
                        (scaled_x + scaled_w - corner_radius, scaled_y + i + 2),
                        highlight_color, 1)
        cv2.addWeighted(highlight_overlay, 0.15, frame, 0.85, 0, frame)
        
        # Draw inner shadow at bottom for depth
        inner_shadow_overlay = frame.copy()
        inner_shadow_height = int(scaled_h * 0.2)
        for i in range(inner_shadow_height):
            alpha = i / inner_shadow_height
            shadow_alpha = alpha * 0.3
            for j in range(3):
                y_pos = scaled_y + scaled_h - inner_shadow_height + i - 2
                cv2.line(inner_shadow_overlay,
                        (scaled_x + corner_radius, y_pos),
                        (scaled_x + scaled_w - corner_radius, y_pos),
                        (0, 0, 0), 1)
        cv2.addWeighted(inner_shadow_overlay, 0.2, frame, 0.8, 0, frame)
        
        # Draw 3D border with gradient
        border_thickness = 3 if button['is_hovered'] else 2
        # Outer bright edge (top-left)
        top_border_color = (255, 255, 255) if button['is_hovered'] else (220, 230, 240)
        self._draw_rounded_rect(frame, (scaled_x - 1, scaled_y - 1),
                               (scaled_w + 2, scaled_h + 2),
                               corner_radius, top_border_color, 1)
        # Main border
        border_color = (200, 210, 230) if button['is_hovered'] else (180, 190, 210)
        self._draw_rounded_rect(frame, (scaled_x, scaled_y),
                               (scaled_w, scaled_h),
                               corner_radius, border_color, border_thickness)
        # Inner dark edge (bottom-right) for depth
        bottom_border_color = tuple(max(0, int(c * 0.7)) for c in bg_color)
        self._draw_rounded_rect(frame, (scaled_x + 1, scaled_y + 1),
                               (scaled_w - 2, scaled_h - 2),
                               corner_radius, bottom_border_color, 1)
        
        # Draw custom icon (left side)
        icon_type = button.get('icon_type', '')
        if icon_type:
            icon_x = scaled_x + 35
            icon_y = scaled_y + scaled_h // 2
            self._draw_game_icon(frame, icon_type, icon_x, icon_y, 30)
        
        # Title (with offset for icon)
        title_offset = 70 if icon_type else 0
        title_size = cv2.getTextSize(button['label'], 
                                     cv2.FONT_HERSHEY_SIMPLEX, 1.1, 3)[0]
        title_x = scaled_x + title_offset + (scaled_w - title_offset - title_size[0]) // 2
        title_y = scaled_y + scaled_h // 2 - 8
        
        # Title shadow for depth
        cv2.putText(frame, button['label'], (title_x + 2, title_y + 2),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 4)
        cv2.putText(frame, button['label'], (title_x, title_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 4)
        
        # Subtitle
        subtitle_size = cv2.getTextSize(button['subtitle'], 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)[0]
        subtitle_x = scaled_x + title_offset + (scaled_w - title_offset - subtitle_size[0]) // 2
        subtitle_y = scaled_y + scaled_h // 2 + 28
        cv2.putText(frame, button['subtitle'], (subtitle_x, subtitle_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.55, (240, 240, 240), 2)
    
    def _draw_game_icon(self, frame, icon_type, x, y, size):
        """Draw a custom icon for each game type."""
        color = (255, 255, 255)
        
        if icon_type == "text":
            # Book/text icon - draw an open book
            cv2.rectangle(frame, (x - size//2, y - size//3), (x + size//2, y + size//3), color, 2)
            cv2.line(frame, (x, y - size//3), (x, y + size//3), color, 2)
            # Add lines representing text
            cv2.line(frame, (x - size//3, y - size//6), (x - size//8, y - size//6), color, 2)
            cv2.line(frame, (x + size//8, y - size//6), (x + size//3, y - size//6), color, 2)
            cv2.line(frame, (x - size//3, y), (x - size//8, y), color, 2)
            cv2.line(frame, (x + size//8, y), (x + size//3, y), color, 2)
            
        elif icon_type == "palette":
            # Color palette icon - circle with color dots
            cv2.circle(frame, (x, y), size//2, color, 2)
            # Small colored dots
            colors = [(0, 0, 255), (255, 0, 0), (0, 255, 0), (0, 255, 255)]
            positions = [(-size//4, -size//4), (size//4, -size//4), (-size//4, size//4), (size//4, size//4)]
            for pos, col in zip(positions, colors):
                cv2.circle(frame, (x + pos[0], y + pos[1]), size//8, col, -1)
                
        elif icon_type == "shapes":
            # Geometric shapes icon - triangle, circle, square
            # Triangle
            pts = np.array([[x - size//3, y + size//4], [x - size//3, y - size//4], [x - size//6, y]], np.int32)
            cv2.polylines(frame, [pts], True, color, 2)
            # Circle
            cv2.circle(frame, (x + size//4, y - size//6), size//6, color, 2)
            # Square
            cv2.rectangle(frame, (x + size//8, y + size//8), (x + size//3 + 5, y + size//3 + 5), color, 2)
            
        elif icon_type == "math":
            # Math symbols icon - plus and equals
            # Plus sign
            cv2.line(frame, (x - size//3, y - size//3), (x - size//6, y - size//3), color, 3)
            cv2.line(frame, (x - size//4, y - size//2 + size//8), (x - size//4, y - size//6), color, 3)
            # Equals sign
            cv2.line(frame, (x, y - size//6), (x + size//3, y - size//6), color, 3)
            cv2.line(frame, (x, y + size//12), (x + size//3, y + size//12), color, 3)
            # Number
            cv2.putText(frame, "123", (x - size//4, y + size//2 + 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
        elif icon_type == "balloon":
            # Balloon icon - oval with string
            cv2.ellipse(frame, (x, y - size//6), (size//3, size//2), 0, 0, 360, color, -1)
            cv2.ellipse(frame, (x, y - size//6), (size//3, size//2), 0, 0, 360, (200, 200, 200), 2)
            # String
            cv2.line(frame, (x, y + size//4), (x + size//8, y + size//2), color, 2)
            # Shine effect
            cv2.circle(frame, (x - size//8, y - size//4), size//10, (255, 255, 255), -1)
    
    def _draw_rounded_rect(self, img, pos, size, radius, color, thickness):
        """Draw a rounded rectangle."""
        x, y = pos
        w, h = size
        
        if thickness == -1:  # Filled
            # Center rectangle
            cv2.rectangle(img, (x + radius, y), (x + w - radius, y + h), color, -1)
            cv2.rectangle(img, (x, y + radius), (x + w, y + h - radius), color, -1)
            # Four corners
            cv2.circle(img, (x + radius, y + radius), radius, color, -1)
            cv2.circle(img, (x + w - radius, y + radius), radius, color, -1)
            cv2.circle(img, (x + radius, y + h - radius), radius, color, -1)
            cv2.circle(img, (x + w - radius, y + h - radius), radius, color, -1)
        else:  # Outline
            # Four lines
            cv2.line(img, (x + radius, y), (x + w - radius, y), color, thickness)
            cv2.line(img, (x + radius, y + h), (x + w - radius, y + h), color, thickness)
            cv2.line(img, (x, y + radius), (x, y + h - radius), color, thickness)
            cv2.line(img, (x + w, y + radius), (x + w, y + h - radius), color, thickness)
            # Four arcs (approximated with circles)
            cv2.ellipse(img, (x + radius, y + radius), (radius, radius), 180, 0, 90, color, thickness)
            cv2.ellipse(img, (x + w - radius, y + radius), (radius, radius), 270, 0, 90, color, thickness)
            cv2.ellipse(img, (x + radius, y + h - radius), (radius, radius), 90, 0, 90, color, thickness)
            cv2.ellipse(img, (x + w - radius, y + h - radius), (radius, radius), 0, 0, 90, color, thickness)
    
    def draw_word_game_ui(self, frame):
        """Draw UI for Game 1."""
        # Draw all picture cards first
        for card in self.picture_cards:
            card.draw(frame)
        
        # Draw word cards
        for card in self.word_cards:
            card.draw(frame)
        
        # Draw score badge
        badge_x = 20
        badge_y = 20
        badge_w = 180
        badge_h = 50
        
        # Shadow
        cv2.rectangle(frame, (badge_x + 4, badge_y + 4), 
                     (badge_x + badge_w + 4, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        
        # Badge background
        cv2.rectangle(frame, (badge_x, badge_y), 
                     (badge_x + badge_w, badge_y + badge_h),
                     (64, 158, 255), -1)
        
        # Score text
        score_text = f"SCORE: {self.word_game_score}"
        cv2.putText(frame, score_text, (badge_x + 20, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Timer badge
        if self.word_game_start_time:
            elapsed = int(time.time() - self.word_game_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            timer_x = badge_x + badge_w + 20
            cv2.rectangle(frame, (timer_x + 4, badge_y + 4),
                         (timer_x + 124, badge_y + badge_h + 4),
                         (0, 0, 0), -1)
            cv2.rectangle(frame, (timer_x, badge_y),
                         (timer_x + 120, badge_y + badge_h),
                         (76, 217, 100), -1)
            
            time_text = f"{minutes:02d}:{seconds:02d}"
            cv2.putText(frame, time_text, (timer_x + 20, badge_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Mistakes badge
        mistakes_x = self.width - 200
        cv2.rectangle(frame, (mistakes_x + 4, badge_y + 4),
                     (mistakes_x + 184, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        cv2.rectangle(frame, (mistakes_x, badge_y),
                     (mistakes_x + 180, badge_y + badge_h),
                     (255, 69, 58), -1)
        
        mistakes_text = f"WRONG: {self.word_game_incorrect_attempts}"
        cv2.putText(frame, mistakes_text, (mistakes_x + 15, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Victory message
        if self.word_game_matches >= self.word_game_total_matches:
            self.draw_victory_message(frame, "GAME 1 COMPLETE!")
    
    def draw_color_game_ui(self, frame):
        """Draw UI for Game 2."""
        # Draw color circles first
        for circle_card in self.color_circle_cards:
            self.draw_color_circle(frame, circle_card)
        
        # Draw word cards
        for card in self.color_word_cards:
            card.draw(frame)
        
        # Draw score badge
        badge_x = 20
        badge_y = 20
        badge_w = 180
        badge_h = 50
        
        # Shadow
        cv2.rectangle(frame, (badge_x + 4, badge_y + 4), 
                     (badge_x + badge_w + 4, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        
        # Badge background
        cv2.rectangle(frame, (badge_x, badge_y), 
                     (badge_x + badge_w, badge_y + badge_h),
                     (255, 100, 180), -1)
        
        # Score text
        score_text = f"SCORE: {self.color_game_score}"
        cv2.putText(frame, score_text, (badge_x + 20, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Timer badge
        if self.color_game_start_time:
            elapsed = int(time.time() - self.color_game_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            timer_x = badge_x + badge_w + 20
            cv2.rectangle(frame, (timer_x + 4, badge_y + 4),
                         (timer_x + 124, badge_y + badge_h + 4),
                         (0, 0, 0), -1)
            cv2.rectangle(frame, (timer_x, badge_y),
                         (timer_x + 120, badge_y + badge_h),
                         (76, 217, 100), -1)
            
            time_text = f"{minutes:02d}:{seconds:02d}"
            cv2.putText(frame, time_text, (timer_x + 20, badge_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Mistakes badge
        mistakes_x = self.width - 200
        cv2.rectangle(frame, (mistakes_x + 4, badge_y + 4),
                     (mistakes_x + 184, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        cv2.rectangle(frame, (mistakes_x, badge_y),
                     (mistakes_x + 180, badge_y + badge_h),
                     (255, 69, 58), -1)
        
        mistakes_text = f"WRONG: {self.color_game_incorrect_attempts}"
        cv2.putText(frame, mistakes_text, (mistakes_x + 15, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Victory message
        if self.color_game_matches >= self.color_game_total_matches:
            self.draw_victory_message(frame, "GAME 2 COMPLETE!")
    
    def draw_color_circle(self, frame, circle_card):
        """Draw a color circle card."""
        x, y = circle_card['position']
        w, h = circle_card['size']
        center_x = x + w // 2
        center_y = y + h // 2
        radius = 40
        
        # Shadow
        cv2.circle(frame, (center_x + 4, center_y + 4), radius + 5, (0, 0, 0), -1)
        
        # Outer border
        if circle_card['is_matched']:
            cv2.circle(frame, (center_x, center_y), radius + 5, (76, 217, 100), 5)
        else:
            cv2.circle(frame, (center_x, center_y), radius + 5, (200, 200, 200), 3)
        
        # Color circle
        cv2.circle(frame, (center_x, center_y), radius, circle_card['color_bgr'], -1)
        
        # Inner highlight
        cv2.circle(frame, (center_x, center_y), radius, (255, 255, 255), 2)
    
    def draw_game_button(self, frame, button, text):
        """Draw reset/back button for games."""
        x, y = button['position']
        w, h = button['size']
        
        # Shadow
        cv2.rectangle(frame, (x + 4, y + 4), (x + w + 4, y + h + 4),
                     (0, 0, 0), -1)
        
        # Button background
        if button['is_hovered']:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (100, 200, 255), -1)
        else:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (70, 70, 70), -1)
        
        # Border
        cv2.rectangle(frame, (x, y), (x + w, y + h), (200, 200, 200), 2)
        
        # Text
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        cv2.putText(frame, text, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    

    
    def draw_shape_visual(self, frame, shape_card):
        """Draw a shape visual card."""
        x, y = shape_card['position']
        w, h = shape_card['size']
        center_x = x + w // 2
        center_y = y + h // 2
        shape_type = shape_card['shape_type']
        
        # Shadow
        cv2.rectangle(frame, (x + 4, y + 4), (x + w + 4, y + h + 4), (0, 0, 0), -1)
        
        # Background
        bg_color = (76, 217, 100) if shape_card['is_matched'] else (245, 245, 245)
        cv2.rectangle(frame, (x, y), (x + w, y + h), bg_color, -1)
        
        # Border
        border_color = (76, 217, 100) if shape_card['is_matched'] else (200, 200, 200)
        cv2.rectangle(frame, (x, y), (x + w, y + h), border_color, 3)
        
        # Draw shape
        shape_color = (50, 150, 200)
        
        if shape_type == "circle":
            cv2.circle(frame, (center_x, center_y), 30, shape_color, -1)
            cv2.circle(frame, (center_x, center_y), 30, (255, 255, 255), 2)
        
        elif shape_type == "square":
            size = 50
            cv2.rectangle(frame, (center_x - size//2, center_y - size//2),
                         (center_x + size//2, center_y + size//2), shape_color, -1)
            cv2.rectangle(frame, (center_x - size//2, center_y - size//2),
                         (center_x + size//2, center_y + size//2), (255, 255, 255), 2)
        
        elif shape_type == "rectangle":
            w_rect, h_rect = 50, 30
            cv2.rectangle(frame, (center_x - w_rect//2, center_y - h_rect//2),
                         (center_x + w_rect//2, center_y + h_rect//2), shape_color, -1)
            cv2.rectangle(frame, (center_x - w_rect//2, center_y - h_rect//2),
                         (center_x + w_rect//2, center_y + h_rect//2), (255, 255, 255), 2)
        
        elif shape_type == "triangle":
            pts = np.array([[center_x, center_y - 30],
                           [center_x - 30, center_y + 25],
                           [center_x + 30, center_y + 25]], np.int32)
            cv2.fillPoly(frame, [pts], shape_color)
            cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
        
        elif shape_type == "hexagon":
            radius = 28
            pts = []
            for i in range(6):
                angle = i * 60 * np.pi / 180
                pt_x = int(center_x + radius * np.cos(angle))
                pt_y = int(center_y + radius * np.sin(angle))
                pts.append([pt_x, pt_y])
            pts = np.array(pts, np.int32)
            cv2.fillPoly(frame, [pts], shape_color)
            cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
    
    def draw_shape_game_ui(self, frame):
        """Draw UI for Game 3."""
        # Draw all shape visual cards first
        for card in self.shape_visual_cards:
            self.draw_shape_visual(frame, card)
        
        # Draw word cards
        for card in self.shape_word_cards:
            card.draw(frame)
        
        # Draw score badge
        badge_x = 20
        badge_y = 20
        badge_w = 180
        badge_h = 50
        
        # Shadow
        cv2.rectangle(frame, (badge_x + 4, badge_y + 4), 
                     (badge_x + badge_w + 4, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        
        # Badge background
        cv2.rectangle(frame, (badge_x, badge_y), 
                     (badge_x + badge_w, badge_y + badge_h),
                     (100, 200, 100), -1)
        
        # Score text
        score_text = f"SCORE: {self.shape_game_score}"
        cv2.putText(frame, score_text, (badge_x + 20, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Timer badge
        if self.shape_game_start_time:
            elapsed = int(time.time() - self.shape_game_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            timer_x = badge_x + badge_w + 20
            cv2.rectangle(frame, (timer_x + 4, badge_y + 4),
                         (timer_x + 124, badge_y + badge_h + 4),
                         (0, 0, 0), -1)
            cv2.rectangle(frame, (timer_x, badge_y),
                         (timer_x + 120, badge_y + badge_h),
                         (76, 217, 100), -1)
            
            time_text = f"{minutes:02d}:{seconds:02d}"
            cv2.putText(frame, time_text, (timer_x + 20, badge_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Mistakes badge
        mistakes_x = self.width - 200
        cv2.rectangle(frame, (mistakes_x + 4, badge_y + 4),
                     (mistakes_x + 184, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        cv2.rectangle(frame, (mistakes_x, badge_y),
                     (mistakes_x + 180, badge_y + badge_h),
                     (255, 69, 58), -1)
        
        mistakes_text = f"WRONG: {self.shape_game_incorrect_attempts}"
        cv2.putText(frame, mistakes_text, (mistakes_x + 15, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Victory message
        if self.shape_game_matches >= self.shape_game_total_matches:
            self.draw_victory_message(frame, "GAME 3 COMPLETE!")


    
    def draw_shape_visual(self, frame, shape_card):
        """Draw a shape visual card."""
        x, y = shape_card['position']
        w, h = shape_card['size']
        center_x = x + w // 2
        center_y = y + h // 2
        shape_type = shape_card['shape_type']
        
        # Shadow
        cv2.rectangle(frame, (x + 4, y + 4), (x + w + 4, y + h + 4), (0, 0, 0), -1)
        
        # Background
        bg_color = (76, 217, 100) if shape_card['is_matched'] else (245, 245, 245)
        cv2.rectangle(frame, (x, y), (x + w, y + h), bg_color, -1)
        
        # Border
        border_color = (76, 217, 100) if shape_card['is_matched'] else (200, 200, 200)
        cv2.rectangle(frame, (x, y), (x + w, y + h), border_color, 3)
        
        # Draw shape
        shape_color = (50, 150, 200)
        
        if shape_type == "circle":
            cv2.circle(frame, (center_x, center_y), 30, shape_color, -1)
            cv2.circle(frame, (center_x, center_y), 30, (255, 255, 255), 2)
        
        elif shape_type == "square":
            size = 50
            cv2.rectangle(frame, (center_x - size//2, center_y - size//2),
                         (center_x + size//2, center_y + size//2), shape_color, -1)
            cv2.rectangle(frame, (center_x - size//2, center_y - size//2),
                         (center_x + size//2, center_y + size//2), (255, 255, 255), 2)
        
        elif shape_type == "rectangle":
            w_rect, h_rect = 50, 30
            cv2.rectangle(frame, (center_x - w_rect//2, center_y - h_rect//2),
                         (center_x + w_rect//2, center_y + h_rect//2), shape_color, -1)
            cv2.rectangle(frame, (center_x - w_rect//2, center_y - h_rect//2),
                         (center_x + w_rect//2, center_y + h_rect//2), (255, 255, 255), 2)
        
        elif shape_type == "triangle":
            pts = np.array([[center_x, center_y - 30],
                           [center_x - 30, center_y + 25],
                           [center_x + 30, center_y + 25]], np.int32)
            cv2.fillPoly(frame, [pts], shape_color)
            cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
        
        elif shape_type == "hexagon":
            radius = 28
            pts = []
            for i in range(6):
                angle = i * 60 * np.pi / 180
                pt_x = int(center_x + radius * np.cos(angle))
                pt_y = int(center_y + radius * np.sin(angle))
                pts.append([pt_x, pt_y])
            pts = np.array(pts, np.int32)
            cv2.fillPoly(frame, [pts], shape_color)
            cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
    
    def draw_shape_game_ui(self, frame):
        """Draw UI for Game 3."""
        # Draw all shape visual cards first
        for card in self.shape_visual_cards:
            self.draw_shape_visual(frame, card)
        
        # Draw word cards
        for card in self.shape_word_cards:
            card.draw(frame)
        
        # Draw score badge
        badge_x = 20
        badge_y = 20
        badge_w = 180
        badge_h = 50
        
        # Shadow
        cv2.rectangle(frame, (badge_x + 4, badge_y + 4), 
                     (badge_x + badge_w + 4, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        
        # Badge background
        cv2.rectangle(frame, (badge_x, badge_y), 
                     (badge_x + badge_w, badge_y + badge_h),
                     (100, 200, 100), -1)
        
        # Score text
        score_text = f"SCORE: {self.shape_game_score}"
        cv2.putText(frame, score_text, (badge_x + 20, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Timer badge
        if self.shape_game_start_time:
            elapsed = int(time.time() - self.shape_game_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            timer_x = badge_x + badge_w + 20
            cv2.rectangle(frame, (timer_x + 4, badge_y + 4),
                         (timer_x + 124, badge_y + badge_h + 4),
                         (0, 0, 0), -1)
            cv2.rectangle(frame, (timer_x, badge_y),
                         (timer_x + 120, badge_y + badge_h),
                         (76, 217, 100), -1)
            
            time_text = f"{minutes:02d}:{seconds:02d}"
            cv2.putText(frame, time_text, (timer_x + 20, badge_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Mistakes badge
        mistakes_x = self.width - 200
        cv2.rectangle(frame, (mistakes_x + 4, badge_y + 4),
                     (mistakes_x + 184, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        cv2.rectangle(frame, (mistakes_x, badge_y),
                     (mistakes_x + 180, badge_y + badge_h),
                     (255, 69, 58), -1)
        
        mistakes_text = f"WRONG: {self.shape_game_incorrect_attempts}"
        cv2.putText(frame, mistakes_text, (mistakes_x + 15, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Victory message
        if self.shape_game_matches >= self.shape_game_total_matches:
            self.draw_victory_message(frame, "GAME 3 COMPLETE!")


    
    def draw_shape_visual(self, frame, shape_card):
        """Draw a shape visual card."""
        x, y = shape_card['position']
        w, h = shape_card['size']
        center_x = x + w // 2
        center_y = y + h // 2
        shape_type = shape_card['shape_type']
        
        # Shadow
        cv2.rectangle(frame, (x + 4, y + 4), (x + w + 4, y + h + 4), (0, 0, 0), -1)
        
        # Background
        bg_color = (76, 217, 100) if shape_card['is_matched'] else (245, 245, 245)
        cv2.rectangle(frame, (x, y), (x + w, y + h), bg_color, -1)
        
        # Border
        border_color = (76, 217, 100) if shape_card['is_matched'] else (200, 200, 200)
        cv2.rectangle(frame, (x, y), (x + w, y + h), border_color, 3)
        
        # Draw shape
        shape_color = (50, 150, 200)
        
        if shape_type == "circle":
            cv2.circle(frame, (center_x, center_y), 30, shape_color, -1)
            cv2.circle(frame, (center_x, center_y), 30, (255, 255, 255), 2)
        
        elif shape_type == "square":
            size = 50
            cv2.rectangle(frame, (center_x - size//2, center_y - size//2),
                         (center_x + size//2, center_y + size//2), shape_color, -1)
            cv2.rectangle(frame, (center_x - size//2, center_y - size//2),
                         (center_x + size//2, center_y + size//2), (255, 255, 255), 2)
        
        elif shape_type == "rectangle":
            w_rect, h_rect = 50, 30
            cv2.rectangle(frame, (center_x - w_rect//2, center_y - h_rect//2),
                         (center_x + w_rect//2, center_y + h_rect//2), shape_color, -1)
            cv2.rectangle(frame, (center_x - w_rect//2, center_y - h_rect//2),
                         (center_x + w_rect//2, center_y + h_rect//2), (255, 255, 255), 2)
        
        elif shape_type == "triangle":
            pts = np.array([[center_x, center_y - 30],
                           [center_x - 30, center_y + 25],
                           [center_x + 30, center_y + 25]], np.int32)
            cv2.fillPoly(frame, [pts], shape_color)
            cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
        
        elif shape_type == "hexagon":
            radius = 28
            pts = []
            for i in range(6):
                angle = i * 60 * np.pi / 180
                pt_x = int(center_x + radius * np.cos(angle))
                pt_y = int(center_y + radius * np.sin(angle))
                pts.append([pt_x, pt_y])
            pts = np.array(pts, np.int32)
            cv2.fillPoly(frame, [pts], shape_color)
            cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
    
    def draw_shape_game_ui(self, frame):
        """Draw UI for Game 3."""
        # Draw all shape visual cards first
        for card in self.shape_visual_cards:
            self.draw_shape_visual(frame, card)
        
        # Draw word cards
        for card in self.shape_word_cards:
            card.draw(frame)
        
        # Badge dimensions
        badge_w = 180
        badge_h = 50
        badge_y = 20
        badge_spacing = 20
        
        # Calculate total width of all three badges
        total_width = badge_w + badge_spacing + 120 + badge_spacing + 180
        start_x = (self.width - total_width) // 2
        
        # Score badge (centered left)
        badge_x = start_x
        
        # Shadow
        cv2.rectangle(frame, (badge_x + 4, badge_y + 4), 
                     (badge_x + badge_w + 4, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        
        # Badge background
        cv2.rectangle(frame, (badge_x, badge_y), 
                     (badge_x + badge_w, badge_y + badge_h),
                     (100, 200, 100), -1)
        
        # Score text
        score_text = f"SCORE: {self.shape_game_score}"
        cv2.putText(frame, score_text, (badge_x + 20, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Timer badge (centered middle)
        if self.shape_game_start_time:
            elapsed = int(time.time() - self.shape_game_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            timer_x = badge_x + badge_w + badge_spacing
            cv2.rectangle(frame, (timer_x + 4, badge_y + 4),
                         (timer_x + 124, badge_y + badge_h + 4),
                         (0, 0, 0), -1)
            cv2.rectangle(frame, (timer_x, badge_y),
                         (timer_x + 120, badge_y + badge_h),
                         (76, 217, 100), -1)
            
            time_text = f"{minutes:02d}:{seconds:02d}"
            cv2.putText(frame, time_text, (timer_x + 20, badge_y + 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Mistakes badge (centered right)
        mistakes_x = badge_x + badge_w + badge_spacing + 120 + badge_spacing
        cv2.rectangle(frame, (mistakes_x + 4, badge_y + 4),
                     (mistakes_x + 184, badge_y + badge_h + 4),
                     (0, 0, 0), -1)
        cv2.rectangle(frame, (mistakes_x, badge_y),
                     (mistakes_x + 180, badge_y + badge_h),
                     (255, 69, 58), -1)
        
        mistakes_text = f"WRONG: {self.shape_game_incorrect_attempts}"
        cv2.putText(frame, mistakes_text, (mistakes_x + 15, badge_y + 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Victory message
        if self.shape_game_matches >= self.shape_game_total_matches:
            self.draw_victory_message(frame, "GAME 3 COMPLETE!")

    def draw_victory_message(self, frame, title):
        """Draw victory overlay."""
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), 
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        
        # Title
        title_size = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 2.5, 4)[0]
        title_x = (self.width - title_size[0]) // 2
        title_y = self.height // 2 - 50
        cv2.putText(frame, title, (title_x, title_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 2.5, (76, 217, 100), 4)
        
        # Instruction
        instruction = "Pinch 'BACK' button"
        inst_size = cv2.getTextSize(instruction, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)[0]
        inst_x = (self.width - inst_size[0]) // 2
        inst_y = self.height // 2 + 30
        cv2.putText(frame, instruction, (inst_x, inst_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    def draw_feedback(self, frame, feedback_message, feedback_start_time):
        """Draw feedback message with fade effect."""
        if not feedback_message:
            return
        
        # Calculate fade (display for 1.5 seconds)
        elapsed = time.time() - feedback_start_time
        if elapsed > 1.5:
            return
        
        # Fade out in last 0.5 seconds
        alpha = 1.0 if elapsed < 1.0 else (1.5 - elapsed) / 0.5
        
        text = feedback_message['text']
        is_correct = feedback_message['is_correct']
        
        # Position at center
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.8, 3)[0]
        text_x = (self.width - text_size[0]) // 2
        text_y = 150
        
        # Background
        padding = 30
        bg_x1 = text_x - padding
        bg_y1 = text_y - text_size[1] - padding
        bg_x2 = text_x + text_size[0] + padding
        bg_y2 = text_y + padding
        
        overlay = frame.copy()
        color = (76, 217, 100) if is_correct else (255, 69, 58)
        cv2.rectangle(overlay, (bg_x1, bg_y1), (bg_x2, bg_y2), color, -1)
        cv2.addWeighted(overlay, alpha * 0.9, frame, 1 - alpha * 0.9, 0, frame)
        
        # Text
        color_text = (255, 255, 255)
        cv2.putText(frame, text, (text_x, text_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.8, color_text, 3)
    

    
    def draw_math_quiz_ui(self, frame):
        """Draw Math Quiz UI."""
        import time
        current_time = time.time()
        
        # Check if quiz complete
        all_answered = all(q['answered'] for q in self.math_questions)
        
        if all_answered:
            # Show completion screen
            self.draw_back_button(frame, True)
            
            # Victory message
            cv2.rectangle(frame, (0, 0), (self.width, self.height), (0, 0, 0), -1)
            
            message = "MATH QUIZ COMPLETE!"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 2.0
            thickness = 3
            
            (text_width, text_height), _ = cv2.getTextSize(message, font, font_scale, thickness)
            text_x = (self.width - text_width) // 2
            text_y = self.height // 2 - 100
            
            # Draw with shadow
            cv2.putText(frame, message, (text_x + 3, text_y + 3), font, font_scale, (0, 0, 0), thickness + 1)
            cv2.putText(frame, message, (text_x, text_y), font, font_scale, (255, 159, 10), thickness)
            
            # Score
            score_text = f"Score: {self.quiz_score} | Mistakes: {self.mistakes}"
            (score_width, score_height), _ = cv2.getTextSize(score_text, font, 1.2, 2)
            score_x = (self.width - score_width) // 2
            score_y = text_y + 100
            cv2.putText(frame, score_text, (score_x, score_y), font, 1.2, (255, 255, 255), 2)
            
            return
        
        # Draw current question
        question = self.math_questions[self.current_question]
        
        # Question number and score at top
        header_y = 50
        cv2.putText(frame, f"Question {self.current_question + 1}/{len(self.math_questions)}", 
                   (40, header_y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        cv2.putText(frame, f"Score: {self.quiz_score}", 
                   (self.width - 250, header_y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        
        # Question text - centered and large
        question_y = 200
        font_scale = 2.5
        (q_width, q_height), _ = cv2.getTextSize(question['question'], cv2.FONT_HERSHEY_SIMPLEX, font_scale, 3)
        q_x = (self.width - q_width) // 2
        
        # Question background
        padding = 30
        cv2.rectangle(frame, 
                     (q_x - padding, question_y - q_height - padding),
                     (q_x + q_width + padding, question_y + padding),
                     (50, 50, 50), -1)
        cv2.rectangle(frame, 
                     (q_x - padding, question_y - q_height - padding),
                     (q_x + q_width + padding, question_y + padding),
                     (255, 159, 10), 3)
        
        cv2.putText(frame, question['question'], (q_x, question_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), 3)
        
        # Options in 2x2 grid
        option_y_start = 350
        option_spacing = 200
        option_width = 180
        option_height = 180
        
        positions = [
            (self.width // 2 - option_width - 50, option_y_start),  # Option 1 (left)
            (self.width // 2 + 50, option_y_start),                  # Option 2 (right)
            (self.width // 2 - option_width - 50, option_y_start + option_spacing),  # Option 3 (left)
            (self.width // 2 + 50, option_y_start + option_spacing)   # Option 4 (right)
        ]
        
        gestures = ['1:WAVE', '2:PEACE', '3:FIST', '4:OK']
        
        for i, (option, pos, gesture) in enumerate(zip(question['options'], positions, gestures)):
            x, y = pos
            
            # Option box
            cv2.rectangle(frame, (x, y), (x + option_width, y + option_height), (70, 70, 70), -1)
            cv2.rectangle(frame, (x, y), (x + option_width, y + option_height), (255, 159, 10), 3)
            
            # Option number and gesture hint
            cv2.putText(frame, gesture, (x + 10, y + 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            
            # Option answer - large
            (ans_w, ans_h), _ = cv2.getTextSize(option, cv2.FONT_HERSHEY_SIMPLEX, 2.5, 3)
            ans_x = x + (option_width - ans_w) // 2
            ans_y = y + (option_height + ans_h) // 2 + 20
            cv2.putText(frame, option, (ans_x, ans_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 3)
        
        # Feedback message
        if self.quiz_feedback and current_time - self.quiz_feedback_time < 2.0:
            (fb_width, fb_height), _ = cv2.getTextSize(self.quiz_feedback, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)
            fb_x = (self.width - fb_width) // 2
            fb_y = self.height - 100
            cv2.putText(frame, self.quiz_feedback, (fb_x + 2, fb_y + 2), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 4)
            cv2.putText(frame, self.quiz_feedback, (fb_x, fb_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, self.quiz_feedback_color, 3)
        
        # Instructions
        inst_text = "Show gesture for your answer (1-4)"
        (inst_w, inst_h), _ = cv2.getTextSize(inst_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
        inst_x = (self.width - inst_w) // 2
        cv2.putText(frame, inst_text, (inst_x, self.height - 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)
        
        # Draw back button
        self.draw_back_button(frame, all_answered)


    
    def draw_math_quiz_ui(self, frame):
        """Draw Math Quiz UI."""
        import time
        current_time = time.time()
        
        # Check if quiz complete
        all_answered = all(q['answered'] for q in self.math_questions)
        
        if all_answered:
            # Show completion screen
            self.draw_back_button(frame, True)
            
            # Victory message
            cv2.rectangle(frame, (0, 0), (self.width, self.height), (0, 0, 0), -1)
            
            message = "MATH QUIZ COMPLETE!"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 2.0
            thickness = 3
            
            (text_width, text_height), _ = cv2.getTextSize(message, font, font_scale, thickness)
            text_x = (self.width - text_width) // 2
            text_y = self.height // 2 - 100
            
            # Draw with shadow
            cv2.putText(frame, message, (text_x + 3, text_y + 3), font, font_scale, (0, 0, 0), thickness + 1)
            cv2.putText(frame, message, (text_x, text_y), font, font_scale, (255, 159, 10), thickness)
            
            # Score
            score_text = f"Score: {self.quiz_score} | Mistakes: {self.mistakes}"
            (score_width, score_height), _ = cv2.getTextSize(score_text, font, 1.2, 2)
            score_x = (self.width - score_width) // 2
            score_y = text_y + 100
            cv2.putText(frame, score_text, (score_x, score_y), font, 1.2, (255, 255, 255), 2)
            
            return
        
        # Draw current question
        question = self.math_questions[self.current_question]
        
        # Question number and score at top
        header_y = 50
        cv2.putText(frame, f"Question {self.current_question + 1}/{len(self.math_questions)}", 
                   (40, header_y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        cv2.putText(frame, f"Score: {self.quiz_score}", 
                   (self.width - 250, header_y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        
        # Question text - centered and large
        question_y = 200
        font_scale = 2.5
        (q_width, q_height), _ = cv2.getTextSize(question['question'], cv2.FONT_HERSHEY_SIMPLEX, font_scale, 3)
        q_x = (self.width - q_width) // 2
        
        # Question background
        padding = 30
        cv2.rectangle(frame, 
                     (q_x - padding, question_y - q_height - padding),
                     (q_x + q_width + padding, question_y + padding),
                     (50, 50, 50), -1)
        cv2.rectangle(frame, 
                     (q_x - padding, question_y - q_height - padding),
                     (q_x + q_width + padding, question_y + padding),
                     (255, 159, 10), 3)
        
        cv2.putText(frame, question['question'], (q_x, question_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), 3)
        
        # Options in 2x2 grid
        option_y_start = 350
        option_spacing = 200
        option_width = 180
        option_height = 180
        
        positions = [
            (self.width // 2 - option_width - 50, option_y_start),  # Option 1 (left)
            (self.width // 2 + 50, option_y_start),                  # Option 2 (right)
            (self.width // 2 - option_width - 50, option_y_start + option_spacing),  # Option 3 (left)
            (self.width // 2 + 50, option_y_start + option_spacing)   # Option 4 (right)
        ]
        
        gestures = ['1:WAVE', '2:PEACE', '3:FIST', '4:OK']
        
        for i, (option, pos, gesture) in enumerate(zip(question['options'], positions, gestures)):
            x, y = pos
            
            # Option box
            cv2.rectangle(frame, (x, y), (x + option_width, y + option_height), (70, 70, 70), -1)
            cv2.rectangle(frame, (x, y), (x + option_width, y + option_height), (255, 159, 10), 3)
            
            # Option number and gesture hint
            cv2.putText(frame, gesture, (x + 10, y + 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            
            # Option answer - large
            (ans_w, ans_h), _ = cv2.getTextSize(option, cv2.FONT_HERSHEY_SIMPLEX, 2.5, 3)
            ans_x = x + (option_width - ans_w) // 2
            ans_y = y + (option_height + ans_h) // 2 + 20
            cv2.putText(frame, option, (ans_x, ans_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 2.5, (255, 255, 255), 3)
        
        # Feedback message
        if self.quiz_feedback and current_time - self.quiz_feedback_time < 2.0:
            (fb_width, fb_height), _ = cv2.getTextSize(self.quiz_feedback, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)
            fb_x = (self.width - fb_width) // 2
            fb_y = self.height - 100
            cv2.putText(frame, self.quiz_feedback, (fb_x + 2, fb_y + 2), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 4)
            cv2.putText(frame, self.quiz_feedback, (fb_x, fb_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, self.quiz_feedback_color, 3)
        
        # Instructions
        inst_text = "Show gesture for your answer (1-4)"
        (inst_w, inst_h), _ = cv2.getTextSize(inst_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
        inst_x = (self.width - inst_w) // 2
        cv2.putText(frame, inst_text, (inst_x, self.height - 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)
        
        # Draw back button
        self.draw_back_button(frame, all_answered)


    
    def draw_math_game_ui(self, frame):
        """Draw math quiz game UI with choices on right and detection box in center."""
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        if self.math_game_complete:
            # Draw completion message
            elapsed = int(time.time() - self.math_start_time)
            complete_text = "MATH QUIZ COMPLETE!"
            score_text = f"Score: {self.math_score} | Time: {elapsed}s | Mistakes: {self.math_mistakes}"
            
            cv2.putText(frame, complete_text, (self.width // 2 - 250, self.height // 2 - 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (76, 217, 100), 3)
            cv2.putText(frame, score_text, (self.width // 2 - 300, self.height // 2 + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            return
        
        # Get current question
        current_q = self.math_questions[self.math_current_question]
        
        # Draw question at top center
        question_text = f"Q{self.math_current_question + 1}: {current_q['question']}"
        cv2.putText(frame, question_text, (self.width // 2 - 200, 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        
        # DETECTION SQUARE IN CENTER
        # Calculate center detection square (350x350)
        detect_size = 350
        detect_x1 = (self.width - detect_size) // 2
        detect_y1 = (self.height - detect_size) // 2
        detect_x2 = detect_x1 + detect_size
        detect_y2 = detect_y1 + detect_size
        
        # Draw pulsing detection square
        pulse = int((time.time() * 2) % 2)  # Pulse effect
        box_color = (0, 255, 255) if pulse == 0 else (0, 200, 200)  # Cyan
        thickness = 4
        
        # Draw solid square border
        cv2.rectangle(frame, (detect_x1, detect_y1), (detect_x2, detect_y2), box_color, thickness)
        
        # Add corner accents for better visibility
        corner_size = 30
        cv2.line(frame, (detect_x1 - 5, detect_y1 - 5), (detect_x1 + corner_size, detect_y1 - 5), box_color, thickness)
        cv2.line(frame, (detect_x1 - 5, detect_y1 - 5), (detect_x1 - 5, detect_y1 + corner_size), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y1 - 5), (detect_x2 - corner_size, detect_y1 - 5), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y1 - 5), (detect_x2 + 5, detect_y1 + corner_size), box_color, thickness)
        cv2.line(frame, (detect_x1 - 5, detect_y2 + 5), (detect_x1 + corner_size, detect_y2 + 5), box_color, thickness)
        cv2.line(frame, (detect_x1 - 5, detect_y2 + 5), (detect_x1 - 5, detect_y2 - corner_size), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y2 + 5), (detect_x2 - corner_size, detect_y2 + 5), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y2 + 5), (detect_x2 + 5, detect_y2 - corner_size), box_color, thickness)
        
        # Add instruction text above detection box
        instruction_text = "Make gesture here"
        text_size = cv2.getTextSize(instruction_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        text_x = (self.width - text_size[0]) // 2
        cv2.putText(frame, instruction_text, (text_x, detect_y1 - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 2)
        
        # REAL-TIME GESTURE DETECTION DISPLAY
        # Show what gesture is currently being detected (if any)
        detected_gesture_text = ""
        detected_gesture_color = (255, 255, 255)
        
        # Check for gestures in detection zone and display what's detected
        for hand_data in self.hand_tracker.hands_data:
            if hand_data.get('landmarks'):
                wrist = hand_data['landmarks'][0]
                hand_x, hand_y = int(wrist[0] * self.width), int(wrist[1] * self.height)
                
                # Check if hand is in detection zone
                if detect_x1 <= hand_x <= detect_x2 and detect_y1 <= hand_y <= detect_y2:
                    # Detect gesture
                    gesture_num = self.hand_tracker.detect_choice_gesture(hand_data)
                    if gesture_num:
                        gesture_names = {1: "WAVE", 2: "VICTORY", 3: "FIST", 4: "OK HAND"}
                        detected_gesture_text = f"Detected: {gesture_names[gesture_num]}"
                        detected_gesture_color = (0, 255, 0)  # Green when detected
                        break
                    else:
                        detected_gesture_text = "Hand detected - Make a gesture"
                        detected_gesture_color = (255, 255, 0)  # Yellow when hand present
        
        # Display detection status inside the box
        if detected_gesture_text:
            status_size = cv2.getTextSize(detected_gesture_text, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 3)[0]
            status_x = (self.width - status_size[0]) // 2
            status_y = (detect_y1 + detect_y2) // 2
            
            # Draw background for text
            cv2.rectangle(frame, 
                         (status_x - 10, status_y - 35),
                         (status_x + status_size[0] + 10, status_y + 5),
                         (0, 0, 0), -1)
            cv2.putText(frame, detected_gesture_text, (status_x, status_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, detected_gesture_color, 3)
        
        # REAL-TIME GESTURE DETECTION DISPLAY
        # Show what gesture is currently being detected (if any)
        detected_gesture_text = ""
        detected_gesture_color = (255, 255, 255)
        
        # Check for gestures in detection zone and display what's detected
        for hand_data in self.hand_tracker.hands_data:
            if hand_data.get('landmarks'):
                wrist = hand_data['landmarks'][0]
                hand_x, hand_y = int(wrist[0] * self.width), int(wrist[1] * self.height)
                
                # Check if hand is in detection zone
                if detect_x1 <= hand_x <= detect_x2 and detect_y1 <= hand_y <= detect_y2:
                    # Detect gesture
                    gesture_num = self.hand_tracker.detect_choice_gesture(hand_data)
                    if gesture_num:
                        gesture_names = {1: "WAVE", 2: "VICTORY", 3: "FIST", 4: "OK HAND"}
                        detected_gesture_text = f"Detected: {gesture_names[gesture_num]}"
                        detected_gesture_color = (0, 255, 0)  # Green when detected
                        break
                    else:
                        detected_gesture_text = "Hand detected - Make a gesture"
                        detected_gesture_color = (255, 255, 0)  # Yellow when hand present
        
        # Display detection status inside the box
        if detected_gesture_text:
            status_size = cv2.getTextSize(detected_gesture_text, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 3)[0]
            status_x = (self.width - status_size[0]) // 2
            status_y = (detect_y1 + detect_y2) // 2
            
            # Draw background for text
            cv2.rectangle(frame, 
                         (status_x - 10, status_y - 35),
                         (status_x + status_size[0] + 10, status_y + 5),
                         (0, 0, 0), -1)
            cv2.putText(frame, detected_gesture_text, (status_x, status_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, detected_gesture_color, 3)
        
        # CHOICE BOXES ON RIGHT SIDE (vertical stack)
        box_width = 280
        box_height = 120
        spacing = 20
        right_margin = 50
        start_x = self.width - box_width - right_margin
        start_y = 140  # Start below question
        
        gesture_labels = ["1: Wave", "2: Victory", "3: Fist", "4: OK Hand"]
        
        for i in range(4):
            y = start_y + i * (box_height + spacing)
            x = start_x
            
            # Determine color
            if self.math_selected_choice == (i + 1):
                if (i + 1) == current_q["correct"]:
                    color = (76, 217, 100)  # Green for correct
                else:
                    color = (255, 69, 58)  # Red for wrong
            else:
                color = (64, 158, 255)  # Default blue
            
            # Draw choice box
            cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), color, -1)
            cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), (255, 255, 255), 3)
            
            # Draw choice text (centered and larger)
            choice_text = current_q["options"][i]
            gesture_text = gesture_labels[i]
            
            # Draw answer text (large and centered)
            text_size = cv2.getTextSize(choice_text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)[0]
            text_x = x + (box_width - text_size[0]) // 2
            text_y = y + box_height // 2 + 10
            cv2.putText(frame, choice_text, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
            
            # Draw gesture label (smaller, at bottom)
            cv2.putText(frame, gesture_text, (x + 10, y + box_height - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 2)
        
        # Draw feedback message (centered below detection box)
        if time.time() - self.math_feedback_timer < 2.0 and self.math_feedback_msg:
            if "CORRECT" in self.math_feedback_msg:
                msg_color = (76, 217, 100)
            else:
                msg_color = (255, 69, 58)
            
            feedback_size = cv2.getTextSize(self.math_feedback_msg, cv2.FONT_HERSHEY_SIMPLEX, 1.3, 4)[0]
            feedback_x = (self.width - feedback_size[0]) // 2
            cv2.putText(frame, self.math_feedback_msg, (feedback_x, detect_y2 + 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.3, msg_color, 4)
        
        # Draw stats at bottom
        elapsed = int(time.time() - self.math_start_time)
        stats_text = f"Question: {self.math_current_question + 1}/{len(self.math_questions)} | Score: {self.math_score} | Mistakes: {self.math_mistakes} | Time: {elapsed}s"
        cv2.putText(frame, stats_text, (20, self.height - 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


    
    def draw_math_game_ui(self, frame):
        """Draw math quiz game UI with choices on right and detection box in center."""
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        
        if self.math_game_complete:
            # Draw completion message
            elapsed = int(time.time() - self.math_start_time)
            complete_text = "MATH QUIZ COMPLETE!"
            score_text = f"Score: {self.math_score} | Time: {elapsed}s | Mistakes: {self.math_mistakes}"
            
            cv2.putText(frame, complete_text, (self.width // 2 - 250, self.height // 2 - 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (76, 217, 100), 3)
            cv2.putText(frame, score_text, (self.width // 2 - 300, self.height // 2 + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            return
        
        # Get current question
        current_q = self.math_questions[self.math_current_question]
        
        # Draw question at top center
        question_text = f"Q{self.math_current_question + 1}: {current_q['question']}"
        cv2.putText(frame, question_text, (self.width // 2 - 200, 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        
        # DETECTION SQUARE IN CENTER
        # Calculate center detection square (350x350)
        detect_size = 350
        detect_x1 = (self.width - detect_size) // 2
        detect_y1 = (self.height - detect_size) // 2
        detect_x2 = detect_x1 + detect_size
        detect_y2 = detect_y1 + detect_size
        
        # Draw pulsing detection square
        pulse = int((time.time() * 2) % 2)  # Pulse effect
        box_color = (0, 255, 255) if pulse == 0 else (0, 200, 200)  # Cyan
        thickness = 4
        
        # Draw solid square border
        cv2.rectangle(frame, (detect_x1, detect_y1), (detect_x2, detect_y2), box_color, thickness)
        
        # Add corner accents for better visibility
        corner_size = 30
        cv2.line(frame, (detect_x1 - 5, detect_y1 - 5), (detect_x1 + corner_size, detect_y1 - 5), box_color, thickness)
        cv2.line(frame, (detect_x1 - 5, detect_y1 - 5), (detect_x1 - 5, detect_y1 + corner_size), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y1 - 5), (detect_x2 - corner_size, detect_y1 - 5), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y1 - 5), (detect_x2 + 5, detect_y1 + corner_size), box_color, thickness)
        cv2.line(frame, (detect_x1 - 5, detect_y2 + 5), (detect_x1 + corner_size, detect_y2 + 5), box_color, thickness)
        cv2.line(frame, (detect_x1 - 5, detect_y2 + 5), (detect_x1 - 5, detect_y2 - corner_size), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y2 + 5), (detect_x2 - corner_size, detect_y2 + 5), box_color, thickness)
        cv2.line(frame, (detect_x2 + 5, detect_y2 + 5), (detect_x2 + 5, detect_y2 - corner_size), box_color, thickness)
        
        # Add instruction text above detection box
        instruction_text = "Make gesture here"
        text_size = cv2.getTextSize(instruction_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        text_x = (self.width - text_size[0]) // 2
        cv2.putText(frame, instruction_text, (text_x, detect_y1 - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 2)
        
        # REAL-TIME GESTURE DETECTION DISPLAY
        # Show what gesture is currently being detected (if any)
        detected_gesture_text = ""
        detected_gesture_color = (255, 255, 255)
        
        # Check for gestures in detection zone and display what's detected
        for hand_data in self.hand_tracker.hands_data:
            if hand_data.get('landmarks'):
                wrist = hand_data['landmarks'][0]
                hand_x, hand_y = int(wrist[0] * self.width), int(wrist[1] * self.height)
                
                # Check if hand is in detection zone
                if detect_x1 <= hand_x <= detect_x2 and detect_y1 <= hand_y <= detect_y2:
                    # Detect gesture
                    gesture_num = self.hand_tracker.detect_choice_gesture(hand_data)
                    if gesture_num:
                        gesture_names = {1: "WAVE", 2: "VICTORY", 3: "FIST", 4: "OK HAND"}
                        detected_gesture_text = f"Detected: {gesture_names[gesture_num]}"
                        detected_gesture_color = (0, 255, 0)  # Green when detected
                        break
                    else:
                        detected_gesture_text = "Hand detected - Make a gesture"
                        detected_gesture_color = (255, 255, 0)  # Yellow when hand present
        
        # Display detection status inside the box
        if detected_gesture_text:
            status_size = cv2.getTextSize(detected_gesture_text, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 3)[0]
            status_x = (self.width - status_size[0]) // 2
            status_y = (detect_y1 + detect_y2) // 2
            
            # Draw background for text
            cv2.rectangle(frame, 
                         (status_x - 10, status_y - 35),
                         (status_x + status_size[0] + 10, status_y + 5),
                         (0, 0, 0), -1)
            cv2.putText(frame, detected_gesture_text, (status_x, status_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, detected_gesture_color, 3)
        
        # REAL-TIME GESTURE DETECTION DISPLAY
        # Show what gesture is currently being detected (if any)
        detected_gesture_text = ""
        detected_gesture_color = (255, 255, 255)
        
        # Check for gestures in detection zone and display what's detected
        for hand_data in self.hand_tracker.hands_data:
            if hand_data.get('landmarks'):
                wrist = hand_data['landmarks'][0]
                hand_x, hand_y = int(wrist[0] * self.width), int(wrist[1] * self.height)
                
                # Check if hand is in detection zone
                if detect_x1 <= hand_x <= detect_x2 and detect_y1 <= hand_y <= detect_y2:
                    # Detect gesture
                    gesture_num = self.hand_tracker.detect_choice_gesture(hand_data)
                    if gesture_num:
                        gesture_names = {1: "WAVE", 2: "VICTORY", 3: "FIST", 4: "OK HAND"}
                        detected_gesture_text = f"Detected: {gesture_names[gesture_num]}"
                        detected_gesture_color = (0, 255, 0)  # Green when detected
                        break
                    else:
                        detected_gesture_text = "Hand detected - Make a gesture"
                        detected_gesture_color = (255, 255, 0)  # Yellow when hand present
        
        # Display detection status inside the box
        if detected_gesture_text:
            status_size = cv2.getTextSize(detected_gesture_text, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 3)[0]
            status_x = (self.width - status_size[0]) // 2
            status_y = (detect_y1 + detect_y2) // 2
            
            # Draw background for text
            cv2.rectangle(frame, 
                         (status_x - 10, status_y - 35),
                         (status_x + status_size[0] + 10, status_y + 5),
                         (0, 0, 0), -1)
            cv2.putText(frame, detected_gesture_text, (status_x, status_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, detected_gesture_color, 3)
        
        # CHOICE BOXES ON RIGHT SIDE (vertical stack)
        box_width = 280
        box_height = 120
        spacing = 20
        right_margin = 50
        start_x = self.width - box_width - right_margin
        start_y = 140  # Start below question
        
        gesture_labels = ["1: Wave", "2: Victory", "3: Fist", "4: OK Hand"]
        
        for i in range(4):
            y = start_y + i * (box_height + spacing)
            x = start_x
            
            # Determine color
            if self.math_selected_choice == (i + 1):
                if (i + 1) == current_q["correct"]:
                    color = (76, 217, 100)  # Green for correct
                else:
                    color = (255, 69, 58)  # Red for wrong
            else:
                color = (64, 158, 255)  # Default blue
            
            # Draw choice box
            cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), color, -1)
            cv2.rectangle(frame, (x, y), (x + box_width, y + box_height), (255, 255, 255), 3)
            
            # Draw choice text (centered and larger)
            choice_text = current_q["options"][i]
            gesture_text = gesture_labels[i]
            
            # Draw answer text (large and centered)
            text_size = cv2.getTextSize(choice_text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)[0]
            text_x = x + (box_width - text_size[0]) // 2
            text_y = y + box_height // 2 + 10
            cv2.putText(frame, choice_text, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
            
            # Draw gesture label (smaller, at bottom)
            cv2.putText(frame, gesture_text, (x + 10, y + box_height - 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 2)
        
        # Draw feedback message (centered below detection box)
        if time.time() - self.math_feedback_timer < 2.0 and self.math_feedback_msg:
            if "CORRECT" in self.math_feedback_msg:
                msg_color = (76, 217, 100)
            else:
                msg_color = (255, 69, 58)
            
            feedback_size = cv2.getTextSize(self.math_feedback_msg, cv2.FONT_HERSHEY_SIMPLEX, 1.3, 4)[0]
            feedback_x = (self.width - feedback_size[0]) // 2
            cv2.putText(frame, self.math_feedback_msg, (feedback_x, detect_y2 + 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.3, msg_color, 4)
        
        # Draw stats at bottom
        elapsed = int(time.time() - self.math_start_time)
        stats_text = f"Question: {self.math_current_question + 1}/{len(self.math_questions)} | Score: {self.math_score} | Mistakes: {self.math_mistakes} | Time: {elapsed}s"
        cv2.putText(frame, stats_text, (20, self.height - 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


    def draw_balloon_game(self, frame, hands_data):
        """Draw the balloon hunt game."""
        import cv2
        import time
        
        # Start timer on first frame
        if self.balloon_game_start_time is None:
            self.balloon_game_start_time = time.time()
            self.balloon_spawn_timer = time.time()
        
        # Update balloons
        self.update_balloons()
        
        # Draw all balloons
        for balloon in self.balloons:
            if not balloon['popped']:
                x, y = int(balloon['x']), int(balloon['y'])
                radius = balloon['radius']
                
                # Draw balloon body (circle)
                cv2.circle(frame, (x, y), radius, balloon['color'], -1)
                cv2.circle(frame, (x, y), radius, (255, 255, 255), 2)
                
                # Draw highlight
                cv2.circle(frame, (x - radius//3, y - radius//3), radius//4, (255, 255, 255), -1)
                
                # Draw string
                cv2.line(frame, (x, y + radius), (x, y + radius + 30), (100, 100, 100), 2)
        
        # Draw back button
        back_x, back_y = self.balloon_game_back_button['position']
        back_w, back_h = self.balloon_game_back_button['size']
        button_color = (100, 200, 100) if self.balloon_game_back_button['is_hovered'] else (80, 80, 80)
        cv2.rectangle(frame, (back_x, back_y), (back_x + back_w, back_y + back_h), button_color, -1)
        cv2.rectangle(frame, (back_x, back_y), (back_x + back_w, back_y + back_h), (255, 255, 255), 2)
        cv2.putText(frame, "BACK", (back_x + 25, back_y + 33), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw score and stats
        elapsed_time = int(time.time() - self.balloon_game_start_time)
        cv2.putText(frame, f"Score: {self.balloon_game_score}", (self.width - 200, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"Popped: {self.balloon_game_popped}", (self.width - 200, 90),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(frame, f"Time: {elapsed_time}s", (self.width - 200, 130),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        
        # Draw title
        cv2.putText(frame, "BALLOON HUNT - Pinch to Pop!", (self.width // 2 - 250, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 100, 255), 2)
        
        # Draw hand tracking
        if hands_data:
            for hand_data in hands_data:
                # Check if pinching any balloon
                if hand_data['is_pinching']:
                    pinch_x, pinch_y = hand_data['pinch_position']
                    
                    for balloon in self.balloons:
                        if not balloon['popped']:
                            bx, by = int(balloon['x']), int(balloon['y'])
                            distance = ((pinch_x - bx)**2 + (pinch_y - by)**2)**0.5
                            
                            if distance < balloon['radius']:
                                balloon['popped'] = True
                                self.balloon_game_popped += 1
                                self.balloon_game_score += 10
                                break
                    
                    # Draw pinch indicator
                    cv2.circle(frame, (pinch_x, pinch_y), 15, (0, 255, 255), 3)


    def handle_balloon_game_input(self, hands_data):
        """Handle input for balloon game."""
        if not hands_data:
            self.balloon_game_back_button['is_hovered'] = False
            return
        
        hand_data = hands_data[0]
        
        # Check back button hover
        if hand_data['is_pinching']:
            pinch_x, pinch_y = hand_data['pinch_position']
            back_x, back_y = self.balloon_game_back_button['position']
            back_w, back_h = self.balloon_game_back_button['size']
            
            if (back_x <= pinch_x <= back_x + back_w and 
                back_y <= pinch_y <= back_y + back_h):
                self.balloon_game_back_button['is_hovered'] = True
                self.current_state = "menu"
                # Reset game
                self.balloons = []
                self.balloon_game_score = 0
                self.balloon_game_start_time = None
                self.balloon_game_popped = 0
                for _ in range(3):
                    self.spawn_balloon()
            else:
                self.balloon_game_back_button['is_hovered'] = False
        else:
            self.balloon_game_back_button['is_hovered'] = False

    def run(self):
        """Main game loop."""
        print("\nStarting Gesture-Based Learning Games...")
        print("Press 'Q' to quit")
        
        # Create fullscreen window
        cv2.namedWindow('Gesture Learning Games', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty('Gesture Learning Games', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        
        while True:
            success, frame = self.cap.read()
            if not success:
                print("Failed to read from webcam")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process hand tracking
            hands_data = self.hand_tracker.process_frame(frame)
            
            # Handle input and draw UI based on current state
            if self.current_state == "menu":
                self.handle_menu_input(hands_data)
                self.draw_menu(frame)
            elif self.current_state == "game1":
                self.handle_word_game_input(hands_data)
                self.draw_word_game_ui(frame)
                if self.word_game_feedback_message:
                    self.draw_feedback(frame, self.word_game_feedback_message, 
                                     self.word_game_feedback_start_time)
            elif self.current_state == "game2":
                self.handle_color_game_input(hands_data)
                self.draw_color_game_ui(frame)
                if self.color_game_feedback_message:
                    self.draw_feedback(frame, self.color_game_feedback_message, 
                                     self.color_game_feedback_start_time)
            elif self.current_state == "game3":
                self.handle_shape_game_input(hands_data)
                self.draw_shape_game_ui(frame)
                if self.shape_game_feedback_message:
                    self.draw_feedback(frame, self.shape_game_feedback_message, 
                                     self.shape_game_feedback_start_time)
            elif self.current_state == "game4":
                self.handle_math_game_input(hands_data)
                self.draw_math_game_ui(frame)
            elif self.current_state == "game5":
                self.draw_balloon_game(frame, hands_data)
            
            # Draw hands on top (green mesh without circles for game 4)
            if self.current_state == "game4":
                # Green mesh lines without circles for better gesture recognition
                self.hand_tracker.draw_hands(frame, draw_landmarks=True, 
                                            draw_pinch=False, 
                                            line_color=(0, 255, 0),  # Bright green
                                            show_circles=False)
            else:
                # Normal hand drawing for other games
                self.hand_tracker.draw_hands(frame)
            
            # Draw back button on TOP of everything (after hands)
            if self.current_state == "game5":
                self.handle_balloon_game_input(hands_data)
            elif self.current_state == "game1":
                self.draw_game_button(frame, self.word_game_reset_button, 
                                     "BACK")
            elif self.current_state == "game2":
                self.draw_game_button(frame, self.color_game_reset_button, 
                                     "BACK")
            elif self.current_state == "game3":
                self.draw_game_button(frame, self.shape_game_reset_button, 
                                     "BACK")
            elif self.current_state == "game4":
                self.draw_game_button(frame, self.math_back_button, 
                                     "BACK")
            elif self.current_state == "game5":
                self.draw_game_button(frame, self.balloon_game_back_button, 
                                     "BACK")
            
            # Show frame
            cv2.imshow('Gesture Learning Games', frame)
            
            # Check for exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self.cap.release()
        cv2.destroyAllWindows()

def main():
    """Entry point."""
    print("=" * 60)
    print("GESTURE-BASED LEARNING GAMES")
    print("Educational AI Games for School Students")
    print("=" * 60)
    print("\nInitializing game...")
    
    game = GestureMatchingGame()
    game.run()

if __name__ == "__main__":
    main()
    
    def handle_math_quiz_input(self, hands_data):
        """Handle gesture input for math quiz."""
        import time
        current_time = time.time()
        
        # Cooldown to prevent multiple detections
        if current_time - self.gesture_cooldown < 1.0:
            return
        
        if not hands_data or self.current_question >= len(self.math_questions):
            return
        
        # Get current question
        question = self.math_questions[self.current_question]
        if question['answered']:
            return
        
        # Check for number gesture from right hand (prioritize right hand)
        right_hand = None
        for hand in hands_data:
            if hand['label'] == 'Right':
                right_hand = hand
                break
        
        if not right_hand:
            # Use any hand if no right hand
            right_hand = hands_data[0]
        
        # Detect gesture
        gesture_num = self.hand_tracker.detect_number_gesture(right_hand['landmarks'])
        
        if gesture_num and 1 <= gesture_num <= 4:
            # Student selected an answer
            question['answered'] = True
            question['user_answer'] = gesture_num
            
            # Check if correct
            if gesture_num == question['correct']:
                self.quiz_score += 10
                self.quiz_feedback = f"CORRECT! +10"
                self.quiz_feedback_color = (76, 217, 100)  # Green
            else:
                self.mistakes += 1
                self.quiz_feedback = f"WRONG! Correct answer: {question['correct']}"
                self.quiz_feedback_color = (255, 69, 58)  # Red
            
            self.quiz_feedback_time = current_time
            self.gesture_cooldown = current_time
            
            # Move to next question after delay
            if self.current_question < len(self.math_questions) - 1:
                self.current_question += 1


    
    def handle_math_quiz_input(self, hands_data):
        """Handle gesture input for math quiz."""
        import time
        current_time = time.time()
        
        # Cooldown to prevent multiple detections
        if current_time - self.gesture_cooldown < 1.0:
            return
        
        if not hands_data or self.current_question >= len(self.math_questions):
            return
        
        # Get current question
        question = self.math_questions[self.current_question]
        if question['answered']:
            return
        
        # Check for number gesture from right hand (prioritize right hand)
        right_hand = None
        for hand in hands_data:
            if hand['label'] == 'Right':
                right_hand = hand
                break
        
        if not right_hand:
            # Use any hand if no right hand
            right_hand = hands_data[0]
        
        # Detect gesture
        gesture_num = self.hand_tracker.detect_number_gesture(right_hand['landmarks'])
        
        if gesture_num and 1 <= gesture_num <= 4:
            # Student selected an answer
            question['answered'] = True
            question['user_answer'] = gesture_num
            
            # Check if correct
            if gesture_num == question['correct']:
                self.quiz_score += 10
                self.quiz_feedback = f"CORRECT! +10"
                self.quiz_feedback_color = (76, 217, 100)  # Green
            else:
                self.mistakes += 1
                self.quiz_feedback = f"WRONG! Correct answer: {question['correct']}"
                self.quiz_feedback_color = (255, 69, 58)  # Red
            
            self.quiz_feedback_time = current_time
            self.gesture_cooldown = current_time
            
            # Move to next question after delay
            if self.current_question < len(self.math_questions) - 1:
                self.current_question += 1


