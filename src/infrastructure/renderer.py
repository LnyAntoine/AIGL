"""
Rendering system for the game graphics.
"""

import pygame
from typing import List, Optional
from src.entities.game_entities import Game, Player, Platform, PlatformType, GameState, GameMode
from src.infrastructure.asset_manager import AssetManager
from src.use_cases.player_movement import PlayerAnimationController


class GameRenderer:
    """Main renderer for the game."""
    
    def __init__(self, screen: pygame.Surface, asset_manager: AssetManager):
        self.screen = screen
        self.asset_manager = asset_manager
        self.screen_width = screen.get_width()
        self.screen_height = screen.get_height()
        
        # Animation controller
        self.animation_controller = PlayerAnimationController()
        
        # Colors
        self.colors = {
            'sky': (135, 206, 235),
            'platform_normal': (139, 69, 19),
            'platform_breakable': (205, 133, 63),
            'platform_moving': (72, 61, 139),
            'platform_spring': (50, 205, 50),
            'player1': (255, 100, 100),
            'player2': (100, 100, 255),
            'text': (255, 255, 255),
            'ui_background': (0, 0, 0, 128)
        }
        
        # UI elements
        self.font = asset_manager.get_font('default')
        self.large_font = asset_manager.get_font('large')
        self.small_font = asset_manager.get_font('small')
    
    def render_game(self, game: Game, delta_time: float):
        """Render the complete game."""
        # Update animations
        self.animation_controller.update_animations(game.players, delta_time)
        
        # Only use split-screen for human vs human multiplayer
        if game.mode == GameMode.RUSH_MULTIPLAYER:
            self._render_split_screen(game)
        else:
            self._render_single_screen(game)
        
        # Render UI overlay
        self._render_ui_overlay(game)
        
        # Render game state overlays
        if game.state == GameState.PAUSED:
            self._render_pause_overlay()
        elif game.state == GameState.GAME_OVER:
            self._render_game_over_overlay(game)
        elif game.state == GameState.FINISHED:
            self._render_win_overlay(game)
    
    def _render_single_screen(self, game: Game):
        """Render game with single screen view."""
        # Clear screen with background
        self._render_background(game.camera_y)
        
        # Render platforms
        self._render_platforms(game.platforms, game.camera_y)
        
        # Render players
        for player in game.players:
            self._render_player(player, game.camera_y)
    
    def _render_split_screen(self, game: Game):
        """Render game with split screen for multiplayer."""
        if len(game.players) < 2:
            self._render_single_screen(game)
            return
        
        # Split screen vertically
        player1 = game.players[0]
        player2 = game.players[1]
        
        # Create surfaces for each player view
        split_width = self.screen_width // 2
        
        # Player 1 view (left side)
        self._render_player_view(game, player1, 0, 0, split_width, self.screen_height)
        
        # Render split line
        pygame.draw.line(self.screen, (255, 255, 255), 
                        (split_width, 0), (split_width, self.screen_height), 2)
        
        # Player 2 view (right side)
        self._render_player_view(game, player2, split_width, 0, split_width, self.screen_height)
    
    def _render_player_view(self, game: Game, focus_player: Player, x: int, y: int, width: int, height: int):
        """Render view focused on a specific player."""
        # Calculate camera position to center on this player
        # Center vertically
        camera_y = focus_player.position.y - height // 2
        # Center horizontally  
        camera_x = focus_player.position.x - width // 2
        
        # Create subsurface for this view
        view_rect = pygame.Rect(x, y, width, height)
        view_surface = self.screen.subsurface(view_rect)
        
        # Render background
        self._render_background_to_surface(view_surface, camera_y, width, height)
        
        # Render platforms
        self._render_platforms_to_surface(view_surface, game.platforms, camera_y, camera_x, width, height)
        
        # Render players
        for player in game.players:
            self._render_player_to_surface(view_surface, player, camera_y, camera_x, width, height)
    
    def _render_background(self, camera_y: float):
        """Render the background."""
        # Simple gradient background
        for y in range(self.screen_height):
            world_y = y + camera_y
            
            # Color varies with height
            t = max(0, min(1, (world_y + 2000) / 4000))  # Normalize height
            
            r = int(135 + (50 - 135) * t)  # Sky blue to darker blue
            g = int(206 + (50 - 206) * t)
            b = int(235 + (100 - 235) * t)
            
            color = (r, g, b)
            pygame.draw.line(self.screen, color, (0, y), (self.screen_width, y))
    
    def _render_background_to_surface(self, surface: pygame.Surface, camera_y: float, width: int, height: int):
        """Render background to a specific surface."""
        for y in range(height):
            world_y = y + camera_y
            
            t = max(0, min(1, (world_y + 2000) / 4000))
            
            r = int(135 + (50 - 135) * t)
            g = int(206 + (50 - 206) * t)
            b = int(235 + (100 - 235) * t)
            
            color = (r, g, b)
            pygame.draw.line(surface, color, (0, y), (width, y))
    
    def _render_platforms(self, platforms: List[Platform], camera_y: float):
        """Render all platforms."""
        for platform in platforms:
            self._render_platform(platform, camera_y)
    
    def _render_platforms_to_surface(self, surface: pygame.Surface, platforms: List[Platform], 
                                   camera_y: float, camera_x: float, width: int, height: int):
        """Render platforms to a specific surface."""
        for platform in platforms:
            # Check if platform is visible in this view
            screen_x = platform.position.x - camera_x
            screen_y = platform.position.y - camera_y
            if -50 <= screen_x <= width + 50 and -50 <= screen_y <= height + 50:
                self._render_platform_to_surface(surface, platform, camera_y, camera_x)
    
    def _render_platform(self, platform: Platform, camera_y: float):
        """Render a single platform."""
        if not platform.can_collide():
            return
        
        screen_x = platform.position.x
        screen_y = platform.position.y - camera_y
        
        # Skip if not visible
        if screen_y < -50 or screen_y > self.screen_height + 50:
            return
        
        # Choose color based on platform type
        color = self._get_platform_color(platform)
        
        # Render platform rectangle
        rect = pygame.Rect(screen_x, screen_y, platform.width, platform.height)
        pygame.draw.rect(self.screen, color, rect)
        
        # Add platform type indicators
        if platform.platform_type == PlatformType.MOVING:
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        elif platform.platform_type == PlatformType.SPRING:
            # Draw spring indicator
            center_x = screen_x + platform.width // 2
            pygame.draw.circle(self.screen, (255, 255, 255), (center_x, int(screen_y + 5)), 3)
    
    def _render_platform_to_surface(self, surface: pygame.Surface, platform: Platform, camera_y: float, camera_x: float):
        """Render platform to a specific surface."""
        if not platform.can_collide():
            return
        
        screen_x = platform.position.x - camera_x
        screen_y = platform.position.y - camera_y
        
        color = self._get_platform_color(platform)
        rect = pygame.Rect(screen_x, screen_y, platform.width, platform.height)
        pygame.draw.rect(surface, color, rect)
        
        if platform.platform_type == PlatformType.MOVING:
            pygame.draw.rect(surface, (255, 255, 255), rect, 2)
        elif platform.platform_type == PlatformType.SPRING:
            center_x = screen_x + platform.width // 2
            pygame.draw.circle(surface, (255, 255, 255), (center_x, int(screen_y + 5)), 3)
    
    def _get_platform_color(self, platform: Platform) -> tuple:
        """Get the color for a platform based on its type."""
        color_map = {
            PlatformType.NORMAL: self.colors['platform_normal'],
            PlatformType.BREAKABLE: self.colors['platform_breakable'],
            PlatformType.MOVING: self.colors['platform_moving'],
            PlatformType.SPRING: self.colors['platform_spring']
        }
        return color_map.get(platform.platform_type, self.colors['platform_normal'])
    
    def _render_player(self, player: Player, camera_y: float):
        """Render a single player."""
        screen_x = player.position.x
        screen_y = player.position.y - camera_y
        
        # Skip if not visible
        if screen_y < -100 or screen_y > self.screen_height + 100:
            return
        
        # Get player sprite or color
        sprite = self._get_player_sprite(player)
        if sprite:
            self.screen.blit(sprite, (screen_x, screen_y))
        else:
            # Fallback to colored rectangle
            color = self.colors['player1'] if player.player_id == 1 else self.colors['player2']
            rect = pygame.Rect(screen_x, screen_y, player.width, player.height)
            pygame.draw.rect(self.screen, color, rect)
        
        # Draw player ID
        if self.small_font:
            id_text = self.small_font.render(f"P{player.player_id}", True, self.colors['text'])
            self.screen.blit(id_text, (screen_x, screen_y - 20))
    
    def _render_player_to_surface(self, surface: pygame.Surface, player: Player, 
                                 camera_y: float, camera_x: float, width: int, height: int):
        """Render player to a specific surface."""
        screen_x = player.position.x - camera_x
        screen_y = player.position.y - camera_y
        
        # Check if player is visible in this view
        if screen_x < -100 or screen_x > width + 100 or screen_y < -100 or screen_y > height + 100:
            return
        
        sprite = self._get_player_sprite(player)
        if sprite:
            surface.blit(sprite, (screen_x, screen_y))
        else:
            color = self.colors['player1'] if player.player_id == 1 else self.colors['player2']
            rect = pygame.Rect(screen_x, screen_y, player.width, player.height)
            pygame.draw.rect(surface, color, rect)
        
        if self.small_font:
            id_text = self.small_font.render(f"P{player.player_id}", True, self.colors['text'])
            surface.blit(id_text, (screen_x, screen_y - 20))
    
    def _get_player_sprite(self, player: Player) -> Optional[pygame.Surface]:
        """Get the appropriate sprite for a player based on their state."""
        # For now, return None to use colored rectangles
        # This would be where you'd implement sprite animation
        current_frame = self.animation_controller.get_current_frame(player.player_id)
        
        # Map states to sprite names
        sprite_map = {
            "idle": "player_idle",
            "running": f"player_run{(current_frame % 2) + 1}",
            "jumping": "player_jump",
            "falling": "player_fall",
            "double_jumping": "player_jump"
        }
        
        sprite_name = sprite_map.get(player.state.value, "player_idle")
        return self.asset_manager.get_image(sprite_name)
    
    def _render_ui_overlay(self, game: Game):
        """Render UI overlay with score and game info."""
        if game.state != GameState.PLAYING:
            return
        
        # Create semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, 100))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        if game.mode == GameMode.SOLO_PERSONAL_BEST and game.players:
            self._render_solo_ui(game.players[0])
        elif game.mode in [GameMode.RUSH_MULTIPLAYER, GameMode.RUSH_AI]:
            self._render_race_ui(game)
    
    def _render_solo_ui(self, player: Player):
        """Render UI for solo mode."""
        if not self.font:
            return
        
        # Score
        score_text = self.font.render(f"Score: {player.score}", True, self.colors['text'])
        self.screen.blit(score_text, (10, 10))
        
        # Height
        height_text = self.font.render(f"Height: {int(player.max_height)}m", True, self.colors['text'])
        self.screen.blit(height_text, (10, 40))
    
    def _render_race_ui(self, game: Game):
        """Render UI for race modes."""
        if not self.font:
            return
        
        for i, player in enumerate(game.players):
            x_pos = 10 + (i * 200)
            
            # Player info
            player_text = self.font.render(f"Player {player.player_id}", True, self.colors['text'])
            self.screen.blit(player_text, (x_pos, 10))
            
            # Height
            height = int(-player.position.y)
            height_text = self.font.render(f"Height: {height}m", True, self.colors['text'])
            self.screen.blit(height_text, (x_pos, 40))
            
            # Progress bar
            progress = min(1.0, height / game.game_height_limit)
            bar_width = 150
            bar_height = 10
            
            # Background bar
            bar_rect = pygame.Rect(x_pos, 70, bar_width, bar_height)
            pygame.draw.rect(self.screen, (100, 100, 100), bar_rect)
            
            # Progress bar
            progress_rect = pygame.Rect(x_pos, 70, int(bar_width * progress), bar_height)
            color = self.colors['player1'] if player.player_id == 1 else self.colors['player2']
            pygame.draw.rect(self.screen, color, progress_rect)
    
    def _render_pause_overlay(self):
        """Render pause screen overlay."""
        # Semi-transparent background
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Pause text
        if self.large_font:
            pause_text = self.large_font.render("PAUSED", True, self.colors['text'])
            text_rect = pause_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 50))
            self.screen.blit(pause_text, text_rect)
        
        if self.font:
            resume_text = self.font.render("Press ESC to resume", True, self.colors['text'])
            text_rect = resume_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 20))
            self.screen.blit(resume_text, text_rect)
    
    def _render_game_over_overlay(self, game: Game):
        """Render game over screen."""
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        if self.large_font:
            game_over_text = self.large_font.render("GAME OVER", True, (255, 100, 100))
            text_rect = game_over_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 100))
            self.screen.blit(game_over_text, text_rect)
        
        # Show final score
        if game.mode == GameMode.SOLO_PERSONAL_BEST and game.players and self.font:
            player = game.players[0]
            score_text = self.font.render(f"Final Score: {player.score}", True, self.colors['text'])
            text_rect = score_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 50))
            self.screen.blit(score_text, text_rect)
            
            height_text = self.font.render(f"Max Height: {int(player.max_height)}m", True, self.colors['text'])
            text_rect = height_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 20))
            self.screen.blit(height_text, text_rect)
    
    def _render_win_overlay(self, game: Game):
        """Render win screen for race modes."""
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        if self.large_font and game.winner:
            win_text = self.large_font.render(f"Player {game.winner.player_id} Wins!", True, (100, 255, 100))
            text_rect = win_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
            self.screen.blit(win_text, text_rect)