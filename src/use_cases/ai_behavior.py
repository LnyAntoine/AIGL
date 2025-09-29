"""
AI behavior system for computer-controlled players.
"""

import random
from typing import List, Optional, Dict
from src.entities.game_entities import Player, Platform
from src.infrastructure.physics_system import PhysicsSystem


class AIBehavior:
    """Base class for AI behaviors."""
    
    def __init__(self, player: Player):
        self.player = player
        self.reaction_time = random.uniform(0.1, 0.3)  # Reaction delay
        self.last_decision_time = 0
        self.current_target: Optional[Platform] = None
        self.decision_interval = 0.1  # How often to make decisions
    
    def update(self, platforms: List[Platform], delta_time: float) -> Dict[str, bool]:
        """Update AI behavior and return input commands."""
        self.last_decision_time += delta_time
        
        if self.last_decision_time >= self.decision_interval:
            self.last_decision_time = 0
            return self._make_decision(platforms)
        
        return self._get_current_input()
    
    def _make_decision(self, platforms: List[Platform]) -> Dict[str, bool]:
        """Make a decision about what to do next."""
        # To be implemented by subclasses
        return {
            'left': False,
            'right': False,
            'up': False,
            'down': False,
            'jump': False,
            'jump_held': False
        }
    
    def _get_current_input(self) -> Dict[str, bool]:
        """Get current input state (for maintaining actions between decisions)."""
        return {
            'left': False,
            'right': False,
            'up': False,
            'down': False,
            'jump': False,
            'jump_held': False
        }


