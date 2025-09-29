"""
Core game entities for the AIGL game.
"""

import pygame
from typing import Tuple, List, Optional
from enum import Enum


class Vector2D:
    """2D vector for position and velocity calculations."""
    
    def __init__(self, x: float = 0, y: float = 0):
        self.x = x
        self.y = y
    
    def __add__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Vector2D') -> 'Vector2D':
        return Vector2D(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float) -> 'Vector2D':
        return Vector2D(self.x * scalar, self.y * scalar)
    
    def __repr__(self):
        return f"Vector2D({self.x}, {self.y})"
    
    def to_tuple(self) -> Tuple[float, float]:
        return (self.x, self.y)


class PlatformType(Enum):
    """Types of platforms in the game."""
    NORMAL = "normal"
    MOVING = "moving"
    SPRING = "spring"
    FINISH_LINE = "finish_line"


class Platform:
    """Platform entity for the game."""
    
    def __init__(self, position: Vector2D, width: int = 100, height: int = 20, 
                 platform_type: PlatformType = PlatformType.NORMAL):
        self.position = position
        self.width = width
        self.height = height
        self.platform_type = platform_type
        self.velocity = Vector2D(0, 0)  # For moving platforms
        self.bounce_strength = 1.5 if platform_type == PlatformType.SPRING else 1.0
        
        # Movement bounds for moving platforms (left, right)
        self.move_bounds: Optional[Tuple[float, float]] = None
        
        # Visual effects for finish line
        if platform_type == PlatformType.FINISH_LINE:
            self.effect_timer = 0.0
            self.glow_intensity = 0.0
            self.particle_timer = 0.0
        
    @property
    def rect(self) -> pygame.Rect:
        """Get the platform's collision rectangle."""
        return pygame.Rect(self.position.x, self.position.y, self.width, self.height)
    
    def update(self, delta_time: float):
        """Update platform state."""
        if self.platform_type == PlatformType.MOVING:
            self.position = self.position + self.velocity * delta_time
            
            # Handle movement bounds for moving platforms
            if self.move_bounds and self.velocity.x != 0:
                left_bound, right_bound = self.move_bounds
                if (self.position.x <= left_bound and self.velocity.x < 0) or \
                   (self.position.x + self.width >= right_bound and self.velocity.x > 0):
                    # Reverse direction when hitting bounds
                    self.velocity.x = -self.velocity.x
                    
                    # Ensure platform stays within bounds
                    if self.position.x < left_bound:
                        self.position.x = left_bound
                    elif self.position.x + self.width > right_bound:
                        self.position.x = right_bound - self.width
            
        elif self.platform_type == PlatformType.FINISH_LINE:
            # Update finish line visual effects
            import math
            self.effect_timer += delta_time
            self.particle_timer += delta_time
            
            # Pulsing glow effect
            self.glow_intensity = 0.5 + 0.5 * math.sin(self.effect_timer * 3.0)
            
            # Reset particle timer for continuous effects
            if self.particle_timer > 0.5:
                self.particle_timer = 0.0
    
    def can_collide(self) -> bool:
        """Check if platform can be collided with."""
        return True
    
    def on_collision(self):
        """Handle collision with platform."""
        pass  # No special collision behavior for remaining platform types


class PlayerState(Enum):
    """Player states for animation and behavior."""
    IDLE = "idle"
    RUNNING = "running"
    JUMPING = "jumping"
    FALLING = "falling"
    DOUBLE_JUMPING = "double_jumping"


