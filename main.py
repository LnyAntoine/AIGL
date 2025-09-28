"""
AIGL - A Doodle Jump-like Game
Entry point for the game application.
"""

import sys
import pygame
from src.infrastructure.game_engine import GameEngine
from src.infrastructure.asset_manager import AssetManager
from src.interfaces.main_menu import MainMenu

def main():
    """Main entry point for the AIGL game."""
    try:
        # Initialize Pygame
        pygame.init()
        pygame.mixer.init()
        
        # Create game engine
        game_engine = GameEngine()
        
        # Initialize asset manager
        asset_manager = AssetManager()
        
        # Create and run main menu
        main_menu = MainMenu(game_engine, asset_manager)
        main_menu.run()
        
    except Exception as e:
        print(f"Error running game: {e}")
        return 1
    
    finally:
        pygame.quit()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())