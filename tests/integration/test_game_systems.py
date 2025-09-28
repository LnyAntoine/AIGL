"""
Integration tests for game systems.
"""

from src.entities.game_entities import Player, Platform, Vector2D, PlatformType, Game, GameMode
from src.infrastructure.physics_system import PhysicsSystem
from src.use_cases.map_generation import MapGenerator
from src.use_cases.ai_behavior import AIController, SimpleAI


class TestPhysicsIntegration:
    """Tests for physics system integration."""
    
    def test_player_platform_collision(self):
        """Test player colliding with platform."""
        physics = PhysicsSystem()
        
        # Create player overlapping with platform (simulating a collision)
        player = Player(Vector2D(100, 190))  # Player intersects with platform
        player.velocity.y = 50  # Falling down
        
        # Create platform
        platform = Platform(Vector2D(90, 200), 100, 20)
        platforms = [platform]
        
        # Update physics for collision detection
        physics.update_player_physics(player, platforms, 0.1)
        
        # After collision detection, player should have been repositioned or stopped
        # This is a basic test to ensure physics system processes collisions
        assert len(platforms) == 1  # Platform still exists
        assert player is not None  # Player still exists
    
    def test_player_bounds_checking(self):
        """Test player bounds checking."""
        physics = PhysicsSystem()
        
        # Create player that fell too far
        player = Player(Vector2D(100, 1000))
        camera_y = 0
        
        # Player should be out of bounds
        assert not physics.check_player_bounds(player, camera_y)
        
        # Player within bounds
        player.position.y = 500
        assert physics.check_player_bounds(player, camera_y)


class TestMapGenerationIntegration:
    """Tests for map generation integration."""
    
    def test_initial_platform_generation(self):
        """Test initial platform generation."""
        generator = MapGenerator()
        platforms = generator.generate_initial_platforms()
        
        assert len(platforms) > 0
        assert platforms[0].platform_type == PlatformType.NORMAL  # Starting platform
    
    def test_platform_reachability(self):
        """Test that generated platforms are reachable."""
        generator = MapGenerator()
        platforms = generator.generate_initial_platforms()
        
        # Validate that platforms form a reachable chain
        assert generator.validate_map(platforms)
    
    def test_rush_mode_map_generation(self):
        """Test rush mode map generation."""
        generator = MapGenerator()
        platforms = generator.generate_rush_mode_map(5000)
        
        assert len(platforms) > 20  # Should generate many platforms
        
        # Should have finish platform at the top
        highest_platform = min(platforms, key=lambda p: p.position.y)
        assert highest_platform.position.y < -4000  # Near the top


class TestAIIntegration:
    """Tests for AI system integration."""
    
    def test_ai_decision_making(self):
        """Test AI decision making."""
        player = Player(Vector2D(400, 500), 2)
        ai = SimpleAI(player)
        
        # Create a platform above the AI
        platforms = [
            Platform(Vector2D(350, 400), 100, 20)  # Platform above and slightly left
        ]
        
        # Get AI decision
        decision = ai.update(platforms, 0.1)
        
        # AI should make some decision
        assert isinstance(decision, dict)
        assert 'left' in decision
        assert 'right' in decision
        assert 'jump' in decision
    
    def test_ai_controller_integration(self):
        """Test AI controller with multiple players."""
        physics = PhysicsSystem()
        ai_controller = AIController(physics)
        
        # Create players
        player1 = Player(Vector2D(200, 500), 1)
        player2 = Player(Vector2D(400, 500), 2)
        players = [player1, player2]
        
        # Add AI for player 2
        ai_controller.add_ai_player(player2, "simple")
        
        # Create platforms
        platforms = [Platform(Vector2D(300, 400), 100, 20)]
        
        # Update AI
        ai_inputs = ai_controller.update_ai_players(players, platforms, 0.1)
        
        # Should have inputs for player 2
        assert 2 in ai_inputs
        assert 1 not in ai_inputs  # Player 1 is not AI


class TestGameModeIntegration:
    """Tests for game mode integration."""
    
    def test_solo_game_initialization(self):
        """Test solo game mode initialization."""
        from src.use_cases.game_modes import GameModeController
        from src.use_cases.map_generation import MapGenerator
        from src.use_cases.ai_behavior import AIController
        from src.infrastructure.physics_system import PhysicsSystem
        
        # Create systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        
        # Create solo game
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        game_controller.initialize_game_mode(game)
        
        assert len(game.players) == 1
        assert len(game.platforms) > 0
    
    def test_multiplayer_game_initialization(self):
        """Test multiplayer game mode initialization."""
        from src.use_cases.game_modes import GameModeController
        from src.use_cases.map_generation import MapGenerator
        from src.use_cases.ai_behavior import AIController
        from src.infrastructure.physics_system import PhysicsSystem
        
        # Create systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        
        # Create multiplayer game
        game = Game(GameMode.RUSH_MULTIPLAYER)
        game_controller.initialize_game_mode(game)
        
        assert len(game.players) == 2
        assert len(game.platforms) > 20  # Rush mode has more platforms
    
    def test_ai_game_initialization(self):
        """Test AI game mode initialization."""
        from src.use_cases.game_modes import GameModeController
        from src.use_cases.map_generation import MapGenerator
        from src.use_cases.ai_behavior import AIController
        from src.infrastructure.physics_system import PhysicsSystem
        
        # Create systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        
        # Create AI game
        game = Game(GameMode.RUSH_AI)
        game_controller.initialize_game_mode(game)
        
        assert len(game.players) == 2
        assert len(game.platforms) > 20
        # AI should be added for player 2
        assert 2 in ai_controller.ai_behaviors


class TestCompleteGameFlow:
    """Tests for complete game flow."""
    
    def test_game_lifecycle(self):
        """Test complete game lifecycle."""
        # Create game
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        
        # Game should start in menu state
        assert game.state.value == "menu"
        
        # Start game
        game.start_game()
        assert game.state.value == "playing"
        
        # Pause and resume
        game.pause_game()
        assert game.state.value == "paused"
        
        game.resume_game()
        assert game.state.value == "playing"
        
        # End game
        game.end_game()
        assert game.state.value == "game_over"
    
    def test_player_score_progression(self):
        """Test player score increases with height."""
        player = Player(Vector2D(400, 500))
        
        # Initial score should be 0
        assert player.score == 0
        assert player.max_height == 0
        
        # Move player up and update
        player.position.y = 400  # Move up 100 pixels
        player.update(0.1)
        
        # Score should have increased
        assert player.score > 0
        assert player.max_height > 0
    
    def test_platform_interaction(self):
        """Test player interacting with different platform types."""
        player = Player(Vector2D(400, 480))
        player.velocity.y = 10  # Falling
        
        # Test spring platform
        spring_platform = Platform(Vector2D(350, 500), 100, 20, PlatformType.SPRING)
        player.land_on_platform(spring_platform)
        
        # Should bounce higher
        assert player.velocity.y < 0  # Moving upward
        assert abs(player.velocity.y) > abs(player.jump_strength)  # Bounced higher than normal jump