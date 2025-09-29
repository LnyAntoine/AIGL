"""
Physics and collision detection system.
"""

import pygame
from typing import List, Optional
from src.entities.game_entities import Player, Platform, Vector2D, GameMode


class CollisionInfo:
    """Information about a collision."""
    
    def __init__(self, player: Player, platform: Platform, collision_side: str):
        self.player = player
        self.platform = platform
        self.collision_side = collision_side  # "top", "bottom", "left", "right"


class PhysicsSystem:
    """Handles physics calculations and collision detection."""
    
    def __init__(self):
        self.screen_width = 800
        self.screen_height = 600
        
        # World boundaries
        self.world_left = -200
        self.world_right = 1000
    
    def update_player_physics(self, player: Player, platforms: List[Platform], delta_time: float, game_mode: Optional[GameMode] = None) -> bool:
        """Update physics for a single player. Returns True if player should end the game."""
        # Apply horizontal movement bounds
        self._apply_horizontal_bounds(player)
        
        # Check for platform collisions
        collisions = self._check_platform_collisions(player, platforms)
        
        # Handle collisions
        for collision in collisions:
            self._handle_collision(collision)
        
        # Update grounded state
        self._update_grounded_state(player, platforms)
        
        # Check if player has fallen too far below spawn
        if game_mode:
            return player.check_fall_limit(platforms, game_mode)
        
        return False
    
    def _apply_horizontal_bounds(self, player: Player):
        """Keep player within horizontal world bounds."""
        if player.position.x < self.world_left:
            player.position.x = self.world_left
            player.velocity.x = 0
        elif player.position.x + player.width > self.world_right:
            player.position.x = self.world_right - player.width
            player.velocity.x = 0
    
    def _check_platform_collisions(self, player: Player, platforms: List[Platform]) -> List[CollisionInfo]:
        """Check for collisions between player and platforms."""
        collisions = []
        player_rect = player.rect
        
        for platform in platforms:
            if not platform.can_collide():
                continue
            
            platform_rect = platform.rect
            
            if player_rect.colliderect(platform_rect):
                # Only register collision if player is coming from above (falling onto platform)
                # or hitting from the sides
                collision_side = self._get_collision_side(player_rect, platform_rect)
                
                # Allow passing through platforms from below
                if collision_side == "bottom" and player.velocity.y < 0:
                    # Player is moving up from below - don't register collision
                    continue
                
                collisions.append(CollisionInfo(player, platform, collision_side))
        
        return collisions
    
    def _get_collision_side(self, player_rect: pygame.Rect, platform_rect: pygame.Rect) -> str:
        """Determine which side of the platform the player hit."""
        # Calculate overlaps
        left_overlap = player_rect.right - platform_rect.left
        right_overlap = platform_rect.right - player_rect.left
        top_overlap = player_rect.bottom - platform_rect.top
        bottom_overlap = platform_rect.bottom - player_rect.top
        
        # Find the minimum overlap to determine collision side
        min_overlap = min(left_overlap, right_overlap, top_overlap, bottom_overlap)
        
        # Determine collision side based on minimum overlap and relative positions
        if min_overlap == top_overlap:
            return "top"
        elif min_overlap == bottom_overlap:
            return "bottom"
        elif min_overlap == left_overlap:
            return "left"
        elif min_overlap == right_overlap:
            return "right"
        else:
            # Fallback: determine side based on center positions
            dx = abs(player_rect.centerx - platform_rect.centerx)
            dy = abs(player_rect.centery - platform_rect.centery)
            
            if dy > dx:
                return "top" if player_rect.centery > platform_rect.centery else "bottom"
            else:
                return "left" if player_rect.centerx < platform_rect.centerx else "right"
    
    def _handle_collision(self, collision: CollisionInfo):
        """Handle a collision between player and platform."""
        player = collision.player
        platform = collision.platform
        side = collision.collision_side
        
        platform_rect = platform.rect
        
        if side == "top":
            # Player landed on top of platform
            if player.velocity.y >= 0:  # Only if falling or stationary
                player.position.y = platform_rect.top - player.height
                player.land_on_platform(platform)
        
        elif side == "bottom":
            # Player hit platform from below - this should rarely happen now
            # due to collision filtering, but handle just in case
            if player.velocity.y < 0:
                player.position.y = platform_rect.bottom
                player.velocity.y = 0
        
        elif side == "left":
            # Player hit platform from the left
            player.position.x = platform_rect.left - player.width
            player.velocity.x = 0
        
        elif side == "right":
            # Player hit platform from the right
            player.position.x = platform_rect.right
            player.velocity.x = 0
    
    def _update_grounded_state(self, player: Player, platforms: List[Platform]):
        """Update whether the player is grounded."""
        # Create a slightly extended rectangle below the player
        ground_check_rect = pygame.Rect(
            player.position.x + 2,  # Slightly inset from edges
            player.position.y + player.height,
            player.width - 4,  # Slightly narrower
            5  # Small distance below player
        )
        
        player.is_grounded = False
        
        for platform in platforms:
            if not platform.can_collide():
                continue
            
            if ground_check_rect.colliderect(platform.rect):
                player.is_grounded = True
                break
    
    def check_player_bounds(self, player: Player, camera_y: float) -> bool:
        """Check if player is within game bounds."""
        # Check if player fell too far below camera
        if player.position.y > camera_y + self.screen_height + 200:
            return False
        
        return True
    
    def get_platforms_in_range(self, platforms: List[Platform], min_y: float, max_y: float) -> List[Platform]:
        """Get platforms within a Y range (for optimization)."""
        return [p for p in platforms if min_y <= p.position.y <= max_y]
    
    def predict_landing_position(self, player: Player, platforms: List[Platform], 
                               time_ahead: float = 2.0) -> Optional[Vector2D]:
        """Predict where the player will land given current trajectory."""
        if player.velocity.y <= 0:  # Not falling
            return None
        
        # Simulate forward in time
        sim_pos = Vector2D(player.position.x, player.position.y)
        sim_vel = Vector2D(player.velocity.x, player.velocity.y)
        
        dt = 0.016  # ~60 FPS simulation steps
        time_simulated = 0
        
        while time_simulated < time_ahead:
            # Apply gravity
            sim_vel.y += player.gravity * dt
            if sim_vel.y > player.max_fall_speed:
                sim_vel.y = player.max_fall_speed
            
            # Update position
            sim_pos = sim_pos + sim_vel * dt
            
            # Check for platform collision
            sim_rect = pygame.Rect(sim_pos.x, sim_pos.y, player.width, player.height)
            
            for platform in platforms:
                if not platform.can_collide():
                    continue
                
                if sim_rect.colliderect(platform.rect):
                    # Found landing platform
                    return Vector2D(sim_pos.x, platform.rect.top - player.height)
            
            time_simulated += dt
        
        return None
    
    def apply_screen_wrap(self, player: Player):
        """Apply screen wrapping (player appears on other side when going off screen)."""
        if player.position.x + player.width < 0:
            player.position.x = self.screen_width
        elif player.position.x > self.screen_width:
            player.position.x = -player.width