class SimpleAI(AIBehavior):
    """Simple AI that tries to jump to the nearest reachable platform above."""
    
    def __init__(self, player: Player):
        super().__init__(player)
        self.current_action = "idle"
        self.action_timer = 0
        self.target_platform: Optional[Platform] = None
        self.jump_cooldown = 0
    
    def update(self, platforms: List[Platform], delta_time: float) -> Dict[str, bool]:
        """Update simple AI behavior."""
        self.jump_cooldown = max(0, self.jump_cooldown - delta_time)
        
        # Update action timer
        self.action_timer += delta_time
        
        # Make decision every decision interval
        if self.action_timer >= self.decision_interval:
            self.action_timer = 0
            return self._make_decision(platforms)
        
        return self._execute_current_action()
    
    def _make_decision(self, platforms: List[Platform]) -> Dict[str, bool]:
        """Make AI decision based on current situation."""
        # Find the best platform to jump to
        self.target_platform = self._find_best_platform(platforms)
        
        if self.target_platform is None:
            self.current_action = "idle"
            return self._execute_current_action()
        
        # Decide what action to take
        if self.player.is_grounded and self.jump_cooldown <= 0:
            # Check if we need to move horizontally first
            horizontal_distance = self._get_horizontal_distance_to_target()
            
            if abs(horizontal_distance) > 20:  # Need to move horizontally
                if horizontal_distance > 0:
                    self.current_action = "move_right"
                else:
                    self.current_action = "move_left"
            else:
                # Close enough, jump
                self.current_action = "jump"
                self.jump_cooldown = 0.5
        
        elif not self.player.is_grounded:
            # In air, try to move towards target
            horizontal_distance = self._get_horizontal_distance_to_target()
            
            if abs(horizontal_distance) > 10:
                if horizontal_distance > 0:
                    self.current_action = "air_move_right"
                else:
                    self.current_action = "air_move_left"
            else:
                self.current_action = "air_idle"
        
        else:
            self.current_action = "idle"
        
        return self._execute_current_action()
    
    def _execute_current_action(self) -> Dict[str, bool]:
        """Execute the current action."""
        if self.current_action == "move_left":
            return {'left': True, 'right': False, 'jump': False, 'jump_held': False, 'up': False, 'down': False}
        
        elif self.current_action == "move_right":
            return {'left': False, 'right': True, 'jump': False, 'jump_held': False, 'up': False, 'down': False}
        
        elif self.current_action == "jump":
            return {'left': False, 'right': False, 'jump': True, 'jump_held': False, 'up': False, 'down': False}
        
        elif self.current_action == "air_move_left":
            # Consider double jump if needed
            double_jump = self._should_double_jump()
            return {'left': True, 'right': False, 'jump': double_jump, 'jump_held': False, 'up': False, 'down': False}
        
        elif self.current_action == "air_move_right":
            # Consider double jump if needed
            double_jump = self._should_double_jump()
            return {'left': False, 'right': True, 'jump': double_jump, 'jump_held': False, 'up': False, 'down': False}
        
        elif self.current_action == "air_idle":
            # Consider double jump if needed
            double_jump = self._should_double_jump()
            return {'left': False, 'right': False, 'jump': double_jump, 'jump_held': False, 'up': False, 'down': False}
        
        else:  # idle
            return {'left': False, 'right': False, 'jump': False, 'jump_held': False, 'up': False, 'down': False}
    
    def _find_best_platform(self, platforms: List[Platform]) -> Optional[Platform]:
        """Find the best platform to target."""
        if not platforms:
            return None
        
        player_center = self.player.position.x + self.player.width / 2
        player_y = self.player.position.y
        
        # Find platforms above the player
        platforms_above = [p for p in platforms 
                          if p.position.y < player_y - 10 and p.can_collide()]
        
        if not platforms_above:
            return None
        
        # Score platforms based on distance and height
        best_platform = None
        best_score = float('inf')
        
        for platform in platforms_above:
            platform_center = platform.position.x + platform.width / 2
            
            # Calculate distances
            horizontal_distance = abs(platform_center - player_center)
            vertical_distance = player_y - platform.position.y
            
            # Check if platform is reachable
            if not self._is_platform_reachable(platform):
                continue
            
            # Calculate score (lower is better)
            # Prefer closer platforms and reasonable height
            distance_score = horizontal_distance + vertical_distance * 0.5
            
            # Add penalty for very high platforms
            if vertical_distance > 200:
                distance_score += 100
            
            if distance_score < best_score:
                best_score = distance_score
                best_platform = platform
        
        return best_platform
    
    def _is_platform_reachable(self, platform: Platform) -> bool:
        """Check if a platform is reachable by the player."""
        player_center = self.player.position.x + self.player.width / 2
        platform_center = platform.position.x + platform.width / 2
        
        horizontal_distance = abs(platform_center - player_center)
        vertical_distance = self.player.position.y - platform.position.y
        
        # Check jump reach limits
        max_single_jump_height = 180
        max_double_jump_height = 280
        max_horizontal_reach = 150
        
        if vertical_distance <= max_single_jump_height and horizontal_distance <= max_horizontal_reach * 0.8:
            return True
        
        if vertical_distance <= max_double_jump_height and horizontal_distance <= max_horizontal_reach:
            return True
        
        return False
    
    def _get_horizontal_distance_to_target(self) -> float:
        """Get horizontal distance to target platform."""
        if self.target_platform is None:
            return 0
        
        player_center = self.player.position.x + self.player.width / 2
        platform_center = self.target_platform.position.x + self.target_platform.width / 2
        
        return platform_center - player_center
    
    def _should_double_jump(self) -> bool:
        """Decide if AI should use double jump."""
        # Use the same logic as the player's double jump capability
        # Can double jump if: not grounded AND not already double jumped AND (can_double_jump OR falling)
        if (self.player.is_grounded or 
            self.player.has_double_jumped or 
            not (self.player.can_double_jump or self.player.velocity.y > 0)):
            return False
        
        if self.target_platform is None:
            return False
        
        # Check if double jump is needed to reach target
        vertical_distance = self.player.position.y - self.target_platform.position.y
        horizontal_distance = abs(self._get_horizontal_distance_to_target())
        
        # Use double jump if target is high or we need extra height/distance
        if vertical_distance > 100 and (self.player.velocity.y > -50 or horizontal_distance > 80):
            return True
        
        # Also use double jump if we're falling and there's a platform nearby we could reach
        if self.player.velocity.y > 50:  # Falling fast
            return True
        
        return False


