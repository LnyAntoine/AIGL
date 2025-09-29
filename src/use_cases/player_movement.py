"""
Player movement use case - handles player movement logic and input processing.
"""

from typing import List, Dict
from src.entities.game_entities import Player, Game, GameState
from src.infrastructure.input_handler import InputHandler
from src.infrastructure.physics_system import PhysicsSystem


class PlayerMovementController:
    """Controls player movement based on input and game state."""
    
    def __init__(self, input_handler: InputHandler, physics_system: PhysicsSystem):
        self.input_handler = input_handler
        self.physics_system = physics_system
    
    def update_player_movement(self, game: Game, delta_time: float):
        """Update movement for all players in the game."""
        if game.state != GameState.PLAYING:
            return
        
        for player in game.players:
            # Get input for this player
            player_input = self.input_handler.get_player_input(player.player_id)
            
            # Apply movement based on input
            self._apply_movement_input(player, player_input)
            
            # Update player physics
            player.update(delta_time)
            
            # Apply physics and collision detection
            player_should_die = self.physics_system.update_player_physics(
                player, game.platforms, delta_time, game.mode
            )
            
            # Check if player should die (fell too far in solo mode)
            if player_should_die:
                game.end_game()  # End the game instead of continuing
                return
            
            # Check if player is still in bounds
            if not self.physics_system.check_player_bounds(player, game.camera_y):
                self._handle_player_out_of_bounds(game, player)
    
    def _apply_movement_input(self, player: Player, player_input: Dict[str, bool]):
        """Apply input to player movement."""
        # Horizontal movement
        if player_input['left'] and not player_input['right']:
            player.move_left()
        elif player_input['right'] and not player_input['left']:
            player.move_right()
        else:
            player.stop_horizontal_movement()
        
        # Jumping
        if player_input['jump']:
            if player.is_grounded:
                player.jump()
            elif player.can_double_jump and not player.has_double_jumped:
                player.double_jump()
    
    def _handle_player_out_of_bounds(self, game: Game, player: Player):
        """Handle when a player goes out of bounds."""
        if game.mode.value == "solo_personal_best":
            # In solo mode, end the game
            game.end_game()
        else:
            # In multiplayer modes, the other player wins
            for other_player in game.players:
                if other_player != player:
                    game.end_game(other_player)
                    break


class CameraController:
    """Controls camera movement to follow players."""
    
    def __init__(self, screen_height: int = 600):
        self.screen_height = screen_height
        self.camera_smoothing = 0.1  # How smoothly the camera follows
        self.camera_offset = 200  # Offset from bottom of screen
    
    def update_camera(self, game: Game, delta_time: float):
        """Update camera position based on player positions."""
        if not game.players or game.state != GameState.PLAYING:
            return
        
        target_y = self._get_camera_target_y(game)
        
        # Smooth camera movement
        camera_diff = target_y - game.camera_y
        game.camera_y += camera_diff * self.camera_smoothing
    
    def _get_camera_target_y(self, game: Game) -> float:
        """Get the target Y position for the camera."""
        if game.mode.value == "solo_personal_best":
            # Follow the single player
            player = game.players[0]
            return player.position.y - self.screen_height + self.camera_offset
        
        elif game.mode.value in ["rush_multiplayer", "rush_ai"]:
            # Follow the highest player
            highest_player = min(game.players, key=lambda p: p.position.y)
            return highest_player.position.y - self.screen_height + self.camera_offset
        
        return game.camera_y
    
    def world_to_screen_y(self, world_y: float, camera_y: float) -> float:
        """Convert world Y coordinate to screen Y coordinate."""
        return world_y - camera_y
    
    def screen_to_world_y(self, screen_y: float, camera_y: float) -> float:
        """Convert screen Y coordinate to world Y coordinate."""
        return screen_y + camera_y


class PlayerAnimationController:
    """Controls player animations based on state."""
    
    def __init__(self):
        self.animation_timers = {}  # player_id -> timer
        self.animation_frames = {}  # player_id -> current_frame
    
    def update_animations(self, players: List[Player], delta_time: float):
        """Update animations for all players."""
        for player in players:
            self._update_player_animation(player, delta_time)
    
    def _update_player_animation(self, player: Player, delta_time: float):
        """Update animation for a single player."""
        player_id = player.player_id
        
        # Initialize timers if needed
        if player_id not in self.animation_timers:
            self.animation_timers[player_id] = 0
            self.animation_frames[player_id] = 0
        
        # Update animation timer
        self.animation_timers[player_id] += delta_time
        
        # Determine animation speed based on state
        animation_speed = self._get_animation_speed(player.state)
        
        if self.animation_timers[player_id] >= animation_speed:
            self.animation_timers[player_id] = 0
            self.animation_frames[player_id] = (self.animation_frames[player_id] + 1) % self._get_frame_count(player.state)
    
    def _get_animation_speed(self, state) -> float:
        """Get animation speed for a player state."""
        speed_map = {
            "idle": 0.5,
            "running": 0.1,
            "jumping": 0.2,
            "falling": 0.3,
            "double_jumping": 0.15
        }
        return speed_map.get(state.value, 0.2)
    
    def _get_frame_count(self, state) -> int:
        """Get number of animation frames for a player state."""
        frame_count_map = {
            "idle": 1,
            "running": 10,
            "jumping": 3,
            "falling": 2,
            "double_jumping": 3
        }
        return frame_count_map.get(state.value, 1)
    
    def get_current_frame(self, player_id: int) -> int:
        """Get the current animation frame for a player."""
        return self.animation_frames.get(player_id, 0)