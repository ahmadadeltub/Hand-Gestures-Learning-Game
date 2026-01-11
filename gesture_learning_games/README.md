# 🎮 Gesture-Based Word to Picture Matching Game

An interactive educational game for school students that uses **computer vision** and **hand gesture recognition** to make learning fun!

## 🎯 Overview

This game uses your webcam and AI-powered hand tracking to let students match words with pictures using natural hand movements. It's designed for primary and middle school students to improve vocabulary and hand-eye coordination through interactive learning.

## ✨ Features

- **🤚 Real-time Hand Tracking**: Uses MediaPipe for accurate hand detection
- **👆 Pinch Gesture Control**: Grab and drag cards using thumb + index finger pinch
- **🎨 Color-Coded Hands**: Right hand (GREEN) and Left hand (BLUE) for easy identification
- **📚 Educational Content**: Match words (car, bear, laptop, airplane) with pictures
- **⏱️ Timer & Score**: Track progress and completion time
- **🎯 Smooth Interactions**: Professional dragging and snapping behavior
- **🔄 Reset Functionality**: Play multiple rounds
- **🏆 Victory Screen**: Celebrate successful completion

## 🎮 How to Play

1. **Position yourself** in front of your webcam
2. **Use your hand** to make a PINCH gesture (touch thumb tip to index finger tip)
3. **Hover** over a word card on the left side
4. **Pinch** to grab the card
5. **Drag** the card to the matching picture on the right side
6. **Release** the pinch to drop the card
7. **Match all words** to win the game!

### Visual Feedback

- **Right Hand**: Shown in **GREEN** 🟢
- **Left Hand**: Shown in **BLUE** 🔵
- **Pinching**: Circle indicator appears at pinch point
- **Correct Match**: Cards turn green and snap together ✅
- **Wrong Match**: Card returns to original position ❌

## 📋 Requirements

- Python 3.9 or higher
- Webcam
- Good lighting conditions

## 🚀 Installation

### Step 1: Clone or Download the Project

```bash
cd gesture_game
```

### Step 2: Install Required Libraries

```bash
pip install opencv-python mediapipe numpy
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

### Step 3: Generate Images (Optional)

The project includes placeholder images. To regenerate them:

```bash
python generate_images.py
```

## ▶️ Running the Game

Simply run the main script:

```bash
python main.py
```

### Keyboard Controls

- **Q**: Quit the game
- **R**: Reset/Restart the game

## 📁 Project Structure

```
gesture_game/
├── main.py                 # Main game loop and logic
├── hand_tracking.py        # Hand detection and gesture recognition
├── cards.py               # Word and picture card classes
├── utils.py               # Helper functions (drawing, collision, etc.)
├── generate_images.py     # Script to create placeholder images
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── assets/
    └── images/
        ├── car.png
        ├── bear.png
        ├── laptop.png
        └── airplane.png
