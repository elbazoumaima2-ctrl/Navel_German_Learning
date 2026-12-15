
# Navel – Interactive German Learning Robot

## 1. Project Overview

Navel German Learning is an AI-powered educational robot designed to support international students in learning German through interactive games, personalized exercises and natural conversations.

The application supports German language levels from A1 to C1.

Two operating environments are supported by the software architecture:

- PC simulation for development and testing.
- Physical Navel robot using the official Navel SDK.

Both environments share the same application and game logic.

## 2. Learning Activities

| Game | Description | Learning Objective |
|---|---|---|
| Escape Room | AI-generated stories and language puzzles | Grammar and vocabulary |
| Personalized German Training | Adaptive language exercises | Individual language improvement |
| Daily Mission | Everyday communication scenarios | Practical German |
| Camera Game | Object recognition and translation | Vocabulary acquisition |
| Free Conversation | Interactive AI conversations | Speaking and grammar |
| Navel Detective | Interactive investigation and mystery solving | Question formation and reasoning |
| Robot Quest | Virtual robot navigation using German commands | Imperatives, directions and prepositions |

## 3. Main Features

- Student registration and login
- Individual learning ID
- Persistent student profiles
- German language levels A1–C1
- Adaptive learning
- AI-generated questions and scenarios
- AI-powered answer evaluation
- Personalized learning progress tracking
- Voice interaction
- Keyboard interaction
- Speech recognition
- Text-to-speech
- Animated facial expressions
- Camera-based object detection
- German object translation
- Shared PC and physical robot architecture

## 4. Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Groq API | AI communication |
| GPT-OSS 20B | Large language model |
| OpenAI Python Client | Groq-compatible API communication |
| SQLite | Student profiles and learning progress |
| Pygame | Graphical robot simulation |
| pyttsx3 | PC text-to-speech |
| SpeechRecognition | Speech recognition |
| PyAudio | Microphone access |
| OpenCV | Camera and image processing |
| YOLO11n | Object detection |
| Pillow | Image annotation |
| Navel SDK | Physical robot communication |

## 5. Project Structure

    Navel_German_Learning/
    |
    |-- ai/
    |-- games/
    |   |-- escape_room.py
    |   |-- learning_game.py
    |   |-- daily_mission.py
    |   |-- vision_game.py
    |   |-- conversation.py
    |   |-- detective.py
    |   |-- robot_quest.py
    |
    |-- learning/
    |-- robot/
    |   |-- interface.py
    |   |-- simulator.py
    |   |-- physical_robot.py
    |   |-- microphone.py
    |   |-- camera.py
    |   |-- face.py
    |
    |-- vision/
    |-- tests/
    |
    |-- app.py
    |-- main.py
    |-- main_pc.py
    |-- main_navel.py
    |-- requirements.txt
    |-- requirements_pc.txt
    |-- requirements_navel.txt
    |-- install_navel.sh
    |-- .env.example
    |-- .gitignore
    |-- .gitattributes
    |-- README.md

## 6. Software Architecture

The application separates learning activities from hardware-specific implementations.

    main.py
       |
    main_pc.py             main_navel.py
       |                         |
       +-----------+-------------+
                   |
                 app.py
                   |
          Shared Application Logic
                   |
       +-----------+-----------+
       |           |           |
     Games      Learning       AI
       |           |           |
       +-----------+-----------+
                   |
            Robot Interface
                   |
       +-----------+-----------+
       |                       |
    NavelSimulator       PhysicalRobot
       |                       |
    PC Hardware            Navel SDK

This architecture allows new learning activities to be developed without duplicating application logic for each platform.

## 7. PC Installation

### 7.1 Prerequisites

- Python
- Git
- Internet connection
- Groq API key
- Microphone for voice interaction
- Webcam for the camera game

### 7.2 Clone the Repository

```bash
git clone https://github.com/elbazoumaima2-ctrl/Navel_German_Learning.git
cd Navel_German_Learning
```

Repository access permission may be required.

### 7.3 Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 7.4 Install Dependencies

```bash
python -m pip install -r requirements_pc.txt
```

### 7.5 Configure the API

Copy the example configuration:

```powershell
Copy-Item .env.example .env
```

Open the `.env` file and configure your own API key:

```env
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Never publish or commit your personal API key.

### 7.6 Start the Application

```bash
python main_pc.py
```

Alternatively:

```bash
python main.py
```

Both commands start the PC simulation.

## 8. Physical Navel Installation

### Prerequisites

- Access to the physical Navel robot
- Linux environment
- Official Navel SDK
- Python virtual environment support
- Internet connection
- Groq API key
- Compatible audio and image processing libraries

### 8.1 Clone the Repository

```bash
git clone https://github.com/elbazoumaima2-ctrl/Navel_German_Learning.git
cd Navel_German_Learning
```

### 8.2 Install Dependencies

```bash
bash install_navel.sh
```

The installation script prepares the virtual environment, checks SDK availability, installs dependencies and prepares the API configuration.

### 8.3 Configure the API Key

Enter your personal Groq API key in the `.env` file.

### 8.4 Start the Physical Robot

```bash
source .venv-navel/bin/activate
python main_navel.py
```

Official documentation:

https://doc.navelrobotics.com/

Physical installation and hardware compatibility still require practical validation.

## 9. Application Usage

### 9.1 Interaction Mode

At startup, users can choose between:

- Sprachmodus: Voice interaction
- Tastaturmodus: Keyboard interaction

The selected mode is shared across the learning activities.

Voice interaction requires a compatible microphone and internet access for speech recognition.

Keyboard input is available as a fallback.

### 9.2 Student Registration

New students register using:

- Name
- German language level

Each student receives an individual learning ID.

Returning students can log in using their existing learning ID.

The learning ID must currently be entered using the keyboard.

### 9.3 Main Menu

| Option | Activity |
|---|---|
| 1 | Escape Room |
| 2 | Personalisiertes Deutschtraining |
| 3 | Mission Alltag |
| 4 | Kameraspiel |
| 5 | Freies Gespräch |
| 6 | Detektivspiel |
| 7 | Roboter-Mission |
| 8 | Abmelden |
| 9 | Beenden |
| 10 | Eingabemodus wechseln |

The user-facing application is primarily in German.

### 9.4 Voice Commands

Depending on the selected activity, users can interact using spoken answers, menu selections and supported commands such as:

- Stopp
- Tipp
- Wiederholen

Available commands depend on the individual game.

## 10. Personalization and Adaptive Learning

Student profiles are stored locally using SQLite.

Each profile contains:

- Individual learning ID
- Student name
- Current German language level

The personalized training component evaluates student answers and adjusts the difficulty according to learning performance.

Updated language levels are stored and retrieved during subsequent sessions.

Permanent progress tracking across all games is planned for future development.

## 11. PC and Physical Robot Comparison

| Feature | PC Simulation | Physical Navel |
|---|---|---|
| Speech output | pyttsx3 | Navel SDK |
| Speech recognition | PC microphone | Robot microphone |
| Keyboard input | Supported | Supported through terminal |
| Facial expressions | Pygame | Navel SDK |
| Camera | PC webcam | Navel HeadCamera |
| Learning activities | Shared logic | Shared logic |
| Student profiles | SQLite | SQLite |
| Robot Quest movement | Virtual | Virtual |

Physical robot functionality remains subject to hardware validation.

## 12. Software Testing

### Python Syntax Check

```bash
python -m compileall -q ai games learning robot vision app.py main.py main_pc.py main_navel.py
```

### Dependency Check

```bash
python -m pip check
```

### Functional Testing Checklist

- Student registration
- Student login
- Language level persistence
- Voice interaction
- Keyboard interaction
- Interaction mode switching
- Escape Room
- Personalized German Training
- Daily Mission
- Camera Game
- Free Conversation
- Navel Detective
- Robot Quest
- Student logout
- Application termination

The PC simulation is tested during development.

Complete physical robot integration testing remains pending.

## 13. Data Privacy

API keys are stored locally and excluded from version control.

Student profiles and learning progress are stored in a local SQLite database.

Camera images are processed locally.

User-generated text, language levels and recognized object labels may be transmitted to the Groq API.

Audio data may be transmitted to Google Speech Recognition for transcription.

The learning ID identifies a student profile but does not constitute secure authentication.

Appropriate consent and data protection procedures must be established before conducting evaluations with real students.

## 14. Current Development Status

### Implemented

- Seven interactive learning activities
- PC robot simulation
- Voice and keyboard interaction
- Centralized student management
- Adaptive learning
- AI-powered language interaction
- Camera-based object recognition
- Shared application architecture
- Physical robot interface
- Linux installation script

### Pending Validation

- Physical Navel installation
- Official SDK compatibility
- Robot microphone functionality
- Robot camera functionality
- Speech synchronization
- Physical facial expressions
- Complete hardware integration
- Educational evaluation

AI-generated content and automated answer evaluation may contain errors.

## 15. Future Development

- Beat the Robot
- Convince Navel
- Robot Charades
- The Story That Changes
- Extended learning progress tracking
- Improved voice interaction
- Physical robot integration and validation
- Usability evaluation
- Educational effectiveness evaluation

## 16. Project Context

University IT Project – University of Hildesheim.

The project combines artificial intelligence, adaptive learning, computer vision and social robotics to create an interactive German language learning environment for international students.
