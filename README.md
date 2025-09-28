# AIGL - A Doodle Jump-like Game

A Python game built with Pygame featuring multiple game modes including solo personal best, rush multiplayer, and rush AI modes with procedural map generation.

## Features

- **Player Movement**: Left, right, jump, fall, double jump, collision detection
- **Camera System**: Follows player with smooth scrolling
- **Procedural Map Generation**: Infinite platforms for solo mode
- **AI Behavior**: Simple AI opponents with player-like movement
- **Game Modes**:
  - Solo Personal Best: Single player with scoring system
  - Rush Multiplayer: Split-screen racing between two players
  - Rush AI: Race against AI opponents with increased difficulty
- **Main Menu**: Game mode selection with custom buttons

## Controls

### Player 1
- Movement: Z (up), Q (left), S (down), D (right)
- Jump: Space

### Player 2
- Movement: Arrow keys
- Jump: Enter

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the game:
```bash
python main.py
```

## Testing

Run all tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=src
```

## Project Structure

```
src/
├── entities/          # Core game entities (Player, Platform, etc.)
├── use_cases/         # Business logic and game rules
├── infrastructure/    # External dependencies (Pygame, file system)
├── interfaces/        # Abstract interfaces and protocols
└── main.py           # Entry point

tests/
├── unit/             # Unit tests
├── integration/      # Integration tests
└── end_to_end/       # End-to-end tests
```