class Player:
    """Player entity for the game."""
    
    def __init__(self, position: Vector2D, player_id: int = 1):
        self.position = position
        self.velocity = Vector2D(0, 0)
        self.player_id = player_id
        self.state = PlayerState.IDLE
        
        # Physics constants
        self.gravity = 800.0
        self.jump_strength = -400.0
        self.double_jump_strength = -350.0
        self.move_speed = 200.0
        self.max_fall_speed = 600.0
        
        # Player dimensions
        self.width = 32
        self.height = 48
        
        # Game state
        self.is_grounded = False
        self.can_double_jump = False
        self.has_double_jumped = False
        self.score = 0
        self.max_height = 0
        self.initial_y = position.y  # Remember starting position for scoring
        self.spawn_platform: Optional[Platform] = None  # Reference to the spawn platform
        self.fall_limit = 300  # How far below spawn platform before respawn
        
    @property
    def rect(self) -> pygame.Rect:
        """Get the player's collision rectangle."""
        return pygame.Rect(self.position.x, self.position.y, self.width, self.height)
    
    def update(self, delta_time: float):
        """Update player physics and state."""
        # Apply gravity
        if not self.is_grounded:
            self.velocity.y += self.gravity * delta_time
            if self.velocity.y > self.max_fall_speed:
                self.velocity.y = self.max_fall_speed
        
        # Update position
        self.position = self.position + self.velocity * delta_time
        
        # Update state based on velocity
        if self.is_grounded:
            if abs(self.velocity.x) > 10:
                self.state = PlayerState.RUNNING
            else:
                self.state = PlayerState.IDLE
        else:
            if self.velocity.y < 0:
                self.state = PlayerState.DOUBLE_JUMPING if self.has_double_jumped else PlayerState.JUMPING
            else:
                self.state = PlayerState.FALLING
        
        # Update score based on height
        current_height = self.initial_y - self.position.y  # How far above starting position
        if current_height > self.max_height:
            self.max_height = current_height
            self.score = int(self.max_height / 10)  # 1 point per 10 pixels
    
    def move_left(self):
        """Move player left."""
        self.velocity.x = -self.move_speed
    
    def move_right(self):
        """Move player right."""
        self.velocity.x = self.move_speed
    
    def stop_horizontal_movement(self):
        """Stop horizontal movement."""
        self.velocity.x = 0
    
    def jump(self):
        """Make the player jump."""
        if self.is_grounded:
            self.velocity.y = self.jump_strength
            self.is_grounded = False
            self.can_double_jump = True
            self.has_double_jumped = False
    
    def double_jump(self):
        """Make the player double jump."""
        # Allow double jump if:
        # 1. Player is not grounded AND
        # 2. Has not already used double jump AND
        # 3. Either has can_double_jump from a previous jump OR is falling (allows "coyote jump")
        if (not self.is_grounded and 
            not self.has_double_jumped and 
            (self.can_double_jump or self.velocity.y > 0)):  # velocity.y > 0 means falling
            
            self.velocity.y = self.double_jump_strength
            self.can_double_jump = False
            self.has_double_jumped = True
    
    def land_on_platform(self, platform: Platform):
        """Handle landing on a platform."""
        self.is_grounded = True
        self.can_double_jump = False
        self.has_double_jumped = False
        self.velocity.y = 0
        
        # Apply platform-specific effects
        if platform.platform_type == PlatformType.SPRING:
            self.velocity.y = self.jump_strength * platform.bounce_strength
            self.is_grounded = False
            self.can_double_jump = True
        
        platform.on_collision()
    
    def check_fall_limit(self, platforms: List[Platform], game_mode: Optional['GameMode'] = None) -> bool:
        """Check if player has fallen too far below spawn platform. Returns True if player should be considered dead."""
        if not self.spawn_platform:
            return False  # No spawn platform set
            
        spawn_platform_bottom = self.spawn_platform.position.y + self.spawn_platform.height
        
        # Check if player has fallen too far below the spawn platform
        if self.position.y > spawn_platform_bottom + self.fall_limit:
            if game_mode and game_mode == GameMode.SOLO_PERSONAL_BEST:
                # In solo mode, end the game instead of respawning
                return True
            else:
                # In multiplayer/AI modes or if no game mode specified, respawn on the spawn platform
                if self.spawn_platform.can_collide():
                    self.position.x = self.spawn_platform.position.x + self.spawn_platform.width / 2 - self.width / 2
                    self.position.y = self.spawn_platform.position.y - self.height
                    self.velocity = Vector2D(0, 0)
                    self.is_grounded = True
                    self.can_double_jump = False
                    self.has_double_jumped = False
        return False


class GameState(Enum):
    """Game states."""
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    FINISHED = "finished"


class GameMode(Enum):
    """Game modes."""
    SOLO_PERSONAL_BEST = "solo_personal_best"
    RUSH_MULTIPLAYER = "rush_multiplayer"
    RUSH_AI = "rush_ai"


