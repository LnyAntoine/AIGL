"""
Game controller that integrates all game systems.
"""

import pygame
from typing import Optional
from src.entities.game_entities import Game, GameMode, GameState
from src.infrastructure.game_engine import GameEngine
from src.infrastructure.asset_manager import AssetManager
from src.infrastructure.input_handler import InputHandler, InputAction
from src.infrastructure.physics_system import PhysicsSystem
from src.infrastructure.renderer import GameRenderer
from src.interfaces.pause_menu import PauseMenu
from src.use_cases.player_movement import PlayerMovementController, CameraController
from src.use_cases.map_generation import MapGenerator
from src.use_cases.ai_behavior import AIController
from src.use_cases.game_modes import GameModeController, ScoreSystem


class GameController:
    """Main game controller that coordinates all systems."""
    
    def __init__(self, game_engine: GameEngine, asset_manager: AssetManager):
        self.game_engine = game_engine
        self.asset_manager = asset_manager
        
        # Core systems
        self.input_handler = InputHandler()
        self.physics_system = PhysicsSystem()
        self.renderer = GameRenderer(game_engine.get_screen(), asset_manager)
        
        # Game systems
        self.map_generator = MapGenerator()
        self.ai_controller = AIController(self.physics_system)
        self.player_movement = PlayerMovementController(self.input_handler, self.physics_system)
        self.camera_controller = CameraController()
        self.game_mode_controller = GameModeController(
            self.map_generator, self.ai_controller, self.physics_system
        )
        self.score_system = ScoreSystem()
        
        # Current game
        self.current_game: Optional[Game] = None
        
        # Pause menu
        self.pause_menu: Optional[PauseMenu] = None
        
        # Setup input callbacks
        self._setup_input_callbacks()
    
    def start_new_game(self, mode: GameMode):
        """Start a new game with the specified mode."""
        # Stop any existing game music
        self.asset_manager.stop_music()
        
        # Create new game
        self.current_game = self.game_engine.create_game(mode)
        
        # Initialize game mode
        self.game_mode_controller.initialize_game_mode(self.current_game)
        
        # Start the game
        self.current_game.start_game()
        
        # Start game music
        self.asset_manager.play_music('game_music1', volume=0.6)
        
        # Run game loop
        self._run_game_loop()
    
    def _run_game_loop(self):
        """Run the main game loop."""
        if not self.current_game:
            return
        
        clock = pygame.time.Clock()
        running = True
        
        while running and self.current_game.state in [GameState.PLAYING, GameState.PAUSED]:
            delta_time = clock.tick(60) / 1000.0  # Convert to seconds
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                
                # Handle pause menu events if paused
                if self.current_game.state == GameState.PAUSED and self.pause_menu:
                    action = self.pause_menu.handle_event(event)
                    if action == "resume":
                        self.resume_game()
                        continue
                    elif action == "restart":
                        self.restart_game()
                        return  # Exit current game loop to restart
                    elif action == "quit":
                        running = False
                        break
                
                # Let input handler process events (for normal gameplay)
                if self.current_game.state == GameState.PLAYING:
                    self.input_handler.handle_event(event)
            
            if not running:
                break
            
            # Update game systems
            self._update_game_systems(delta_time)
            
            # Render game
            self._render_game(delta_time)
        
        # Show end game screen if needed
        if self.current_game.state in [GameState.GAME_OVER, GameState.FINISHED]:
            self._show_end_game_screen()
    
    def _update_game_systems(self, delta_time: float):
        """Update all game systems."""
        if not self.current_game:
            return
            
        # Only update game logic if playing, not paused
        if self.current_game.state == GameState.PLAYING:
            # Update player movement
            self.player_movement.update_player_movement(self.current_game, delta_time)
            
            # Update camera
            self.camera_controller.update_camera(self.current_game, delta_time)
            
            # Update game mode specific logic
            self.game_mode_controller.update_game_mode(self.current_game, delta_time)
            
            # Update scores
            self.score_system.update_scores(self.current_game)
            
            # Update game entities
            self.current_game.update(delta_time)
            
            # Update platforms (for moving platforms)
            for platform in self.current_game.platforms:
                platform.update(delta_time)
        
        # Always update input handler to capture pause/unpause
        self.input_handler.update()
    
    def _render_game(self, delta_time: float):
        """Render the game."""
        if not self.current_game:
            return
        
        # Always render the game state
        self.renderer.render_game(self.current_game, delta_time)
        
        # Render pause menu overlay if paused
        if self.current_game.state == GameState.PAUSED and self.pause_menu:
            screen = self.game_engine.get_screen()
            if screen:
                self.pause_menu.render(screen)
        
        pygame.display.flip()
    
    def _show_end_game_screen(self):
        """Show end game screen with results."""
        if not self.current_game:
            return
        
        clock = pygame.time.Clock()
        showing_results = True
        
        while showing_results:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    showing_results = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in [pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE]:
                        showing_results = False
            
            # Render game with overlay
            self.renderer.render_game(self.current_game, 0)
            
            # Add instructions
            font = self.asset_manager.get_font('default')
            if font:
                instruction_text = font.render("Press ESC, ENTER, or SPACE to continue", 
                                             True, (255, 255, 255))
                text_rect = instruction_text.get_rect(
                    center=(self.game_engine.width // 2, self.game_engine.height - 50)
                )
                self.game_engine.get_screen().blit(instruction_text, text_rect)
            
            pygame.display.flip()
            clock.tick(60)
        
        # Save high score if applicable
        self._save_high_score()
    
    def _save_high_score(self):
        """Save high score if it qualifies."""
        if not self.current_game:
            return
        
        leaderboard_entry = self.game_mode_controller.get_leaderboard_entry(self.current_game)
        if leaderboard_entry:
            mode_key = self.current_game.mode.value
            score = leaderboard_entry.get('score', leaderboard_entry.get('height', 0))
            
            if self.score_system.is_high_score(mode_key, score):
                self.score_system.add_high_score(mode_key, leaderboard_entry)
    
    def _setup_input_callbacks(self):
        """Setup input callbacks for game controls."""
        # Register pause callback
        self.input_handler.register_callback(
            InputAction.PAUSE, 
            self._toggle_pause
        )
    
    def _toggle_pause(self):
        """Toggle game pause state."""
        if not self.current_game:
            return
            
        if self.current_game.state == GameState.PLAYING:
            self.pause_game()
        elif self.current_game.state == GameState.PAUSED:
            self.resume_game()
    
    def pause_game(self):
        """Pause the current game."""
        if self.current_game:
            self.game_mode_controller.pause_game(self.current_game)
            # Create pause menu if it doesn't exist
            if not self.pause_menu:
                self.pause_menu = PauseMenu(
                    self.game_engine.width, 
                    self.game_engine.height, 
                    self.asset_manager
                )
                # Set up callbacks
                self.pause_menu.on_resume = lambda: self.resume_game()
                self.pause_menu.on_restart = lambda: self.restart_game()
                self.pause_menu.on_quit = lambda: self.end_game()
    
    def resume_game(self):
        """Resume the current game."""
        if self.current_game:
            self.game_mode_controller.resume_game(self.current_game)
    
    def restart_game(self):
        """Restart the current game."""
        if self.current_game:
            self.game_mode_controller.restart_game(self.current_game)
    
    def end_game(self):
        """End the current game."""
        if self.current_game:
            self.current_game.end_game()
    
    def get_current_game_info(self) -> dict:
        """Get information about the current game."""
        if not self.current_game:
            return {}
        
        return self.game_mode_controller.get_game_mode_info(self.current_game)
    
    def cleanup(self):
        """Cleanup game resources."""
        if self.current_game:
            self.asset_manager.stop_music()
        
        self.current_game = None