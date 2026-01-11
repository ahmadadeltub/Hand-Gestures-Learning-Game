"""
Hand tracking and gesture detection for the Gesture-Based Word to Picture Matching Game
Uses MediaPipe Hands for real-time hand landmark detection and pinch gesture recognition
"""

import cv2
import mediapipe as mp
import numpy as np
from utils import calculate_distance


class HandTracker:
    """
    Handles hand detection, tracking, and gesture recognition using MediaPipe.
    """
    
    def __init__(self, max_hands=2, detection_confidence=0.7, tracking_confidence=0.7):
        """
        Initialize the hand tracker.
        
        Args:
            max_hands: Maximum number of hands to detect (default: 2)
            detection_confidence: Minimum confidence for detection (default: 0.7)
            tracking_confidence: Minimum confidence for tracking (default: 0.7)
        """
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=0.8  # Increased for more stable tracking
        )
        
        # Drawing utilities
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Pinch detection threshold (distance between thumb and index finger)
        self.pinch_threshold = 45  # Slightly increased for easier pinching
        
        # Hand colors (BGR format)
        self.right_hand_color = (0, 255, 0)  # GREEN
        self.left_hand_color = (255, 0, 0)   # BLUE
        
        # Store hand data
        self.hands_data = []
        
    def process_frame(self, frame):
        """
        Process a frame to detect hands and gestures.
        
        Args:
            frame: Input frame (BGR image)
        
        Returns:
            list: List of hand data dictionaries
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        # Clear previous hand data
        self.hands_data = []
        
        # Extract hand information if hands are detected
        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, 
                                                   results.multi_handedness):
                # Determine if it's left or right hand
                hand_label = handedness.classification[0].label  # "Left" or "Right"
                
                # Get landmarks in both pixel and normalized coordinates
                h, w, c = frame.shape
                landmarks = []  # Pixel coordinates for drawing
                landmarks_normalized = []  # Normalized (0-1) for gesture detection
                for lm in hand_landmarks.landmark:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    landmarks.append((cx, cy))
                    landmarks_normalized.append((lm.x, lm.y, lm.z))
                
                # Get key points for pinch detection
                thumb_tip = landmarks[4]      # Thumb tip
                index_tip = landmarks[8]      # Index finger tip
                middle_tip = landmarks[12]    # Middle finger tip
                
                # 5-FINGER GRAB DETECTION - All fingers come together
                # Get all 5 fingertip positions
                thumb_tip_pos = landmarks[4]   # Thumb
                index_tip_pos = landmarks[8]   # Index
                middle_tip_pos = landmarks[12] # Middle
                ring_tip_pos = landmarks[16]   # Ring
                pinky_tip_pos = landmarks[20]  # Pinky
                
                # Calculate center point of all 5 fingertips
                fingers_center_x = (thumb_tip_pos[0] + index_tip_pos[0] + middle_tip_pos[0] + 
                                   ring_tip_pos[0] + pinky_tip_pos[0]) // 5
                fingers_center_y = (thumb_tip_pos[1] + index_tip_pos[1] + middle_tip_pos[1] + 
                                   ring_tip_pos[1] + pinky_tip_pos[1]) // 5
                fingers_center = (fingers_center_x, fingers_center_y)
                
                # Calculate how close each finger is to the center point
                thumb_to_center = calculate_distance(thumb_tip_pos, fingers_center)
                index_to_center = calculate_distance(index_tip_pos, fingers_center)
                middle_to_center = calculate_distance(middle_tip_pos, fingers_center)
                ring_to_center = calculate_distance(ring_tip_pos, fingers_center)
                pinky_to_center = calculate_distance(pinky_tip_pos, fingers_center)
                
                # Average distance from center - when grabbing, all fingers converge
                avg_spread = (thumb_to_center + index_to_center + middle_to_center + 
                             ring_to_center + pinky_to_center) / 5
                
                # GRAB detected when all 5 fingers are close together (< 40 pixels spread)
                # This works for pinch, fist, or any grabbing motion
                is_grabbing = avg_spread < 40
                
                # Use the center of all fingertips as grab position
                grab_pos = fingers_center
                
                # Determine hand color based on left/right
                if hand_label == "Right":
                    hand_color = self.right_hand_color
                else:
                    hand_color = self.left_hand_color
                
                # Store hand data
                hand_data = {
                    'label': hand_label,
                    'landmarks': landmarks_normalized,  # Use normalized for gesture detection
                    'landmarks_pixel': landmarks,  # Pixel coords for drawing
                    'thumb_tip': thumb_tip_pos,
                    'index_tip': index_tip_pos,
                    'middle_tip': middle_tip_pos,
                    'ring_tip': ring_tip_pos,
                    'pinky_tip': pinky_tip_pos,
                    'fingers_center': fingers_center,
                    'avg_spread': avg_spread,
                    'is_pinching': is_grabbing,  # True when all 5 fingers come together
                    'pinch_position': grab_pos,  # Center point of all fingertips
                    'color': hand_color,
                    'raw_landmarks': hand_landmarks
                }
                
                self.hands_data.append(hand_data)
        
        return self.hands_data
    
    
    def detect_number_gesture(self, landmarks):
        """
        Detect number gestures (1-4) for quiz answers.
        1 = Wave (all fingers extended)
        2 = Victory (index and middle extended)
        3 = Protest (fist/all fingers closed)
        4 = OK hand (thumb and index in circle)
        
        Returns:
            int or None: Detected number (1-4) or None
        """
        # Get fingertip and knuckle positions
        thumb_tip = landmarks[4]
        thumb_ip = landmarks[3]
        index_tip = landmarks[8]
        index_mcp = landmarks[5]
        middle_tip = landmarks[12]
        middle_mcp = landmarks[9]
        ring_tip = landmarks[16]
        ring_mcp = landmarks[13]
        pinky_tip = landmarks[20]
        pinky_mcp = landmarks[17]
        
        # Check which fingers are extended
        def is_finger_extended(tip, mcp):
            return tip[1] < mcp[1] - 20  # Tip is above knuckle
        
        thumb_extended = thumb_tip[0] > thumb_ip[0] + 20  # Thumb to side
        index_extended = is_finger_extended(index_tip, index_mcp)
        middle_extended = is_finger_extended(middle_tip, middle_mcp)
        ring_extended = is_finger_extended(ring_tip, ring_mcp)
        pinky_extended = is_finger_extended(pinky_tip, pinky_mcp)
        
        extended_count = sum([index_extended, middle_extended, ring_extended, pinky_extended])
        
        # 4 = OK hand (thumb and index form circle)
        thumb_index_dist = calculate_distance(thumb_tip, index_tip)
        if thumb_index_dist < 35 and not middle_extended and not ring_extended and not pinky_extended:
            return 4
        
        # 2 = Victory (only index and middle extended)
        if index_extended and middle_extended and not ring_extended and not pinky_extended:
            return 2
        
        # 3 = Protest/Fist (all fingers closed)
        if extended_count == 0:
            return 3
        
        # 1 = Wave (all fingers extended)
        if extended_count >= 4:
            return 1
        
        return None

    
    def detect_number_gesture(self, landmarks):
        """
        Detect number gestures (1-4) for quiz answers.
        1 = Wave (all fingers extended)
        2 = Victory (index and middle extended)
        3 = Protest (fist/all fingers closed)
        4 = OK hand (thumb and index in circle)
        
        Returns:
            int or None: Detected number (1-4) or None
        """
        # Get fingertip and knuckle positions
        thumb_tip = landmarks[4]
        thumb_ip = landmarks[3]
        index_tip = landmarks[8]
        index_mcp = landmarks[5]
        middle_tip = landmarks[12]
        middle_mcp = landmarks[9]
        ring_tip = landmarks[16]
        ring_mcp = landmarks[13]
        pinky_tip = landmarks[20]
        pinky_mcp = landmarks[17]
        
        # Check which fingers are extended
        def is_finger_extended(tip, mcp):
            return tip[1] < mcp[1] - 20  # Tip is above knuckle
        
        thumb_extended = thumb_tip[0] > thumb_ip[0] + 20  # Thumb to side
        index_extended = is_finger_extended(index_tip, index_mcp)
        middle_extended = is_finger_extended(middle_tip, middle_mcp)
        ring_extended = is_finger_extended(ring_tip, ring_mcp)
        pinky_extended = is_finger_extended(pinky_tip, pinky_mcp)
        
        extended_count = sum([index_extended, middle_extended, ring_extended, pinky_extended])
        
        # 4 = OK hand (thumb and index form circle)
        thumb_index_dist = calculate_distance(thumb_tip, index_tip)
        if thumb_index_dist < 35 and not middle_extended and not ring_extended and not pinky_extended:
            return 4
        
        # 2 = Victory (only index and middle extended)
        if index_extended and middle_extended and not ring_extended and not pinky_extended:
            return 2
        
        # 3 = Protest/Fist (all fingers closed)
        if extended_count == 0:
            return 3
        
        # 1 = Wave (all fingers extended)
        if extended_count >= 4:
            return 1
        
        return None


    def detect_wave(self, hand_data):
        """
        Detect wave gesture (hand open, all fingers extended and spread).
        Returns True if wave gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get all fingertips and bases
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        wrist = landmarks[0]
        
        # Get finger base knuckles (MCP joints)
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # Check if all 4 fingers are EXTENDED (tips far from wrist)
        # In normalized coords, Y decreases going up
        index_extended = index_tip[1] < index_mcp[1] - 0.04
        middle_extended = middle_tip[1] < middle_mcp[1] - 0.04
        ring_extended = ring_tip[1] < ring_mcp[1] - 0.04
        pinky_extended = pinky_tip[1] < pinky_mcp[1] - 0.04
        
        all_extended = index_extended and middle_extended and ring_extended and pinky_extended
        
        if not all_extended:
            return False
        
        # Calculate finger spread (distance between fingertips)
        def dist(p1, p2):
            return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5
        
        # Check spread between adjacent fingers
        spread_1_2 = dist(index_tip, middle_tip)
        spread_2_3 = dist(middle_tip, ring_tip)
        spread_3_4 = dist(ring_tip, pinky_tip)
        
        avg_spread = (spread_1_2 + spread_2_3 + spread_3_4) / 3
        
        # Wave has fingers WELL SPREAD apart
        fingers_spread = avg_spread > 0.04
        
        return all_extended and fingers_spread

    def detect_victory(self, hand_data):
        """
        Detect victory/peace gesture (index and middle finger up, ring and pinky down).
        Returns True if victory gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get fingertips
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        # Get knuckles (MCP joints)
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # Index and middle should be EXTENDED (tips above knuckles)
        index_up = index_tip[1] < index_mcp[1] - 0.04
        middle_up = middle_tip[1] < middle_mcp[1] - 0.04
        
        # Ring and pinky should be FOLDED (tips not far from knuckles)
        ring_down = ring_tip[1] >= ring_mcp[1] - 0.02
        pinky_down = pinky_tip[1] >= pinky_mcp[1] - 0.02
        
        # Both index and middle must be up, both ring and pinky must be down
        return index_up and middle_up and ring_down and pinky_down

    def detect_protest(self, hand_data):
        """
        Detect protest/fist gesture (all fingers closed into fist).
        Returns True if fist gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get fingertips
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        # Get knuckles (MCP joints)
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # ALL fingers should be FOLDED (tips close to or below knuckles)
        # In a fist, fingertips are at similar Y level or below the MCP joints
        index_closed = index_tip[1] >= index_mcp[1] - 0.02
        middle_closed = middle_tip[1] >= middle_mcp[1] - 0.02
        ring_closed = ring_tip[1] >= ring_mcp[1] - 0.02
        pinky_closed = pinky_tip[1] >= pinky_mcp[1] - 0.02
        
        # All 4 fingers must be closed for a fist
        return index_closed and middle_closed and ring_closed and pinky_closed

    def detect_ok_hand(self, hand_data):
        """
        Detect OK hand gesture (thumb and index finger form circle, other three fingers extended).
        Returns True if OK gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get thumb and index
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        # Get other fingertips and knuckles
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # Calculate distance between thumb and index tips
        def dist(p1, p2):
            return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5
        
        thumb_index_dist = dist(thumb_tip, index_tip)
        
        # Thumb and index should be CLOSE (forming circle)
        circle_formed = thumb_index_dist < 0.06
        
        if not circle_formed:
            return False
        
        # Other 3 fingers should be EXTENDED
        middle_up = middle_tip[1] < middle_mcp[1] - 0.03
        ring_up = ring_tip[1] < ring_mcp[1] - 0.03
        pinky_up = pinky_tip[1] < pinky_mcp[1] - 0.03
        
        # At least 2 of the 3 fingers should be extended
        extended_count = sum([middle_up, ring_up, pinky_up])
        
        return circle_formed and extended_count >= 2

    def detect_choice_gesture(self, hand_data):
        """
        Detect which choice gesture is being made (1-4).
        Check in order: OK (most specific), Victory, Wave, Fist (catch-all).
        Returns gesture number (1-4) or None.
        """
        # Check OK hand first (most specific - requires circle + 3 fingers up)
        if self.detect_ok_hand(hand_data):
            return 4
        # Check Victory (2 fingers up, 2 down)
        elif self.detect_victory(hand_data):
            return 2
        # Check Wave (all fingers up and spread)
        elif self.detect_wave(hand_data):
            return 1
        # Check Fist last (all fingers closed)
        elif self.detect_protest(hand_data):
            return 3
        return None


    def detect_wave(self, hand_data):
        """
        Detect wave gesture (hand open, all fingers extended and spread).
        Returns True if wave gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get all fingertips and bases
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        wrist = landmarks[0]
        
        # Get finger base knuckles (MCP joints)
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # Check if all 4 fingers are EXTENDED (tips far from wrist)
        # In normalized coords, Y decreases going up
        index_extended = index_tip[1] < index_mcp[1] - 0.04
        middle_extended = middle_tip[1] < middle_mcp[1] - 0.04
        ring_extended = ring_tip[1] < ring_mcp[1] - 0.04
        pinky_extended = pinky_tip[1] < pinky_mcp[1] - 0.04
        
        all_extended = index_extended and middle_extended and ring_extended and pinky_extended
        
        if not all_extended:
            return False
        
        # Calculate finger spread (distance between fingertips)
        def dist(p1, p2):
            return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5
        
        # Check spread between adjacent fingers
        spread_1_2 = dist(index_tip, middle_tip)
        spread_2_3 = dist(middle_tip, ring_tip)
        spread_3_4 = dist(ring_tip, pinky_tip)
        
        avg_spread = (spread_1_2 + spread_2_3 + spread_3_4) / 3
        
        # Wave has fingers WELL SPREAD apart
        fingers_spread = avg_spread > 0.04
        
        return all_extended and fingers_spread

    def detect_victory(self, hand_data):
        """
        Detect victory/peace gesture (index and middle finger up, ring and pinky down).
        Returns True if victory gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get fingertips
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        # Get knuckles (MCP joints)
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # Index and middle should be EXTENDED (tips above knuckles)
        index_up = index_tip[1] < index_mcp[1] - 0.04
        middle_up = middle_tip[1] < middle_mcp[1] - 0.04
        
        # Ring and pinky should be FOLDED (tips not far from knuckles)
        ring_down = ring_tip[1] >= ring_mcp[1] - 0.02
        pinky_down = pinky_tip[1] >= pinky_mcp[1] - 0.02
        
        # Both index and middle must be up, both ring and pinky must be down
        return index_up and middle_up and ring_down and pinky_down

    def detect_protest(self, hand_data):
        """
        Detect protest/fist gesture (all fingers closed into fist).
        Returns True if fist gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get fingertips
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        # Get knuckles (MCP joints)
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # ALL fingers should be FOLDED (tips close to or below knuckles)
        # In a fist, fingertips are at similar Y level or below the MCP joints
        index_closed = index_tip[1] >= index_mcp[1] - 0.02
        middle_closed = middle_tip[1] >= middle_mcp[1] - 0.02
        ring_closed = ring_tip[1] >= ring_mcp[1] - 0.02
        pinky_closed = pinky_tip[1] >= pinky_mcp[1] - 0.02
        
        # All 4 fingers must be closed for a fist
        return index_closed and middle_closed and ring_closed and pinky_closed

    def detect_ok_hand(self, hand_data):
        """
        Detect OK hand gesture (thumb and index finger form circle, other three fingers extended).
        Returns True if OK gesture is detected.
        """
        landmarks = hand_data['landmarks']
        
        # Get thumb and index
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        # Get other fingertips and knuckles
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        middle_mcp = landmarks[9]
        ring_mcp = landmarks[13]
        pinky_mcp = landmarks[17]
        
        # Calculate distance between thumb and index tips
        def dist(p1, p2):
            return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5
        
        thumb_index_dist = dist(thumb_tip, index_tip)
        
        # Thumb and index should be CLOSE (forming circle)
        circle_formed = thumb_index_dist < 0.06
        
        if not circle_formed:
            return False
        
        # Other 3 fingers should be EXTENDED
        middle_up = middle_tip[1] < middle_mcp[1] - 0.03
        ring_up = ring_tip[1] < ring_mcp[1] - 0.03
        pinky_up = pinky_tip[1] < pinky_mcp[1] - 0.03
        
        # At least 2 of the 3 fingers should be extended
        extended_count = sum([middle_up, ring_up, pinky_up])
        
        return circle_formed and extended_count >= 2

    def detect_choice_gesture(self, hand_data):
        """
        Detect which choice gesture is being made (1-4).
        Check in order: OK (most specific), Victory, Wave, Fist (catch-all).
        Returns gesture number (1-4) or None.
        """
        # Check OK hand first (most specific - requires circle + 3 fingers up)
        if self.detect_ok_hand(hand_data):
            return 4
        # Check Victory (2 fingers up, 2 down)
        elif self.detect_victory(hand_data):
            return 2
        # Check Wave (all fingers up and spread)
        elif self.detect_wave(hand_data):
            return 1
        # Check Fist last (all fingers closed)
        elif self.detect_protest(hand_data):
            return 3
        return None

    def draw_hands(self, frame, draw_landmarks=True, draw_pinch=True, line_color=None, show_circles=True):
        """
        Draw hand landmarks and gestures on the frame.
        
        Args:
            frame: Frame to draw on
            draw_landmarks: Whether to draw hand landmarks (default: True)
            draw_pinch: Whether to draw pinch indicators (default: True)
            line_color: Override color for lines (default: None, uses hand color)
            show_circles: Whether to draw circles at landmarks (default: True)
        
        Returns:
            None (modifies frame in place)
        """
        for hand_data in self.hands_data:
            color = hand_data['color']
            
            # Use override color if provided, otherwise use hand color
            draw_color = line_color if line_color is not None else color
            
            # Draw hand landmarks with color coding
            if draw_landmarks:
                # Use pixel coordinates for drawing
                landmarks_to_draw = hand_data.get('landmarks_pixel', hand_data['landmarks'])
                
                # Draw connections
                connections = self.mp_hands.HAND_CONNECTIONS
                for connection in connections:
                    start_idx, end_idx = connection
                    # Handle both normalized and pixel coordinates
                    if len(landmarks_to_draw[start_idx]) == 2:  # Pixel coords (x, y)
                        start_pos = landmarks_to_draw[start_idx]
                        end_pos = landmarks_to_draw[end_idx]
                    else:  # Normalized coords (x, y, z) - need conversion
                        # This shouldn't happen now, but handle it anyway
                        start_pos = (int(landmarks_to_draw[start_idx][0] * frame.shape[1]), 
                                   int(landmarks_to_draw[start_idx][1] * frame.shape[0]))
                        end_pos = (int(landmarks_to_draw[end_idx][0] * frame.shape[1]), 
                                 int(landmarks_to_draw[end_idx][1] * frame.shape[0]))
                    cv2.line(frame, start_pos, end_pos, draw_color, 2)
                
                # Draw landmark points only if show_circles is True
                if show_circles:
                    for landmark in landmarks_to_draw:
                        if len(landmark) == 2:  # Pixel coords
                            pos = landmark
                        else:  # Normalized coords
                            pos = (int(landmark[0] * frame.shape[1]), int(landmark[1] * frame.shape[0]))
                        cv2.circle(frame, pos, 5, draw_color, -1)
                        cv2.circle(frame, pos, 5, (255, 255, 255), 1)
            
            # Draw pinch indicator
            if draw_pinch:
                thumb_tip = hand_data['thumb_tip']
                index_tip = hand_data['index_tip']
                pinch_pos = hand_data['pinch_position']
                is_pinching = hand_data['is_pinching']
                
                # Draw line between thumb and index
                line_color = color if is_pinching else (150, 150, 150)
                cv2.line(frame, thumb_tip, index_tip, line_color, 2)
                
                # Draw pinch point with special indicator if pinching
                if is_pinching:
                    # Draw filled circle
                    cv2.circle(frame, pinch_pos, 15, color, -1)
                    cv2.circle(frame, pinch_pos, 15, (255, 255, 255), 2)
                    
                    # Draw "PINCH" text near the pinch point
                    text_pos = (pinch_pos[0] + 20, pinch_pos[1] - 20)
                    cv2.putText(frame, "PINCH", text_pos, 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                else:
                    # Draw empty circle
                    cv2.circle(frame, pinch_pos, 10, color, 2)
            
            # Draw hand label
            if hand_data.get('landmarks_pixel'):
                wrist = hand_data['landmarks_pixel'][0]
                label_pos = (wrist[0] - 30, wrist[1] - 20)
                label_text = f"{hand_data['label']} Hand"
                
                # Draw background for text
                text_size = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 
                                           0.6, 2)[0]
                cv2.rectangle(frame,
                            (label_pos[0] - 5, label_pos[1] - text_size[1] - 5),
                            (label_pos[0] + text_size[0] + 5, label_pos[1] + 5),
                            (0, 0, 0), -1)
                
                # Draw text
                cv2.putText(frame, label_text, label_pos,
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    
    def get_pinching_hands(self):
        """
        Get list of hands that are currently pinching.
        
        Returns:
            list: List of hand data dictionaries for pinching hands
        """
        return [hand for hand in self.hands_data if hand['is_pinching']]
    
    def get_hand_by_label(self, label):
        """
        Get hand data by label (Left or Right).
        
        Args:
            label: "Left" or "Right"
        
        Returns:
            dict or None: Hand data dictionary or None if not found
        """
        for hand in self.hands_data:
            if hand['label'] == label:
                return hand
        return None
    
    def release(self):
        """Release MediaPipe resources."""
        self.hands.close()
