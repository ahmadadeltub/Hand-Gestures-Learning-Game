# Code Documentation - Gesture-Based Word Matching Game

## Architecture Overview

This document provides a detailed explanation of how the game works internally, making it easy for developers to understand, modify, and extend the codebase.

---

## File Structure and Responsibilities

### 1. **utils.py** - Utility Functions Module

#### Purpose
Provides reusable helper functions for mathematical calculations, collision detection, and visual rendering.

#### Key Functions

**`calculate_distance(point1, point2)`**
- Calculates Euclidean distance between two points
- Used for: Pinch detection (thumb-index distance)
- Formula: √((x₂-x₁)² + (y₂-y₁)²)

**`is_point_in_rect(point, rect)`**
- Determines if a point is inside a rectangle
- Used for: Checking if hand is over a card
- Algorithm: Boundary checking (x/y within rect bounds)

**`check_collision(rect1, rect2)`**
- Detects if two rectangles overlap
- Used for: Card-to-card collision detection
- Algorithm: AABB (Axis-Aligned Bounding Box) collision

**`draw_rounded_rectangle(img, rect, color, ...)`**
- Draws rectangles with rounded corners
- Used for: Professional-looking card rendering
- Implementation: Draws corners as ellipses, connects with lines

**`draw_text_centered(img, text, center_pos, ...)`**
- Draws text centered at a position
- Used for: Card labels, UI text
- Automatically calculates text dimensions for centering

**`interpolate_position(current, target, factor)`**
- Smoothly interpolates between positions
- Used for: Smooth card movement
- Formula: new = current + (target - current) × factor

**`create_gradient_background(width, height, color1, color2)`**
- Creates a vertical gradient background
- Used for: Game background
- Implementation: Iterates through rows, interpolating colors

---

### 2. **cards.py** - Card Classes Module

#### Purpose
Defines the behavior and rendering of word cards and picture cards.

---

#### Class: `WordCard`

Represents a draggable word card that students interact with.

**Attributes:**
```python
word: str              # The word displayed on the card
position: [x, y]       # Current position (mutable list)
original_position: (x, y)  # Starting position (immutable tuple)
size: (width, height)  # Card dimensions
is_dragging: bool      # Whether card is being dragged
is_matched: bool       # Whether card has been matched
drag_offset: [x, y]    # Offset from hand to card position
```

**Key Methods:**

**`start_drag(hand_pos)`**
```python
# Called when pinch gesture begins on this card
# Calculates offset to maintain grab position relative to card
self.drag_offset = [
    self.position[0] - hand_pos[0],
    self.position[1] - hand_pos[1]
]
```

**`update_drag(hand_pos)`**
```python
# Called every frame while dragging
# Updates card position based on hand position + offset
self.position[0] = hand_pos[0] + self.drag_offset[0]
self.position[1] = hand_pos[1] + self.drag_offset[1]
```

**`reset_position()`**
```python
# Returns card to original position (on incorrect match)
self.position = list(self.original_position)
```

**`draw(img)`**
- Renders the card on the image
- Changes color based on state (dragging, matched, normal)
- Draws rounded rectangle + centered text

---

#### Class: `PictureCard`

Represents a static picture card that word cards are matched to.

**Attributes:**
```python
word: str              # The word this picture represents
image_path: str        # Path to the image file
image: numpy.ndarray   # Loaded and resized image
position: (x, y)       # Card position (immutable)
is_matched: bool       # Whether card has been matched
```

**Key Methods:**

**`load_image()`**
- Loads image from file using OpenCV
- Resizes to fit card dimensions
- Creates placeholder if image not found

**`create_placeholder()`**
- Generates a simple colored rectangle with text
- Used when image file is missing
- Fallback to ensure game still works

**`draw(img)`**
- Renders the card and its image
- Changes background color when matched
- Pastes image in center with padding

---

### 3. **hand_tracking.py** - Hand Detection Module

#### Purpose
Handles all hand detection, tracking, and gesture recognition using MediaPipe.

---

#### Class: `HandTracker`

Manages hand detection and pinch gesture recognition.

**Initialization:**
```python
self.hands = mp.solutions.hands.Hands(
    static_image_mode=False,     # Video stream mode
    max_num_hands=2,              # Detect both hands
    min_detection_confidence=0.7, # Detection threshold
    min_tracking_confidence=0.7   # Tracking threshold
)
```