```

## 🎓 Educational Benefits

### Vocabulary Development
- Visual word-picture association
- Reinforcement through repetition
- Multi-sensory learning approach

### Motor Skills
- Hand-eye coordination
- Fine motor control (pinch gesture)
- Spatial awareness

### Technology Skills
- Introduction to AI and computer vision
- Interactive learning with technology
- Understanding gesture-based interfaces

## 🔧 Technical Details

### Hand Tracking
- **MediaPipe Hands**: Google's ML solution for hand landmark detection
- **21 landmarks** per hand tracked in real-time
- **Pinch detection**: Measures distance between thumb and index finger tips
- **Threshold**: 40 pixels for pinch detection

### Game Architecture

#### **main.py**
- Game loop and state management
- UI rendering and game flow
- Input handling and match logic
- Timer and scoring system

#### **hand_tracking.py**
- HandTracker class encapsulates MediaPipe
- Real-time hand detection and tracking
- Pinch gesture recognition
- Visual feedback rendering

#### **cards.py**
- WordCard class: Draggable word cards
- PictureCard class: Static picture targets
- Collision detection
- Match state management

#### **utils.py**
- Distance calculations
- Collision detection algorithms
- Drawing helpers (rounded rectangles, centered text)
- Background generation

## 🎨 Customization

### Adding New Words

1. Add a new image to `assets/images/` (e.g., `dog.png`)
2. In `main.py`, edit the `word_picture_pairs` list:

```python
self.word_picture_pairs = [
    ("car", "assets/images/car.png"),
    ("bear", "assets/images/bear.png"),
    ("laptop", "assets/images/laptop.png"),
    ("airplane", "assets/images/airplane.png"),
    ("dog", "assets/images/dog.png"),  # New word!
]
```

3. Update `total_matches` to match the number of pairs

### Adjusting Difficulty

#### Easier:
- Increase `pinch_threshold` in `hand_tracking.py` (line 28)
- Make cards larger in `main.py` (card size parameters)

#### Harder:
- Decrease `pinch_threshold` for more precise pinching
- Add more word-picture pairs
- Reduce card sizes

### Changing Colors

In `hand_tracking.py`, modify:
```python
self.right_hand_color = (0, 255, 0)  # GREEN (BGR format)
self.left_hand_color = (255, 0, 0)   # BLUE (BGR format)
```

## 🐛 Troubleshooting

### Webcam Not Working
- **Check permissions**: Ensure Python has webcam access
- **Close other apps**: Make sure no other program is using the webcam
- **Try different camera**: Change camera index in `main.py`:
  ```python
  self.cap = cv2.VideoCapture(1)  # Try 1, 2, etc.
  ```

### Hand Not Detected
- **Improve lighting**: Ensure good, even lighting
- **Reduce background clutter**: Use a plain background
- **Adjust confidence**: Lower detection thresholds in `hand_tracking.py`:
  ```python
  detection_confidence=0.5  # Default is 0.7
  ```

### Slow Performance
- **Reduce resolution**: Lower webcam resolution in `main.py`
- **Close other applications**: Free up system resources
- **Update drivers**: Ensure webcam drivers are up to date

### Cards Not Responding
- **Check pinch gesture**: Make sure thumb and index tips touch
- **Distance too far**: Move closer to camera
- **Check camera feed**: Ensure hands are visible in the picture-in-picture view

## 🎯 Classroom Use

### Setup Recommendations
- **Large display**: Connect to projector or large monitor
- **Good lighting**: Ensure classroom has adequate lighting
- **Clear space**: Student needs 1-2 meters of space in front of camera
- **One student at a time**: Best experience with single user

### Teaching Tips
1. **Demonstrate first**: Show how to make the pinch gesture
2. **Practice pinching**: Let students practice without the game
3. **Encourage both hands**: Students can use either left or right hand
4. **Discuss results**: Talk about the words and pictures after playing
5. **Progressive learning**: Start with familiar words, add new ones gradually

## 📊 Requirements File

Create a `requirements.txt` file:

```
opencv-python>=4.8.0
mediapipe>=0.10.0
numpy>=1.24.0
```

Install with:
```bash
pip install -r requirements.txt
```

## 🤝 Contributing

Feel free to extend this game with:
- More words and categories
- Different difficulty levels
- Sound effects
- Multiple players
- Score tracking/leaderboards
- Different languages

## 📝 License

This project is created for educational purposes and is free to use in schools and educational institutions.

## 👨‍💻 Developer Notes

### Code Quality
- **Well-commented**: Every function has clear documentation
- **Modular design**: Each file has a specific responsibility
- **Object-oriented**: Classes for cards and hand tracking
- **Professional UI**: Smooth animations and clear visual feedback

### Future Enhancements
- [ ] Add sound effects for matches
- [ ] Implement multiple difficulty levels
- [ ] Add more word categories (animals, colors, numbers)
- [ ] Save high scores
- [ ] Multi-language support
- [ ] Multiplayer mode
- [ ] Touch-free navigation menus

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Ensure all dependencies are installed correctly
3. Verify webcam is working in other applications
4. Check Python version compatibility (3.9+)

## 🎉 Credits

- **Computer Vision**: OpenCV
- **Hand Tracking**: Google MediaPipe
- **Language**: Python 3
- **Target Audience**: School students (Primary/Middle school)

---

**Made with ❤️ for interactive education and AI-powered learning**

*Start learning with gestures today!* 🚀
