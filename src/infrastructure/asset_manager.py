"""
Asset manager for loading and managing game assets.
"""

import pygame
from typing import Dict, Optional, List
from pathlib import Path


class AssetManager:
    """Manages loading and caching of game assets."""
    
    def __init__(self):
        self.images: Dict[str, pygame.Surface] = {}
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.music: Dict[str, str] = {}  # Store file paths for music
        self.fonts: Dict[str, pygame.font.Font] = {}
        
        # Volume settings
        self.music_volume = 0.7
        self.sfx_volume = 1.0
        
        # Asset paths
        self.assets_path = Path("ressources/assets")
        self.sounds_path = Path("ressources/sound")
        
        # Load default assets
        self._load_default_assets()
    
    def _load_default_assets(self):
        """Load default assets that are always needed."""
        try:
            # Load default font
            self.fonts['default'] = pygame.font.Font(None, 36)
            self.fonts['large'] = pygame.font.Font(None, 48)
            self.fonts['small'] = pygame.font.Font(None, 24)
            
        except Exception as e:
            print(f"Warning: Could not load default assets: {e}")
    
    def load_image(self, name: str, path: str, scale: Optional[tuple] = None) -> Optional[pygame.Surface]:
        """Load an image asset."""
        if name in self.images:
            return self.images[name]
        
        try:
            full_path = self.assets_path / path
            if not full_path.exists():
                print(f"Warning: Image file not found: {full_path}")
                # Create a placeholder surface
                surface = pygame.Surface((32, 32))
                surface.fill((255, 0, 255))  # Magenta placeholder
                self.images[name] = surface
                return surface
            
            image = pygame.image.load(str(full_path)).convert_alpha()
            
            if scale:
                image = pygame.transform.scale(image, scale)
            
            self.images[name] = image
            return image
            
        except Exception as e:
            print(f"Error loading image {name} from {path}: {e}")
            # Create a placeholder surface
            surface = pygame.Surface((32, 32))
            surface.fill((255, 0, 255))  # Magenta placeholder
            self.images[name] = surface
            return surface
    
    def load_sound(self, name: str, path: str) -> Optional[pygame.mixer.Sound]:
        """Load a sound asset."""
        if name in self.sounds:
            return self.sounds[name]
        
        try:
            full_path = self.sounds_path / path
            if not full_path.exists():
                print(f"Warning: Sound file not found: {full_path}")
                return None
            
            sound = pygame.mixer.Sound(str(full_path))
            self.sounds[name] = sound
            return sound
            
        except Exception as e:
            print(f"Error loading sound {name} from {path}: {e}")
            return None
    
    def load_music(self, name: str, path: str) -> bool:
        """Load music asset (stores path for pygame.mixer.music)."""
        try:
            full_path = self.sounds_path / path
            if not full_path.exists():
                print(f"Warning: Music file not found: {full_path}")
                return False
            
            self.music[name] = str(full_path)
            return True
            
        except Exception as e:
            print(f"Error loading music {name} from {path}: {e}")
            return False
    
    def get_image(self, name: str) -> Optional[pygame.Surface]:
        """Get a loaded image asset."""
        return self.images.get(name)
    
    def get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """Get a loaded sound asset."""
        return self.sounds.get(name)
    
    def get_font(self, name: str = 'default') -> Optional[pygame.font.Font]:
        """Get a loaded font."""
        return self.fonts.get(name)
    
    def play_sound(self, name: str, volume: Optional[float] = None):
        """Play a sound effect."""
        sound = self.get_sound(name)
        if sound:
            effective_volume = (volume or 1.0) * self.sfx_volume
            sound.set_volume(effective_volume)
            sound.play()
    
    def play_music(self, name: str, loops: int = -1, volume: Optional[float] = None):
        """Play background music."""
        music_path = self.music.get(name)
        if music_path:
            try:
                pygame.mixer.music.load(music_path)
                effective_volume = (volume or 1.0) * self.music_volume
                pygame.mixer.music.set_volume(effective_volume)
                pygame.mixer.music.play(loops)
            except Exception as e:
                print(f"Error playing music {name}: {e}")
    
    def stop_music(self):
        """Stop background music."""
        pygame.mixer.music.stop()
    
    def get_music_volume(self) -> float:
        """Get current music volume (0.0 to 1.0)."""
        return self.music_volume
    
    def set_music_volume(self, volume: float):
        """Set music volume (0.0 to 1.0)."""
        self.music_volume = max(0.0, min(1.0, volume))
        # Update current playing music volume
        pygame.mixer.music.set_volume(self.music_volume)
    
    def get_sfx_volume(self) -> float:
        """Get current SFX volume (0.0 to 1.0)."""
        return self.sfx_volume
    
    def set_sfx_volume(self, volume: float):
        """Set SFX volume (0.0 to 1.0)."""
        self.sfx_volume = max(0.0, min(1.0, volume))
    
    def load_game_assets(self):
        """Load all game-specific assets."""
        # Load player sprites
        self.load_image('player_idle', 'knight/run/run1.png', (32, 48))
        self.load_image('player_run1', 'knight/run/run1.png', (32, 48))
        self.load_image('player_run2', 'knight/run/run2.png', (32, 48))
        self.load_image('player_jump', 'knight/jump/jump1.png', (32, 48))
        self.load_image('player_fall', 'knight/fall/fall1.png', (32, 48))
        
        # Load platform sprites
        self.load_image('platform_normal', 'platforms.png')
        
        # Load UI elements
        self.load_image('btn_background_green', 'btn/btn_background_green.png')
        self.load_image('btn_bg_orange', 'btn/btn_bg_orange.png')
        self.load_image('btn_quit', 'btn/btn_quit.png')
        
        # Load backgrounds
        self.load_image('background_menu', 'Stone_Walls/background_start.jpeg')
        self.load_image('background_game1', 'Stone_Walls/Castle10.png')
        self.load_image('background_game2', 'Stone_Walls/Castle11.png')
        
        # Load sounds
        self.load_sound('jump_landing', 'jumplanding_sound_effect.mp3')
        
        # Load music
        self.load_music('menu_music', 'Sketchbook 2024-02-07.ogg')
        self.load_music('game_music1', 'Sketchbook 2024-05-22.ogg')
        self.load_music('game_music2', 'Sketchbook 2024-12-05.ogg')
    
    def get_animation_frames(self, base_name: str, count: int) -> List[pygame.Surface]:
        """Get multiple animation frames."""
        frames = []
        for i in range(1, count + 1):
            frame_name = f"{base_name}{i}"
            frame = self.get_image(frame_name)
            if frame:
                frames.append(frame)
        return frames
    
    def cleanup(self):
        """Clean up loaded assets."""
        self.images.clear()
        self.sounds.clear()
        self.music.clear()
        pygame.mixer.quit()