**Hand Landmark Indices:**
MediaPipe provides 21 landmarks per hand:
- `0`: Wrist
- `4`: Thumb tip
- `8`: Index finger tip
- `12`: Middle finger tip
- `20`: Pinky tip

**Key Methods:**

**`process_frame(frame)`**

The main processing pipeline:

1. **Convert to RGB**: MediaPipe requires RGB input
```python
rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
results = self.hands.process(rgb_frame)
```

2. **Extract Hand Data**: For each detected hand:
```python
# Determine left/right
hand_label = handedness.classification[0].label

# Convert normalized landmarks to pixel coordinates
for lm in hand_landmarks.landmark:
    cx, cy = int(lm.x * w), int(lm.y * h)
    landmarks.append((cx, cy))
```

3. **Detect Pinch Gesture**:
```python
# Get key points
thumb_tip = landmarks[4]
index_tip = landmarks[8]

# Calculate distance
pinch_distance = calculate_distance(thumb_tip, index_tip)

# Determine if pinching
is_pinching = pinch_distance < self.pinch_threshold  # 40 pixels
```

4. **Calculate Pinch Position**:
```python
# Midpoint between thumb and index
pinch_pos = (
    (thumb_tip[0] + index_tip[0]) // 2,
    (thumb_tip[1] + index_tip[1]) // 2
)
```

5. **Color Coding**:
```python
if hand_label == "Right":
    hand_color = (0, 255, 0)  # GREEN
else:
    hand_color = (255, 0, 0)  # BLUE
```

**Return Value:**
Returns list of hand data dictionaries:
```python
[
    {
        'label': 'Right',
        'landmarks': [(x1,y1), (x2,y2), ...],
        'thumb_tip': (x, y),
        'index_tip': (x, y),
        'pinch_distance': 35.2,
        'is_pinching': True,
        'pinch_position': (x, y),
        'color': (0, 255, 0)
    },
    ...
]
```

**`draw_hands(frame)`**

Visual feedback rendering:
1. Draw connections between landmarks
2. Draw landmark points
3. Draw pinch indicator line
4. Draw "PINCH" text when actively pinching
5. Draw hand label near wrist

---

### 4. **main.py** - Game Loop and Logic

#### Purpose
Main game controller that ties everything together.

---

#### Class: `GestureMatchingGame`

The central game manager.

**Game Loop Flow:**

```
Initialize
    ↓
┌─────────────────┐
│  Capture Frame  │
└─────────────────┘
    ↓
┌─────────────────┐
│  Process Hands  │ ← HandTracker.process_frame()
└─────────────────┘
    ↓
┌─────────────────┐
│  Handle Input   │ ← handle_input()
└─────────────────┘
    ↓
┌─────────────────┐
│  Update State   │
└─────────────────┘
    ↓
┌─────────────────┐
│  Render Frame   │ ← draw_ui(), draw cards, draw hands
└─────────────────┘
    ↓
┌─────────────────┐
│  Display Frame  │ ← cv2.imshow()
└─────────────────┘
    ↓
┌─────────────────┐
│  Check Input    │ ← cv2.waitKey()
└─────────────────┘
    ↓
    └──→ Loop back or Exit
```

---

#### Key Methods

**`create_cards()`**

Sets up the game layout:

1. **Word Cards (Left Side)**:
```python
word_x = 80              # 80 pixels from left
word_start_y = 100       # Start 100 pixels from top
word_spacing = 130       # 130 pixels between cards

for i, (word, _) in enumerate(pairs):
    position = (word_x, word_start_y + i * word_spacing)
    word_card = WordCard(word, position, ...)
```

2. **Picture Cards (Right Side)**:
```python
# Randomize picture order
picture_pairs = list(pairs)
random.shuffle(picture_pairs)

picture_x = width - 260  # 260 pixels from right
picture_start_y = 80
picture_spacing = 130
```

---

**`handle_input(hands_data)`**

The core interaction logic:

**State Machine for Dragging:**

```
[No Card Dragging]
    ↓ (new pinch over card)
    ↓
[Card Being Dragged]
    ↓ (pinch released)
    ↓
[Check Match]
    ↓
[Match Found] ──→ [Snap to Picture] ──→ [Increase Score]
    OR
[No Match] ──→ [Reset to Original Position]
```

**Implementation:**

