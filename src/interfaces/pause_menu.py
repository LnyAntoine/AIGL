"""
Pause menu interface for the AIGL game.
"""

import pygame
from typing import Optional, Callable
from src.infrastructure.asset_manager import AssetManager


class VolumeSlider:
    """A volume control slider widget."""
    
    def __init__(self, x: int, y: int, width: int, height: int, initial_value: float = 0.5):
        self.rect = pygame.Rect(x, y, width, height)
        self.handle_width = 20
        self.handle_rect = pygame.Rect(
            x + int((width - self.handle_width) * initial_value), 
            y - 5, 
            self.handle_width, 
            height + 10
        )
        self.value = initial_value
        self.dragging = False
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events for the slider. Returns True if value changed."""
        old_value = self.value
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                if self.handle_rect.collidepoint(event.pos):
                    self.dragging = True
                    return False
                elif self.rect.collidepoint(event.pos):
                    # Click on track - jump to position
                    relative_x = event.pos[0] - self.rect.x
                    self.value = max(0, min(1, relative_x / (self.rect.width - self.handle_width)))
                    self._update_handle_position()
                    return True
                    
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False
                
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                relative_x = event.pos[0] - self.rect.x
                self.value = max(0, min(1, relative_x / (self.rect.width - self.handle_width)))
                self._update_handle_position()
                return old_value != self.value
                
        return False
        
    def _update_handle_position(self):
        """Update handle position based on current value."""
        self.handle_rect.x = self.rect.x + int((self.rect.width - self.handle_width) * self.value)
        
    def render(self, screen: pygame.Surface, color: tuple = (255, 255, 255), handle_color: tuple = (200, 200, 200)):
        """Render the slider."""
        # Draw track
        pygame.draw.rect(screen, color, self.rect, 2)
        
        # Draw handle
        pygame.draw.rect(screen, handle_color, self.handle_rect)
        
        # Draw fill
        fill_rect = pygame.Rect(
            self.rect.x, 
            self.rect.y, 
            int(self.rect.width * self.value), 
            self.rect.height
        )
        pygame.draw.rect(screen, (100, 150, 255), fill_rect)


class Button:
    """A clickable button widget."""
    
    def __init__(self, x: int, y: int, width: int, height: int, text: str):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.is_hovered = False
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events for the button. Returns True if clicked."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                return True
        return False
        
    def render(self, screen: pygame.Surface, font: pygame.font.Font, 
               normal_color: tuple = (255, 255, 255), 
               hover_color: tuple = (200, 200, 200),
               bg_color: tuple = (50, 50, 50)):
        """Render the button."""
        # Draw background
        color = hover_color if self.is_hovered else bg_color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, normal_color, self.rect, 2)
        
        # Draw text
        text_color = (0, 0, 0) if self.is_hovered else normal_color
        text_surface = font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class PauseMenu:
    """Pause menu interface."""
    
    def __init__(self, screen_width: int, screen_height: int, asset_manager: AssetManager):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.asset_manager = asset_manager
        
        # Menu dimensions
        menu_width = 400
        menu_height = 300
        menu_x = (screen_width - menu_width) // 2
        menu_y = (screen_height - menu_height) // 2
        
        # Create volume sliders
        self.music_slider = VolumeSlider(
            menu_x + 50, menu_y + 80, 300, 20, 
            asset_manager.get_music_volume()
        )
        self.sfx_slider = VolumeSlider(
            menu_x + 50, menu_y + 140, 300, 20,
            asset_manager.get_sfx_volume()
        )
        
        # Create buttons
        button_width = 120
        button_height = 40
        button_spacing = 10
        
        # Center buttons horizontally
        total_width = 3 * button_width + 2 * button_spacing
        button_start_x = menu_x + (menu_width - total_width) // 2
        button_y = menu_y + menu_height - 70
        
        self.resume_button = Button(button_start_x, button_y, button_width, button_height, "Resume")
        self.restart_button = Button(button_start_x + button_width + button_spacing, button_y, 
                                   button_width, button_height, "Restart")
        self.quit_button = Button(button_start_x + 2 * (button_width + button_spacing), button_y, 
                                 button_width, button_height, "Quit Game")
        
        # Menu background rect
        self.menu_rect = pygame.Rect(menu_x, menu_y, menu_width, menu_height)
        
        # Callbacks
        self.on_resume: Optional[Callable] = None
        self.on_restart: Optional[Callable] = None
        self.on_quit: Optional[Callable] = None
        
    def handle_event(self, event: pygame.event.Event) -> str:
        """Handle events for the pause menu. Returns action taken."""
        # Handle volume sliders
        if self.music_slider.handle_event(event):
            self.asset_manager.set_music_volume(self.music_slider.value)
            
        if self.sfx_slider.handle_event(event):
            self.asset_manager.set_sfx_volume(self.sfx_slider.value)
            
        # Handle buttons
        if self.resume_button.handle_event(event):
            if self.on_resume:
                self.on_resume()
            return "resume"
            
        if self.restart_button.handle_event(event):
            if self.on_restart:
                self.on_restart()
            return "restart"
            
        if self.quit_button.handle_event(event):
            if self.on_quit:
                self.on_quit()
            return "quit"
            
        # Handle keyboard shortcuts
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.on_resume:
                    self.on_resume()
                return "resume"
                
        return ""
        
    def render(self, screen: pygame.Surface):
        """Render the pause menu."""
        # Draw semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Draw menu background
        pygame.draw.rect(screen, (40, 40, 40), self.menu_rect)
        pygame.draw.rect(screen, (255, 255, 255), self.menu_rect, 3)
        
        # Get font
        font = self.asset_manager.get_font('default')
        if not font:
            font = pygame.font.Font(None, 36)
            
        # Draw title
        title_text = font.render("GAME PAUSED", True, (255, 255, 255))
        title_rect = title_text.get_rect(centerx=self.menu_rect.centerx, y=self.menu_rect.y + 20)
        screen.blit(title_text, title_rect)
        
        # Draw volume labels and sliders
        small_font = pygame.font.Font(None, 24)
        
        music_label = small_font.render("Music Volume:", True, (255, 255, 255))
        music_label_rect = music_label.get_rect(x=self.menu_rect.x + 50, y=self.menu_rect.y + 55)
        screen.blit(music_label, music_label_rect)
        
        sfx_label = small_font.render("SFX Volume:", True, (255, 255, 255))
        sfx_label_rect = sfx_label.get_rect(x=self.menu_rect.x + 50, y=self.menu_rect.y + 115)
        screen.blit(sfx_label, sfx_label_rect)
        
        # Draw volume percentage
        music_percent = small_font.render(f"{int(self.music_slider.value * 100)}%", True, (255, 255, 255))
        music_percent_rect = music_percent.get_rect(x=self.menu_rect.x + 360, y=self.menu_rect.y + 82)
        screen.blit(music_percent, music_percent_rect)
        
        sfx_percent = small_font.render(f"{int(self.sfx_slider.value * 100)}%", True, (255, 255, 255))
        sfx_percent_rect = sfx_percent.get_rect(x=self.menu_rect.x + 360, y=self.menu_rect.y + 142)
        screen.blit(sfx_percent, sfx_percent_rect)
        
        # Render sliders
        self.music_slider.render(screen)
        self.sfx_slider.render(screen)
        
        # Render buttons
        button_font = pygame.font.Font(None, 28)
        self.resume_button.render(screen, button_font)
        self.restart_button.render(screen, button_font)
        self.quit_button.render(screen, button_font)