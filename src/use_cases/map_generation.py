"""
Procedural map generation system for creating platforms.
"""

import random
from typing import List, Optional
from src.entities.game_entities import Platform, PlatformType, Vector2D


class MapGenerator:
    """Generates procedural maps with platforms."""
    
    def __init__(self, screen_width: int = 800):
        self.screen_width = screen_width
        self.platform_width_range = (80, 120)
        self.platform_height = 20
        
        # Jump physics constraints
        self.max_jump_height = 180  # Maximum height player can reach with single jump
        self.max_double_jump_height = 280  # Maximum height with double jump
        self.max_horizontal_distance = 150  # Maximum horizontal distance player can cover
        
        # Platform spacing
        self.min_vertical_gap = 60
        self.max_vertical_gap = 160  # Must be reachable with double jump
        self.min_horizontal_gap = 40
        
        # Platform type probabilities
        self.platform_type_weights = {
            PlatformType.NORMAL: 75,
            PlatformType.MOVING: 20,
            PlatformType.SPRING: 5
        }
    
    def generate_initial_platforms(self, start_y: float = 500) -> List[Platform]:
        """Generate initial platforms for game start."""
        platforms = []
        
        # Create starting platform (make it wider for better landing)
        start_platform = Platform(
            Vector2D(self.screen_width // 2 - 75, start_y),  # Adjusted for wider platform
            150, self.platform_height,  # Increased from 100 to 150 pixels wide
            PlatformType.NORMAL
        )
        platforms.append(start_platform)
        
        # Generate initial set of platforms
        current_y = start_y
        for i in range(20):
            current_y -= random.randint(self.min_vertical_gap, self.max_vertical_gap)
            platform = self._generate_single_platform(current_y, platforms[-1] if platforms else None)
            platforms.append(platform)
        
        return platforms
    
    def generate_platforms_above(self, existing_platforms: List[Platform], count: int = 10) -> List[Platform]:
        """Generate new platforms above existing ones."""
        if not existing_platforms:
            return self.generate_initial_platforms()
        
        # Find the highest existing platform
        highest_platform = min(existing_platforms, key=lambda p: p.position.y)
        current_y = highest_platform.position.y
        
        new_platforms = []
        last_platform = highest_platform
        
        for i in range(count):
            current_y -= random.randint(self.min_vertical_gap, self.max_vertical_gap)
            platform = self._generate_single_platform(current_y, last_platform)
            new_platforms.append(platform)
            last_platform = platform
        
        return new_platforms
    
    def _generate_single_platform(self, y: float, previous_platform: Optional[Platform] = None) -> Platform:
        """Generate a single platform at the specified Y level."""
        # Choose platform type
        platform_type = self._choose_platform_type()
        
        # Choose platform dimensions
        width = random.randint(*self.platform_width_range)
        
        # Choose X position
        x = self._choose_x_position(y, previous_platform, width)
        
        # Create platform
        platform = Platform(Vector2D(x, y), width, self.platform_height, platform_type)
        
        # Set up moving platform properties
        if platform_type == PlatformType.MOVING:
            self._setup_moving_platform(platform)
        
        return platform
    
    def _choose_platform_type(self) -> PlatformType:
        """Choose a random platform type based on weights."""
        types = list(self.platform_type_weights.keys())
        weights = list(self.platform_type_weights.values())
        return random.choices(types, weights=weights)[0]
    
    def _choose_x_position(self, y: float, previous_platform: Optional[Platform] = None, width: int = 100) -> float:
        """Choose X position for platform ensuring reachability."""
        if previous_platform is None:
            # First platform, place randomly
            return random.randint(50, self.screen_width - width - 50)
        
        # Calculate reachable area from previous platform
        prev_center = previous_platform.position.x + previous_platform.width / 2
        
        # Determine maximum horizontal distance based on vertical gap
        vertical_gap = previous_platform.position.y - y
        
        # Adjust horizontal reach based on height difference
        if vertical_gap <= self.max_jump_height:
            # Reachable with single jump
            max_horizontal = self.max_horizontal_distance * 0.8
        elif vertical_gap <= self.max_double_jump_height:
            # Requires double jump
            max_horizontal = self.max_horizontal_distance
        else:
            # Should not happen with proper vertical gap limits
            max_horizontal = self.max_horizontal_distance * 0.5
        
        # Calculate possible X range
        min_x = max(0, prev_center - max_horizontal)
        max_x = min(self.screen_width - width, prev_center + max_horizontal)
        
        # Ensure minimum gap
        platform_center_min = min_x + width / 2
        platform_center_max = max_x + width / 2
        
        if platform_center_max <= platform_center_min:
            # Fallback to safe position
            return max(0, min(self.screen_width - width, prev_center - width / 2))
        
        # Choose position with some randomness but ensuring reachability
        safe_center = random.uniform(platform_center_min, platform_center_max)
        return safe_center - width / 2
    
    def _setup_moving_platform(self, platform: Platform):
        """Set up movement properties for a moving platform."""
        # Random horizontal movement
        speed = random.uniform(30, 80)
        direction = random.choice([-1, 1])
        platform.velocity.x = speed * direction
        
        # Set movement bounds (will be handled in platform update)
        platform.move_bounds = (50, self.screen_width - platform.width - 50)
    
    def generate_rush_mode_map(self, height_limit: int = 10000) -> List[Platform]:
        """Generate a complete map for rush modes."""
        platforms = []
        current_y = 500  # Starting height
        spawn_y = current_y  # Remember spawn height
        
        # Create starting platform (make it wider for better landing)
        start_platform = Platform(
            Vector2D(self.screen_width // 2 - 75, current_y),  # Wider platform
            150, self.platform_height,  # 150 width instead of 100
            PlatformType.NORMAL
        )
        platforms.append(start_platform)
        
        # Generate platforms up to height limit
        # Ensure finish line is at least 3 screen heights higher than spawn
        min_finish_height = spawn_y - (3 * 600)  # 3 screen heights above spawn
        actual_height_limit = min(height_limit, abs(min_finish_height))
        
        last_platform = start_platform
        while current_y > -actual_height_limit:
            current_y -= random.randint(self.min_vertical_gap, self.max_vertical_gap)
            platform = self._generate_single_platform(current_y, last_platform)
            platforms.append(platform)
            last_platform = platform
        
        # Add finish line platform - make sure it's at least 3 screen heights higher
        finish_y = min(current_y - 100, min_finish_height - 100)
        finish_platform = Platform(
            Vector2D(self.screen_width // 2 - 75, finish_y),
            150, self.platform_height,
            PlatformType.FINISH_LINE
        )
        platforms.append(finish_platform)
        
        return platforms
    
    def is_platform_reachable(self, from_platform: Platform, to_platform: Platform) -> bool:
        """Check if one platform is reachable from another."""
        # Calculate distances
        horizontal_distance = abs(
            (to_platform.position.x + to_platform.width / 2) - 
            (from_platform.position.x + from_platform.width / 2)
        )
        vertical_distance = from_platform.position.y - to_platform.position.y
        
        # Check if within reach
        if vertical_distance < 0:  # Target is below, always reachable
            return True
        
        if vertical_distance <= self.max_jump_height and horizontal_distance <= self.max_horizontal_distance * 0.8:
            return True  # Reachable with single jump
        
        if vertical_distance <= self.max_double_jump_height and horizontal_distance <= self.max_horizontal_distance:
            return True  # Reachable with double jump
        
        return False
    
    def validate_map(self, platforms: List[Platform]) -> bool:
        """Validate that all platforms in a map are reachable."""
        if len(platforms) < 2:
            return True
        
        # Sort platforms by Y position (bottom to top)
        sorted_platforms = sorted(platforms, key=lambda p: p.position.y, reverse=True)
        
        for i in range(1, len(sorted_platforms)):
            current_platform = sorted_platforms[i]
            reachable = False
            
            # Check if current platform is reachable from any previous platform
            for j in range(max(0, i - 5), i):  # Check last 5 platforms
                previous_platform = sorted_platforms[j]
                if self.is_platform_reachable(previous_platform, current_platform):
                    reachable = True
                    break
            
            if not reachable:
                return False
        
        return True
    
    def get_platform_density(self, y_start: float, y_end: float, platforms: List[Platform]) -> float:
        """Get the density of platforms in a Y range."""
        platforms_in_range = [p for p in platforms if y_end <= p.position.y <= y_start]
        height_range = y_start - y_end
        return len(platforms_in_range) / max(height_range, 1)
    
    def cleanup_distant_platforms(self, platforms: List[Platform], camera_y: float, 
                                cleanup_distance: float = 1000) -> List[Platform]:
        """Remove platforms that are too far from camera (optimization)."""
        return [p for p in platforms if abs(p.position.y - camera_y) <= cleanup_distance]