```python
def handle_input(self, hands_data):
    # Track pinch state changes
    current_pinch_state = {}
    for hand in hands_data:
        current_pinch_state[hand['label']] = hand['is_pinching']
    
    # Process pinching hands
    for hand in [h for h in hands_data if h['is_pinching']]:
        hand_id = hand['label']
        is_new_pinch = not self.previous_pinch_state.get(hand_id, False)
        
        if is_new_pinch and no_card_dragging:
            # Try to grab a card
            for card in word_cards:
                if card.contains_point(pinch_pos):
                    card.start_drag(pinch_pos)
                    self.dragged_card = card
                    break
        
        elif dragging:
            # Update card position
            self.dragged_card.update_drag(pinch_pos)
    
    # Detect pinch release (was pinching, now not)
    for hand_id, was_pinching in self.previous_pinch_state.items():
        is_now_pinching = current_pinch_state.get(hand_id, False)
        
        if was_pinching and not is_now_pinching:
            # Released! Check for match
            self.check_match()
            self.dragged_card = None
    
    # Update state for next frame
    self.previous_pinch_state = current_pinch_state
```

**Why This Works:**
- Tracks pinch state per hand (left and right independently)
- Detects state transitions (not pinching → pinching = grab)
- Continuous updates while pinching (drag)
- Detects release (pinching → not pinching = drop)

---

**`check_match()`**

Match detection algorithm:

```python
def check_match(self):
    dragged_rect = self.dragged_card.get_rect()
    
    for picture_card in self.picture_cards:
        if picture_card.is_matched:
            continue  # Skip already matched pictures
        
        # Check spatial collision
        if check_collision(dragged_rect, picture_card.get_rect()):
            # Check semantic match
            if self.dragged_card.word == picture_card.word:
                self.make_match(dragged_card, picture_card)
                return
    
    # No match found
    self.dragged_card.reset_position()
```

**Two-Part Validation:**
1. **Spatial**: Are the cards overlapping?
2. **Semantic**: Do the words match?

---

**`make_match(word_card, picture_card)`**

Successful match handling:

```python
def make_match(self, word_card, picture_card):
    # 1. Mark both cards as matched
    word_card.match_with_picture(picture_card.card_id)
    picture_card.match_with_word(word_card.card_id)
    
    # 2. Snap word card to picture location
    center = picture_card.get_center()
    word_card.position[0] = center[0] - word_card.size[0] // 2
    word_card.position[1] = center[1] + picture_card.size[1] // 2 + 10
    
    # 3. Update score
    self.score += 1
    
    # 4. Check win condition
    if self.score >= self.total_matches:
        self.game_won = True
```

---

**`draw_ui(frame)`**

Renders all UI elements:

1. **Title Bar**: Dark bar at top with game title
2. **Score Display**: "Score: X/Y"
3. **Timer**: "Time: MM:SS"
4. **Instructions**: At bottom of screen
5. **Section Dividers**: Vertical line separating word/picture areas
6. **Section Labels**: "WORD CARDS" and "PICTURE CARDS"

---

**`run()`**

Main game loop:

```python
def run(self):
    while True:
        # 1. Capture and flip frame
        ret, frame = self.cap.read()
        frame = cv2.flip(frame, 1)  # Mirror effect
        
        # 2. Create background
        background = create_gradient_background(...)
        
        # 3. Process hands
        hands_data = self.hand_tracker.process_frame(frame)
        
        # 4. Handle input
        self.handle_input(hands_data)
        
        # 5. Render everything
        self.draw_ui(background)
        for card in all_cards:
            card.draw(background)
        
        # 6. Add hand tracking PIP (Picture-in-Picture)
        hand_overlay = frame.copy()
        self.hand_tracker.draw_hands(hand_overlay)
        # Resize and place in corner
        
        # 7. Draw victory screen if won
        if self.game_won:
            self.draw_game_won_message(background)
        
        # 8. Display
        cv2.imshow(self.window_name, background)
        
        # 9. Handle keyboard
        key = cv2.waitKey(1)
        if key == 'q': break
        if key == 'r': self.reset_game()
```

---

## Data Flow Diagram

```
Webcam
  ↓
[Frame Capture]
  ↓
HandTracker
  ↓ (hands_data)
  ↓
handle_input()
  ↓
  ├─→ [Grab Card] ────→ WordCard.start_drag()
  ├─→ [Drag Card] ────→ WordCard.update_drag()
  └─→ [Drop Card] ────→ check_match()
                            ↓
                    ┌───────┴────────┐
                    ↓                ↓
              [Match Found]    [No Match]
                    ↓                ↓
              make_match()    reset_position()
                    ↓
              [Update Score]
                    ↓
              [Check Win]
```