class Game:
    """Main game entity that manages game state."""
    
    def __init__(self, mode: GameMode = GameMode.SOLO_PERSONAL_BEST):
        self.mode = mode
        self.state = GameState.MENU
        self.players: List[Player] = []
        self.platforms: List[Platform] = []
        self.camera_y = 0
        self.game_height_limit = 10000  # For rush modes
        self.winner = None
        
        # Initialize players based on mode
        self._initialize_players()
    
    def _initialize_players(self):
        """Initialize players based on game mode."""
        if self.mode == GameMode.SOLO_PERSONAL_BEST:
            self.players = [Player(Vector2D(400, 480), 1)]  # Will be positioned on platform
        elif self.mode == GameMode.RUSH_MULTIPLAYER:
            self.players = [
                Player(Vector2D(200, 480), 1),  # Will be positioned on platform
                Player(Vector2D(600, 480), 2)   # Will be positioned on platform
            ]
        elif self.mode == GameMode.RUSH_AI:
            self.players = [
                Player(Vector2D(200, 480), 1),  # Will be positioned on platform
                Player(Vector2D(600, 480), 2)   # AI player - will be positioned on platform
            ]
    
    def position_players_on_platforms(self):
        """Position all players on starting platforms."""
        if not self.platforms:
            return
            
        # Find the spawn platform (lowest platform with highest Y value)
        spawn_platform = max(self.platforms, key=lambda p: p.position.y)
        
        # Ensure spawn platform can be collided with
        if not spawn_platform.can_collide():
            # Find the lowest collectable platform
            colliding_platforms = [p for p in self.platforms if p.can_collide()]
            if colliding_platforms:
                spawn_platform = max(colliding_platforms, key=lambda p: p.position.y)
            else:
                return  # No valid platforms
        
        for i, player in enumerate(self.players):
            # All players spawn on the same spawn platform but at different X positions
            if len(self.players) > 1:
                # Spread players across the spawn platform width
                platform_center = spawn_platform.position.x + spawn_platform.width / 2
                offset = (i - (len(self.players) - 1) / 2) * 60  # 60 pixel spacing
                player.position.x = platform_center + offset - player.width / 2
            else:
                # Single player: center on spawn platform
                player.position.x = spawn_platform.position.x + spawn_platform.width / 2 - player.width / 2
            
            # Position player on top of spawn platform
            player.position.y = spawn_platform.position.y - player.height
            player.spawn_platform = spawn_platform  # Store reference to spawn platform
            player.initial_y = player.position.y  # Update initial position for scoring
            player.velocity = Vector2D(0, 0)
            player.is_grounded = True
            player.can_double_jump = False
            player.has_double_jumped = False
    
    def start_game(self):
        """Start the game."""
        self.state = GameState.PLAYING
        for player in self.players:
            player.score = 0
            player.max_height = 0
    
    def pause_game(self):
        """Pause the game."""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
    
    def resume_game(self):
        """Resume the game."""
        if self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
    
    def end_game(self, winner: Optional[Player] = None):
        """End the game."""
        self.state = GameState.GAME_OVER if not winner else GameState.FINISHED
        self.winner = winner
    
    def update(self, delta_time: float):
        """Update game state."""
        if self.state != GameState.PLAYING:
            return
        
        # Update players
        for player in self.players:
            player.update(delta_time)
        
        # Update platforms
        for platform in self.platforms:
            platform.update(delta_time)
        
        # Check win conditions for rush modes
        if self.mode in [GameMode.RUSH_MULTIPLAYER, GameMode.RUSH_AI]:
            for player in self.players:
                # Check if player reached finish line platform
                for platform in self.platforms:
                    if platform.platform_type == PlatformType.FINISH_LINE:
                        # Check if player is on or very close to the finish line platform
                        player_bottom = player.position.y + player.height
                        platform_top = platform.position.y
                        platform_left = platform.position.x
                        platform_right = platform.position.x + platform.width
                        player_center_x = player.position.x + player.width / 2
                        
                        # Player wins if they're on top of the finish line platform
                        if (platform_top <= player_bottom <= platform_top + 10 and  # Close to platform top
                            platform_left <= player_center_x <= platform_right):  # Within platform width
                            self.end_game(player)
                            return
    
    def get_primary_player(self) -> Optional[Player]:
        """Get the primary player (for camera following)."""
        return self.players[0] if self.players else None