class AggressiveAI(SimpleAI):
    """More aggressive AI that takes more risks and moves faster."""
    
    def __init__(self, player: Player):
        super().__init__(player)
        self.decision_interval = 0.05  # Faster decisions
        self.reaction_time = random.uniform(0.05, 0.15)  # Faster reactions
        self.risk_tolerance = 0.8  # Higher risk tolerance
    
    def _find_best_platform(self, platforms: List[Platform]) -> Optional[Platform]:
        """Find platforms with more aggressive targeting."""
        if not platforms:
            return None
        
        player_center = self.player.position.x + self.player.width / 2
        player_y = self.player.position.y
        
        # Find platforms above the player, including more distant ones
        platforms_above = [p for p in platforms 
                          if p.position.y < player_y - 5 and p.can_collide()]
        
        if not platforms_above:
            return None
        
        # Prefer higher platforms for more aggressive play
        best_platform = None
        best_score = float('inf')
        
        for platform in platforms_above:
            platform_center = platform.position.x + platform.width / 2
            
            horizontal_distance = abs(platform_center - player_center)
            vertical_distance = player_y - platform.position.y
            
            # More lenient reachability check
            if not self._is_platform_reachable_aggressive(platform):
                continue
            
            # Prefer higher platforms
            height_bonus = vertical_distance * 0.3
            distance_score = horizontal_distance - height_bonus
            
            if distance_score < best_score:
                best_score = distance_score
                best_platform = platform
        
        return best_platform
    
    def _is_platform_reachable_aggressive(self, platform: Platform) -> bool:
        """More aggressive reachability check."""
        player_center = self.player.position.x + self.player.width / 2
        platform_center = platform.position.x + platform.width / 2
        
        horizontal_distance = abs(platform_center - player_center)
        vertical_distance = self.player.position.y - platform.position.y
        
        # More lenient limits
        max_single_jump_height = 200
        max_double_jump_height = 320
        max_horizontal_reach = 180
        
        if vertical_distance <= max_single_jump_height and horizontal_distance <= max_horizontal_reach * 0.9:
            return True
        
        if vertical_distance <= max_double_jump_height and horizontal_distance <= max_horizontal_reach:
            return True
        
        return False


class AIController:
    """Controls AI players in the game."""
    
    def __init__(self, physics_system: PhysicsSystem):
        self.physics_system = physics_system
        self.ai_behaviors: Dict[int, AIBehavior] = {}
    
    def add_ai_player(self, player: Player, difficulty: str = "simple"):
        """Add an AI-controlled player."""
        if difficulty == "aggressive":
            ai = AggressiveAI(player)
        else:
            ai = SimpleAI(player)
        
        self.ai_behaviors[player.player_id] = ai
    
    def remove_ai_player(self, player_id: int):
        """Remove an AI player."""
        if player_id in self.ai_behaviors:
            del self.ai_behaviors[player_id]
    
    def update_ai_players(self, players: List[Player], platforms: List[Platform], delta_time: float) -> Dict[int, Dict[str, bool]]:
        """Update all AI players and return their input commands."""
        ai_inputs = {}
        
        for player in players:
            if player.player_id in self.ai_behaviors:
                ai = self.ai_behaviors[player.player_id]
                inputs = ai.update(platforms, delta_time)
                ai_inputs[player.player_id] = inputs
        
        return ai_inputs
    
    def apply_ai_input(self, player: Player, ai_input: Dict[str, bool]):
        """Apply AI input to a player."""
        # Horizontal movement
        if ai_input['left'] and not ai_input['right']:
            player.move_left()
        elif ai_input['right'] and not ai_input['left']:
            player.move_right()
        else:
            player.stop_horizontal_movement()
        
        # Jumping
        if ai_input['jump']:
            if player.is_grounded:
                player.jump()
            else:
                # Use the updated double jump logic that allows double jumping while falling
                player.double_jump()