---

## Key Algorithms

### Pinch Detection

**Concept**: Distance between thumb tip and index finger tip

```
pinch_threshold = 40 pixels

if distance(thumb_tip, index_tip) < 40:
    → PINCHING
else:
    → NOT PINCHING
```

**Why 40 pixels?**
- Close enough for intentional gesture
- Far enough to avoid false positives
- Adjustable in `hand_tracking.py`

---

### Collision Detection (AABB)

**Axis-Aligned Bounding Box algorithm:**

```python
def check_collision(rect1, rect2):
    # rect = (x, y, width, height)
    x1, y1, w1, h1 = rect1
    x2, y2, w2, h2 = rect2
    
    # Rectangles DON'T collide if:
    # - rect1 is completely to the left of rect2
    # - rect1 is completely to the right of rect2
    # - rect1 is completely above rect2
    # - rect1 is completely below rect2
    
    if (x1 + w1 < x2 or      # rect1 left of rect2
        x2 + w2 < x1 or      # rect1 right of rect2
        y1 + h1 < y2 or      # rect1 above rect2
        y2 + h2 < y1):       # rect1 below rect2
        return False
    
    return True  # They collide!
```

---

### Smooth Dragging

**Problem**: Direct position updates can be jittery

**Solution**: Interpolation (not currently used, but available)

```python
# Instead of:
card.position = hand.position  # Jittery

# Use:
card.position = interpolate(
    card.position,    # Current
    hand.position,    # Target
    0.3               # 30% movement per frame
)
# Result: Smooth, weighted movement
```

---

## Performance Considerations

### Frame Rate
- Target: 30 FPS
- Hand tracking: ~20-30ms per frame
- Rendering: ~5-10ms per frame
- Total: ~30-40ms ≈ 25-30 FPS

### Optimization Tips

1. **Reduce Webcam Resolution**:
```python
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  # Instead of 1280
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Instead of 720
```

2. **Lower Detection Confidence**:
```python
min_detection_confidence=0.5  # Less accurate but faster
```

3. **Process Every Nth Frame**:
```python
if frame_count % 2 == 0:
    hands_data = self.hand_tracker.process_frame(frame)
# Use cached hands_data for odd frames
```

---

## Extensibility

### Adding New Words

1. Add image to `assets/images/`
2. Update `word_picture_pairs` list
3. Adjust card spacing if needed

### Adding Difficulty Levels

```python
class DifficultyLevel:
    EASY = {
        'pinch_threshold': 50,
        'card_size': (200, 120),
        'num_words': 3
    }
    HARD = {
        'pinch_threshold': 30,
        'card_size': (150, 80),
        'num_words': 6
    }
```

### Adding Sound Effects

```python
import pygame

# On match:
match_sound = pygame.mixer.Sound('assets/sounds/match.wav')
match_sound.play()
```

### Adding Multiplayer

Track two separate hands with different colors:
```python
right_hand_cards = [cards assigned to right hand]
left_hand_cards = [cards assigned to left hand]
```

---

## Common Pitfalls and Solutions

### Issue: Hand not detected
**Solution**: Check lighting, reduce clutter, lower confidence threshold

### Issue: False pinch detections
**Solution**: Increase `pinch_threshold` from 40 to 50-60

### Issue: Laggy performance
**Solution**: Reduce resolution, skip frames, close other apps

### Issue: Cards don't snap correctly
**Solution**: Check collision rect calculations, adjust snap position

---

## Testing Checklist

- [ ] Pinch gesture detected for both hands
- [ ] Cards can be grabbed when pinched
- [ ] Cards follow hand while dragging
- [ ] Correct matches snap together and increase score
- [ ] Incorrect matches return to original position
- [ ] Game ends when all matches complete
- [ ] Reset button works correctly
- [ ] Timer displays correctly
- [ ] Both hands work independently
- [ ] Hand colors correct (right=green, left=blue)

---

## Conclusion

This game demonstrates:
- **Computer vision** with OpenCV
- **Machine learning** with MediaPipe
- **Object-oriented design** with Python classes
- **Real-time interaction** with webcam input
- **Educational game design** principles

The modular architecture makes it easy to extend with new features, difficulty levels, or content while maintaining clean, readable code.

**Happy coding! 🚀**
