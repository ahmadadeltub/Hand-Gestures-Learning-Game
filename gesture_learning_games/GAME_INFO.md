# Gesture-Based Learning Games

## Complete Educational Game System for Students

### 📦 Project Location
- **Permanent Location**: `~/gesture_learning_games/`
- **Backup Archive**: `~/gesture_learning_games_backup_*.tar.gz`

### 🎮 Three Interactive Games

#### 1. **WORD MATCH** (Blue Button)
- Match word cards with picture cards
- Words: car, bear, laptop, airplane
- Educational word-picture association

#### 2. **COLOR MATCH** (Pink Button)
- Match color names with colored circles
- Colors: RED, BLUE, GREEN, YELLOW
- Learn color recognition

#### 3. **SHAPE MATCH** (Green Button)
- Match shape names with visual shapes
- Shapes: Triangle, Square, Rectangle, Hexagon, Circle
- Geometry learning

### ✋ Hand Gesture Controls

#### **5-Finger Grab System**
- Bring all 5 fingers together to grab
- Works with: pinch, fist, or any closing motion
- Right hand prioritized for accuracy
- Shows "GRAB" indicator when active

#### **Visual Feedback**
- Green indicators for right hand
- Blue indicators for left hand
- Lines connect all fingertips to center when grabbing

### 🎯 Game Features

- **Score Tracking**: +10 points per correct match
- **Timer**: Tracks how long you play
- **Mistakes Counter**: Shows wrong attempts
- **Feedback Messages**: "CORRECT! +10" or "WRONG! Try Again"
- **Back Button**: Return to menu when game completes
- **Victory Screen**: Celebrates completion

### �� How to Run

```bash
cd ~/gesture_learning_games
python main.py
```

Or use the convenience scripts:
- **macOS/Linux**: `./run_game.sh`
- **Windows**: `run_game.bat`

### 📋 Requirements

Install dependencies:
```bash
pip install -r requirements.txt
```

Required packages:
- opencv-python==4.10.0.84
- mediapipe==0.10.9
- numpy==1.26.4

### 🎲 How to Play

1. **Start**: Run the game, camera opens
2. **Menu**: Use hand to pinch/grab a game button
3. **Play**: Grab word cards from right side
4. **Match**: Drag to picture/color/shape on left side
5. **Release**: Open hand to drop and check match
6. **Complete**: All matches done? Use back button to return to menu

### 🖐️ Gesture Tips

- Use your **right hand** for best results
- **Close all fingers** together to grab
- Keep hand **visible** to camera
- **Open hand** to release
- Move **smoothly** for accurate dragging

### 📁 Project Structure

```
gesture_learning_games/
├── main.py                 # Main game with 3 games + menu
├── hand_tracking.py        # 5-finger grab detection
├── cards.py               # Word and picture card classes
├── utils.py               # Helper functions
├── generate_images.py     # Create placeholder images
├── requirements.txt       # Python dependencies
├── README.md             # Original documentation
├── run_game.sh           # macOS/Linux launcher
├── run_game.bat          # Windows launcher
└── assets/
    └── images/           # Game images (auto-generated)
```

### 🔧 Technical Details

- **Python**: 3.11+
- **Hand Tracking**: MediaPipe Hands (21 landmarks)
- **Gesture Detection**: 5-finger convergence algorithm
- **Grab Threshold**: < 40 pixels finger spread
- **Camera**: 1280x720 resolution
- **FPS**: Real-time tracking

### 🎨 UI Colors

- **Primary Blue**: (64, 158, 255)
- **Success Green**: (76, 217, 100)
- **Warning Red**: (255, 69, 58)
- **Accent Pink**: (255, 100, 180)
- **Shape Green**: (100, 200, 100)

### 🏆 Educational Benefits

- **Hand-eye coordination**
- **Shape recognition**
- **Color learning**
- **Word-picture association**
- **Fine motor skills**
- **Interactive learning**

### 💡 Student-Friendly Features

- Natural grabbing gestures
- Forgiving input system
- Clear visual feedback
- Educational error messages
- Progress tracking
- Multiple game modes

---

**Created**: January 7, 2026
**Version**: 1.0
**Status**: Complete & Ready to Use
