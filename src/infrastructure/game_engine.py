"""
Game engine - Core engine that manages the game loop and Pygame.
"""

import pygame
from typing import Optional, Dict, Any
from src.entities.game_entities import Game, GameMode


class GameEngine:
    """Core game engine managing Pygame and basic game functionality."""
    
    def __init__(self, width: int = 800, height: int = 600, title: str = "AIGL"):
        self.width = width
        self.height = height
        self.title = title
        self.screen: Optional[pygame.Surface] = None
        self.clock = pygame.time.Clock()
        
        # Settings
        self.settings: Dict[str, Any] = {
            'sound_enabled': True,
            'music_enabled': True,
            'fullscreen': False,
            'vsync': True
        }
        
        self.initialized = False
    
    def initialize(self) -> bool:
        """Initialize the game engine and Pygame."""
        try:
            pygame.init()
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            # Create display
            flags = 0
            if self.settings.get('vsync', True):
                flags |= pygame.DOUBLEBUF
            
            if self.settings.get('fullscreen', False):
                flags |= pygame.FULLSCREEN
            
            self.screen = pygame.display.set_mode((self.width, self.height), flags)
            pygame.display.set_caption(self.title)
            
            self.initialized = True
            return True
            
        except pygame.error as e:
            print(f"Failed to initialize game engine: {e}")
            return False
    
    def get_screen(self) -> Optional[pygame.Surface]:
        """Get the main screen surface."""
        return self.screen
    
    def create_game(self, mode: GameMode) -> Game:
        """Create a new game instance."""
        return Game(mode)
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a setting value."""
        return self.settings.get(key, default)
    
    def set_setting(self, key: str, value: Any):
        """Set a setting value."""
        self.settings[key] = value
        
        # Apply certain settings immediately
        if key == 'sound_enabled' and not value:
            pygame.mixer.stop()
        elif key == 'music_enabled' and not value:
            pygame.mixer.music.stop()
    
    def toggle_fullscreen(self):
        """Toggle fullscreen mode."""
        if not self.screen:
            return
        
        self.settings['fullscreen'] = not self.settings['fullscreen']
        
        flags = pygame.DOUBLEBUF
        if self.settings['fullscreen']:
            flags |= pygame.FULLSCREEN
        
        self.screen = pygame.display.set_mode((self.width, self.height), flags)
    
    def get_fps(self) -> float:
        """Get current FPS."""
        return self.clock.get_fps()
    
    def cleanup(self):
        """Clean up the game engine."""
        if self.initialized:
            pygame.mixer.quit()
            pygame.quit()
            self.initialized = False