"""
Unit tests for core game entities.
"""

from src.entities.game_entities import Player, Platform, Vector2D, PlatformType, Game, GameMode


class TestVector2D:
    """Tests for Vector2D class."""
    
    def test_vector_creation(self):
        """Test vector creation."""
        v = Vector2D(10, 20)
        assert v.x == 10
        assert v.y == 20
    
    def test_vector_addition(self):
        """Test vector addition."""
        v1 = Vector2D(10, 20)
        v2 = Vector2D(5, 15)
        result = v1 + v2
        assert result.x == 15
        assert result.y == 35
    
    def test_vector_subtraction(self):
        """Test vector subtraction."""
        v1 = Vector2D(10, 20)
        v2 = Vector2D(5, 15)
        result = v1 - v2
        assert result.x == 5
        assert result.y == 5
    
    def test_vector_multiplication(self):
        """Test vector scalar multiplication."""
        v = Vector2D(10, 20)
        result = v * 2
        assert result.x == 20
        assert result.y == 40
    
    def test_vector_to_tuple(self):
        """Test vector to tuple conversion."""
        v = Vector2D(10, 20)
        assert v.to_tuple() == (10, 20)


class TestPlatform:
    """Tests for Platform class."""
    
    def test_platform_creation(self):
        """Test platform creation."""
        pos = Vector2D(100, 200)
        platform = Platform(pos, 80, 20, PlatformType.NORMAL)
        
        assert platform.position == pos
        assert platform.width == 80
        assert platform.height == 20
        assert platform.platform_type == PlatformType.NORMAL
        assert not platform.is_broken
    
    def test_platform_rect(self):
        """Test platform collision rectangle."""
        pos = Vector2D(100, 200)
        platform = Platform(pos, 80, 20)
        rect = platform.rect
        
        assert rect.x == 100
        assert rect.y == 200
        assert rect.width == 80
        assert rect.height == 20
    
    def test_platform_can_collide(self):
        """Test platform collision availability."""
        pos = Vector2D(100, 200)
        
        # Normal platform should always be collidable
        normal_platform = Platform(pos, 80, 20, PlatformType.NORMAL)
        assert normal_platform.can_collide()
        
        # Breakable platform should not be collidable when broken
        breakable_platform = Platform(pos, 80, 20, PlatformType.BREAKABLE)
        assert breakable_platform.can_collide()
        breakable_platform.is_broken = True
        assert not breakable_platform.can_collide()
    
    def test_platform_collision(self):
        """Test platform collision handling."""
        pos = Vector2D(100, 200)
        breakable_platform = Platform(pos, 80, 20, PlatformType.BREAKABLE)
        
        assert not breakable_platform.is_broken
        breakable_platform.on_collision()
        assert breakable_platform.is_broken
    
    def test_moving_platform_update(self):
        """Test moving platform update."""
        pos = Vector2D(100, 200)
        platform = Platform(pos, 80, 20, PlatformType.MOVING)
        platform.velocity = Vector2D(50, 0)  # 50 pixels/second right
        
        original_x = platform.position.x
        platform.update(1.0)  # 1 second
        
        assert platform.position.x == original_x + 50


class TestPlayer:
    """Tests for Player class."""
    
    def test_player_creation(self):
        """Test player creation."""
        pos = Vector2D(400, 500)
        player = Player(pos, 1)
        
        assert player.position == pos
        assert player.player_id == 1
        assert player.velocity.x == 0
        assert player.velocity.y == 0
        assert not player.is_grounded
        assert player.score == 0
    
    def test_player_rect(self):
        """Test player collision rectangle."""
        pos = Vector2D(400, 500)
        player = Player(pos)
        rect = player.rect
        
        assert rect.x == 400
        assert rect.y == 500
        assert rect.width == player.width
        assert rect.height == player.height
    
    def test_player_movement(self):
        """Test player movement."""
        pos = Vector2D(400, 500)
        player = Player(pos)
        
        # Test horizontal movement
        player.move_left()
        assert player.velocity.x == -player.move_speed
        
        player.move_right()
        assert player.velocity.x == player.move_speed
        
        player.stop_horizontal_movement()
        assert player.velocity.x == 0
    
    def test_player_jumping(self):
        """Test player jumping."""
        pos = Vector2D(400, 500)
        player = Player(pos)
        player.is_grounded = True
        
        # Test normal jump
        player.jump()
        assert player.velocity.y == player.jump_strength
        assert not player.is_grounded
        assert player.can_double_jump
        
        # Test double jump
        player.double_jump()
        assert player.velocity.y == player.double_jump_strength
        assert not player.can_double_jump
        assert player.has_double_jumped
    
    def test_player_gravity_update(self):
        """Test player physics update with gravity."""
        pos = Vector2D(400, 500)
        player = Player(pos)
        player.is_grounded = False
        
        original_y_velocity = player.velocity.y
        player.update(1.0)  # 1 second
        
        # Gravity should have increased downward velocity
        assert player.velocity.y > original_y_velocity
    
    def test_player_score_update(self):
        """Test player score updates based on height."""
        pos = Vector2D(400, 500)
        player = Player(pos)
        
        # Move player up (negative Y is up)
        player.position.y = 400  # Move up 100 pixels from starting position
        player.is_grounded = True  # Prevent gravity from affecting position
        player.update(0.1)
        
        # Should have gained height and score
        assert player.max_height == 100  # 500 - 400 = 100 pixels up
        assert player.score == 10  # 100/10 = 10 points


class TestGame:
    """Tests for Game class."""
    
    def test_game_creation(self):
        """Test game creation."""
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        
        assert game.mode == GameMode.SOLO_PERSONAL_BEST
        assert len(game.players) == 1
        assert game.players[0].player_id == 1
    
    def test_multiplayer_game_creation(self):
        """Test multiplayer game creation."""
        game = Game(GameMode.RUSH_MULTIPLAYER)
        
        assert game.mode == GameMode.RUSH_MULTIPLAYER
        assert len(game.players) == 2
        assert game.players[0].player_id == 1
        assert game.players[1].player_id == 2
    
    def test_ai_game_creation(self):
        """Test AI game creation."""
        game = Game(GameMode.RUSH_AI)
        
        assert game.mode == GameMode.RUSH_AI
        assert len(game.players) == 2
        assert game.players[0].player_id == 1
        assert game.players[1].player_id == 2
    
    def test_game_state_transitions(self):
        """Test game state transitions."""
        game = Game(GameMode.SOLO_PERSONAL_BEST)
        
        # Start game
        game.start_game()
        assert game.state.value == "playing"
        
        # Pause game
        game.pause_game()
        assert game.state.value == "paused"
        
        # Resume game
        game.resume_game()
        assert game.state.value == "playing"
        
        # End game
        game.end_game()
        assert game.state.value == "game_over"
    
    def test_game_winner(self):
        """Test game winner setting."""
        game = Game(GameMode.RUSH_MULTIPLAYER)
        winner = game.players[0]
        
        game.end_game(winner)
        assert game.winner == winner
        assert game.state.value == "finished"