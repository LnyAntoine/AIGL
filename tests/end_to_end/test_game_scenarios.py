"""
End-to-end tests for complete game scenarios.
"""

from src.entities.game_entities import Game, GameMode
from src.use_cases.game_modes import GameModeController, ScoreSystem
from src.use_cases.map_generation import MapGenerator
from src.use_cases.ai_behavior import AIController
from src.infrastructure.physics_system import PhysicsSystem


class TestCompleteGameScenarios:
    """End-to-end tests for complete game scenarios."""
    
    def test_solo_game_complete_flow(self):
        """Test a complete solo game from start to finish."""
        # Setup game systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        score_system = ScoreSystem()
        
        # Create and initialize game
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        game_controller.initialize_game_mode(game)
        game.start_game()
        
        # Verify initial state
        assert game.state.value == "playing"
        assert len(game.players) == 1
        assert len(game.platforms) > 0
        
        player = game.players[0]
        initial_y = player.position.y
        
        # Simulate game progression
        for _ in range(100):  # Simulate 100 frames
            # Move player up gradually (simulating successful jumping)
            if player.position.y > initial_y - 2000:  # Keep moving up
                player.position.y -= 5
            
            # Update systems
            game_controller.update_game_mode(game, 0.016)  # ~60 FPS
            score_system.update_scores(game)
            game.update(0.016)
        
        # Verify progression
        assert player.score > 0
        assert player.max_height > 0
        assert len(game.platforms) > 10  # Should have generated more platforms
    
    def test_multiplayer_race_scenario(self):
        """Test a multiplayer race scenario."""
        # Setup systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        
        # Create multiplayer game
        game = Game(GameMode.RUSH_MULTIPLAYER)
        game_controller.initialize_game_mode(game)
        game.start_game()
        
        # Verify initial state
        assert len(game.players) == 2
        assert game.game_height_limit > 0
        
        player1, player2 = game.players
        
        # Simulate player 1 winning by reaching the height limit
        player1.position.y = -game.game_height_limit - 100  # Beyond finish line
        
        # Update game
        game_controller.update_game_mode(game, 0.016)
        
        # Game should be finished with player 1 as winner
        assert game.state.value == "finished"
        assert game.winner == player1
    
    def test_ai_vs_player_scenario(self):
        """Test AI vs player scenario."""
        # Setup systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        
        # Create AI game
        game = Game(GameMode.RUSH_AI)
        game_controller.initialize_game_mode(game)
        game.start_game()
        
        # Verify AI is set up
        assert len(game.players) == 2
        assert 2 in ai_controller.ai_behaviors  # Player 2 should be AI
        
        player1, ai_player = game.players
        
        # Simulate game progression with AI
        for _ in range(50):
            # Update AI
            ai_inputs = ai_controller.update_ai_players(game.players, game.platforms, 0.016)
            
            # Apply AI inputs
            if ai_player.player_id in ai_inputs:
                ai_controller.apply_ai_input(ai_player, ai_inputs[ai_player.player_id])
            
            # Update game
            game_controller.update_game_mode(game, 0.016)
            game.update(0.016)
        
        # AI should be making decisions and potentially moving
        assert ai_player.player_id in ai_inputs
    
    def test_platform_generation_during_gameplay(self):
        """Test platform generation during active gameplay."""
        # Setup systems
        map_gen = MapGenerator()
        ai_controller = AIController(PhysicsSystem())
        physics = PhysicsSystem()
        game_controller = GameModeController(map_gen, ai_controller, physics)
        
        # Create solo game
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        game_controller.initialize_game_mode(game)
        game.start_game()
        
        player = game.players[0]
        initial_platform_count = len(game.platforms)
        
        # Move player high enough to trigger new platform generation
        player.position.y = -1500  # Move player up significantly
        
        # Update game to trigger platform generation
        game_controller.update_game_mode(game, 0.016)
        
        # Should have generated more platforms
        assert len(game.platforms) > initial_platform_count
    
    def test_score_system_integration(self):
        """Test score system with high score tracking."""
        score_system = ScoreSystem()
        
        # Test adding high scores
        score_data = {
            'mode': 'Solo Personal Best',
            'score': 1000,
            'height': 500,
            'timestamp': None
        }
        
        score_system.add_high_score('solo_personal_best', score_data)
        
        # Verify score was added
        high_scores = score_system.get_high_scores('solo_personal_best')
        assert len(high_scores) == 1
        assert high_scores[0]['score'] == 1000
        
        # Test high score qualification
        assert score_system.is_high_score('solo_personal_best', 1500)
        assert not score_system.is_high_score('solo_personal_best', 500)
    
    def test_physics_collision_comprehensive(self):
        """Test comprehensive physics and collision scenarios."""
        physics = PhysicsSystem()
        
        from src.entities.game_entities import Player, Platform, Vector2D, PlatformType
        
        # Test various collision scenarios
        player = Player(Vector2D(100, 100))
        
        platforms = [
            Platform(Vector2D(50, 150), 100, 20, PlatformType.NORMAL),     # Below player
            Platform(Vector2D(200, 80), 80, 20, PlatformType.BREAKABLE),   # Above right
            Platform(Vector2D(0, 120), 60, 20, PlatformType.MOVING),       # Left side
            Platform(Vector2D(90, 200), 120, 20, PlatformType.SPRING)      # Far below
        ]
        
        # Set player falling
        player.velocity.y = 100
        player.is_grounded = False
        
        # Update physics multiple times to test collision
        for _ in range(10):
            physics.update_player_physics(player, platforms, 0.016)
            player.update(0.016)
        
        # Player should have interacted with platforms
        assert player.position.y != 100  # Should have moved
    
    def test_game_state_transitions_comprehensive(self):
        """Test all possible game state transitions."""
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        
        # Test full state cycle
        transitions = [
            ("menu", lambda: None),  # Initial state
            ("playing", lambda: game.start_game()),
            ("paused", lambda: game.pause_game()),
            ("playing", lambda: game.resume_game()),
            ("game_over", lambda: game.end_game()),
        ]
        
        for expected_state, action in transitions:
            if action:
                action()
            assert game.state.value == expected_state
    
    def test_asset_loading_simulation(self):
        """Test asset loading simulation without actual files."""
        from src.infrastructure.asset_manager import AssetManager
        
        asset_manager = AssetManager()
        
        # Test loading non-existent assets (should create placeholders)
        image = asset_manager.load_image('test_image', 'nonexistent.png')
        assert image is not None  # Should create placeholder
        
        # Sound might be None if file doesn't exist, which is expected
        asset_manager.load_sound('test_sound', 'nonexistent.wav')
        
        # Test getting loaded assets
        retrieved_image = asset_manager.get_image('test_image')
        assert retrieved_image == image
    
    def test_camera_following_player(self):
        """Test camera system following player movement."""
        from src.use_cases.player_movement import CameraController
        
        camera = CameraController()
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        
        player = game.players[0]
        initial_camera_y = game.camera_y
        
        # Move player up
        player.position.y -= 500
        
        # Update camera
        camera.update_camera(game, 0.5)  # Longer time for noticeable change
        
        # Camera should have moved
        assert game.camera_y != initial_camera_y