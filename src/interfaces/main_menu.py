"""
Main menu interface for the game.
"""

import pygame
from typing import List, Optional, Callable
from enum import Enum
from src.entities.game_entities import GameMode, Game
from src.infrastructure.game_engine import GameEngine
from src.infrastructure.asset_manager import AssetManager


class MenuState(Enum):
    """Menu states."""
    MAIN = "main"
    MODE_SELECT = "mode_select"
    SETTINGS = "settings"
    HIGH_SCORES = "high_scores"


class Button:
    """UI Button class."""
    
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 callback: Callable = None, font: pygame.font.Font = None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.font = font or pygame.font.Font(None, 36)
        self.is_hovered = False
        
        # Colors
        self.normal_color = (100, 100, 100)
        self.hover_color = (150, 150, 150)
        self.text_color = (255, 255, 255)
        
    def update(self, mouse_pos: tuple):
        """Update button state."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def handle_click(self, mouse_pos: tuple) -> bool:
        """Handle mouse click."""
        if self.rect.collidepoint(mouse_pos) and self.callback:
            self.callback()
            return True
        return False
    
    def render(self, screen: pygame.Surface):
        """Render the button."""
        color = self.hover_color if self.is_hovered else self.normal_color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, (255, 255, 255), self.rect, 2)
        
        # Render text
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class MainMenu:
    """Main menu system."""
    
    def __init__(self, game_engine: GameEngine, asset_manager: AssetManager):
        self.game_engine = game_engine
        self.asset_manager = asset_manager
        self.state = MenuState.MAIN
        self.running = False
        
        # Initialize game engine
        self.game_engine.initialize()
        self.screen = self.game_engine.get_screen()
        
        # Load assets
        self.asset_manager.load_game_assets()
        
        # UI elements
        self.buttons: List[Button] = []
        self.current_game: Optional[Game] = None
        
        # Create menus
        self._create_main_menu()
        
        # Background
        self.background_image = self.asset_manager.get_image('background_menu')
        
        # Play menu music
        self.asset_manager.play_music('menu_music', volume=0.5)
    
    def run(self):
        """Run the main menu loop."""
        self.running = True
        clock = pygame.time.Clock()
        
        while self.running:
            self._handle_events()
            self._update()
            self._render()
            clock.tick(60)
    
    def _handle_events(self):
        """Handle menu events."""
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state != MenuState.MAIN:
                        self._go_to_main_menu()
                    else:
                        self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    for button in self.buttons:
                        if button.handle_click(mouse_pos):
                            break
        
        # Update button hover states
        for button in self.buttons:
            button.update(mouse_pos)
    
    def _update(self):
        """Update menu state."""
        pass
    
    def _render(self):
        """Render the menu."""
        # Clear screen
        self.screen.fill((50, 50, 100))
        
        # Render background
        if self.background_image:
            # Scale background to fit screen
            bg_scaled = pygame.transform.scale(self.background_image, 
                                             (self.screen.get_width(), self.screen.get_height()))
            self.screen.blit(bg_scaled, (0, 0))
        
        # Render current menu
        if self.state == MenuState.MAIN:
            self._render_main_menu()
        elif self.state == MenuState.MODE_SELECT:
            self._render_mode_select()
        elif self.state == MenuState.SETTINGS:
            self._render_settings()
        elif self.state == MenuState.HIGH_SCORES:
            self._render_high_scores()
        
        # Render buttons
        for button in self.buttons:
            button.render(self.screen)
        
        pygame.display.flip()
    
    def _create_main_menu(self):
        """Create main menu buttons."""
        self.buttons.clear()
        
        center_x = self.screen.get_width() // 2
        start_y = self.screen.get_height() // 2 - 100
        button_width = 200
        button_height = 50
        button_spacing = 70
        
        # Play button
        play_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height,
            "PLAY", self._show_mode_select
        )
        self.buttons.append(play_button)
        
        # High Scores button
        scores_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height,
            "HIGH SCORES", self._show_high_scores
        )
        self.buttons.append(scores_button)
        
        # Settings button
        settings_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 2,
            button_width, button_height,
            "SETTINGS", self._show_settings
        )
        self.buttons.append(settings_button)
        
        # Quit button
        quit_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 3,
            button_width, button_height,
            "QUIT", self._quit_game
        )
        self.buttons.append(quit_button)
    
    def _create_mode_select_menu(self):
        """Create mode selection menu."""
        self.buttons.clear()
        
        center_x = self.screen.get_width() // 2
        start_y = self.screen.get_height() // 2 - 120
        button_width = 250
        button_height = 50
        button_spacing = 70
        
        # Solo Personal Best
        solo_button = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height,
            "SOLO PERSONAL BEST", lambda: self._start_game(GameMode.SOLO_PERSONAL_BEST)
        )
        self.buttons.append(solo_button)
        
        # Rush Multiplayer
        multiplayer_button = Button(
            center_x - button_width // 2, start_y + button_spacing,
            button_width, button_height,
            "RUSH MULTIPLAYER", lambda: self._start_game(GameMode.RUSH_MULTIPLAYER)
        )
        self.buttons.append(multiplayer_button)
        
        # Rush AI
        ai_button = Button(
            center_x - button_width // 2, start_y + button_spacing * 2,
            button_width, button_height,
            "RUSH AI", lambda: self._start_game(GameMode.RUSH_AI)
        )
        self.buttons.append(ai_button)
        
        # Back button
        back_button = Button(
            center_x - 100, start_y + button_spacing * 3,
            200, button_height,
            "BACK", self._go_to_main_menu
        )
        self.buttons.append(back_button)
    
    def _render_main_menu(self):
        """Render main menu."""
        # Title
        font = self.asset_manager.get_font('large')
        if font:
            title_text = font.render("AIGL", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(self.screen.get_width() // 2, 150))
            self.screen.blit(title_text, title_rect)
            
            subtitle_font = self.asset_manager.get_font('default')
            if subtitle_font:
                subtitle_text = subtitle_font.render("A Doodle Jump Game", True, (200, 200, 200))
                subtitle_rect = subtitle_text.get_rect(center=(self.screen.get_width() // 2, 200))
                self.screen.blit(subtitle_text, subtitle_rect)
    
    def _render_mode_select(self):
        """Render mode selection menu."""
        font = self.asset_manager.get_font('large')
        if font:
            title_text = font.render("SELECT GAME MODE", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(self.screen.get_width() // 2, 150))
            self.screen.blit(title_text, title_rect)
    
    def _render_settings(self):
        """Render settings menu."""
        font = self.asset_manager.get_font('large')
        if font:
            title_text = font.render("SETTINGS", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(self.screen.get_width() // 2, 150))
            self.screen.blit(title_text, title_rect)
        
        # Display current settings
        settings_font = self.asset_manager.get_font('default')
        if settings_font:
            y_offset = 250
            settings_text = [
                f"Sound: {'ON' if self.game_engine.get_setting('sound_enabled', True) else 'OFF'}",
                f"Music: {'ON' if self.game_engine.get_setting('music_enabled', True) else 'OFF'}",
                f"Fullscreen: {'ON' if self.game_engine.get_setting('fullscreen', False) else 'OFF'}"
            ]
            
            for text in settings_text:
                text_surface = settings_font.render(text, True, (255, 255, 255))
                text_rect = text_surface.get_rect(center=(self.screen.get_width() // 2, y_offset))
                self.screen.blit(text_surface, text_rect)
                y_offset += 40
    
    def _render_high_scores(self):
        """Render high scores menu."""
        font = self.asset_manager.get_font('large')
        if font:
            title_text = font.render("HIGH SCORES", True, (255, 255, 255))
            title_rect = title_text.get_rect(center=(self.screen.get_width() // 2, 150))
            self.screen.blit(title_text, title_rect)
        
        # This would display actual high scores from a score system
        scores_font = self.asset_manager.get_font('default')
        if scores_font:
            placeholder_text = scores_font.render("No scores yet!", True, (200, 200, 200))
            placeholder_rect = placeholder_text.get_rect(center=(self.screen.get_width() // 2, 300))
            self.screen.blit(placeholder_text, placeholder_rect)
    
    def _show_mode_select(self):
        """Show mode selection menu."""
        self.state = MenuState.MODE_SELECT
        self._create_mode_select_menu()
    
    def _show_settings(self):
        """Show settings menu."""
        self.state = MenuState.SETTINGS
        self._create_settings_menu()
    
    def _show_high_scores(self):
        """Show high scores menu."""
        self.state = MenuState.HIGH_SCORES
        self._create_high_scores_menu()
    
    def _go_to_main_menu(self):
        """Go back to main menu."""
        self.state = MenuState.MAIN
        self._create_main_menu()
    
    def _create_settings_menu(self):
        """Create settings menu buttons."""
        self.buttons.clear()
        
        center_x = self.screen.get_width() // 2
        start_y = 350
        button_height = 40
        button_spacing = 50
        
        # Back button
        back_button = Button(
            center_x - 100, start_y + button_spacing * 2,
            200, button_height,
            "BACK", self._go_to_main_menu
        )
        self.buttons.append(back_button)
    
    def _create_high_scores_menu(self):
        """Create high scores menu buttons."""
        self.buttons.clear()
        
        center_x = self.screen.get_width() // 2
        button_height = 40
        
        # Back button
        back_button = Button(
            center_x - 100, self.screen.get_height() - 100,
            200, button_height,
            "BACK", self._go_to_main_menu
        )
        self.buttons.append(back_button)
    
    def _start_game(self, mode: GameMode):
        """Start a game with the specified mode."""
        # Stop menu music
        self.asset_manager.stop_music()
        
        # Create and start game
        from src.interfaces.game_controller import GameController
        
        game_controller = GameController(self.game_engine, self.asset_manager)
        game_controller.start_new_game(mode)
        
        # Return to menu after game ends
        self.asset_manager.play_music('menu_music', volume=0.5)
        self._go_to_main_menu()
    
    def _quit_game(self):
        """Quit the game."""
        self.running = False