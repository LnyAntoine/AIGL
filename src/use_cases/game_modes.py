"""
Game modes implementation - Solo, Multiplayer, and AI modes.
"""

from typing import List, Optional
from src.entities.game_entities import Game, GameMode, GameState
from src.use_cases.map_generation import MapGenerator
from src.use_cases.ai_behavior import AIController
from src.infrastructure.physics_system import PhysicsSystem


class GameModeController:
    """Controls different game modes and their specific logic."""
    
    def __init__(self, map_generator: MapGenerator, ai_controller: AIController, 
                 physics_system: PhysicsSystem):
        self.map_generator = map_generator
        self.ai_controller = ai_controller
        self.physics_system = physics_system
    
    def initialize_game_mode(self, game: Game):
        """Initialize a game mode with its specific settings."""
        if game.mode == GameMode.SOLO_PERSONAL_BEST:
            self._initialize_solo_mode(game)
        elif game.mode == GameMode.RUSH_MULTIPLAYER:
            self._initialize_multiplayer_mode(game)
        elif game.mode == GameMode.RUSH_AI:
            self._initialize_ai_mode(game)
    
    def _initialize_solo_mode(self, game: Game):
        """Initialize solo personal best mode."""
        # Generate initial platforms
        game.platforms = self.map_generator.generate_initial_platforms()
        
        # Position players on platforms
        game.position_players_on_platforms()
    
    def _initialize_multiplayer_mode(self, game: Game):
        """Initialize rush multiplayer mode."""
        # Generate complete map for racing
        game.platforms = self.map_generator.generate_rush_mode_map(game.game_height_limit)
        
        # Position players on platforms
        game.position_players_on_platforms()
    
    def _initialize_ai_mode(self, game: Game):
        """Initialize rush AI mode."""
        # Generate complete map
        game.platforms = self.map_generator.generate_rush_mode_map(game.game_height_limit)
        
        # Position players on platforms
        game.position_players_on_platforms()
        
        # Set up AI for player 2
        for player in game.players:
            if player.player_id == 2:
                self.ai_controller.add_ai_player(player, "aggressive")
    
    def update_game_mode(self, game: Game, delta_time: float):
        """Update game mode specific logic."""
        if game.state != GameState.PLAYING:
            return
        
        if game.mode == GameMode.SOLO_PERSONAL_BEST:
            self._update_solo_mode(game, delta_time)
        elif game.mode == GameMode.RUSH_MULTIPLAYER:
            self._update_multiplayer_mode(game, delta_time)
        elif game.mode == GameMode.RUSH_AI:
            self._update_ai_mode(game, delta_time)
    
    def _update_solo_mode(self, game: Game, delta_time: float):
        """Update solo mode logic."""
        if not game.players:
            return
        
        player = game.players[0]
        
        # Generate new platforms as player goes higher
        if game.platforms:
            highest_platform = min(game.platforms, key=lambda p: p.position.y)
            
            # Generate new platforms when player gets close to the top
            if player.position.y - highest_platform.position.y < 1000:
                new_platforms = self.map_generator.generate_platforms_above(game.platforms, 10)
                game.platforms.extend(new_platforms)
            
            # Clean up distant platforms
            game.platforms = self.map_generator.cleanup_distant_platforms(
                game.platforms, game.camera_y, 1500
            )
        
        # Check if player fell too far
        if not self.physics_system.check_player_bounds(player, game.camera_y):
            game.end_game()
    
    def _update_multiplayer_mode(self, game: Game, delta_time: float):
        """Update multiplayer mode logic."""
        # Check for winner
        for player in game.players:
            if -player.position.y >= game.game_height_limit:
                game.end_game(player)
                return
        
        # Check if any player fell too far behind
        if len(game.players) > 1:
            highest_player = min(game.players, key=lambda p: p.position.y)
            for player in game.players:
                if player != highest_player:
                    height_difference = player.position.y - highest_player.position.y
                    if height_difference > 1000:  # Too far behind
                        game.end_game(highest_player)
                        return
    
    def _update_ai_mode(self, game: Game, delta_time: float):
        """Update AI mode logic."""
        # Update AI players
        ai_inputs = self.ai_controller.update_ai_players(game.players, game.platforms, delta_time)
        
        # Apply AI inputs
        for player in game.players:
            if player.player_id in ai_inputs:
                self.ai_controller.apply_ai_input(player, ai_inputs[player.player_id])
        
        # Use same win conditions as multiplayer
        self._update_multiplayer_mode(game, delta_time)
    
    def get_game_mode_info(self, game: Game) -> dict:
        """Get information about the current game mode."""
        info = {
            'mode': game.mode.value,
            'state': game.state.value,
            'players': len(game.players)
        }
        
        if game.mode == GameMode.SOLO_PERSONAL_BEST:
            if game.players:
                info['score'] = game.players[0].score
                info['height'] = game.players[0].max_height
        
        elif game.mode in [GameMode.RUSH_MULTIPLAYER, GameMode.RUSH_AI]:
            info['height_limit'] = game.game_height_limit
            info['player_heights'] = [-p.position.y for p in game.players]
            
            if game.winner:
                info['winner'] = f"Player {game.winner.player_id}"
        
        return info
    
    def pause_game(self, game: Game):
        """Pause the game."""
        game.pause_game()
    
    def resume_game(self, game: Game):
        """Resume the game."""
        game.resume_game()
    
    def restart_game(self, game: Game):
        """Restart the current game."""
        # Reset game state
        game.state = GameState.PLAYING
        game.winner = None
        game.camera_y = 0
        
        # Reinitialize the mode
        self.initialize_game_mode(game)
    
    def get_leaderboard_entry(self, game: Game) -> Optional[dict]:
        """Get leaderboard entry for the current game."""
        if game.mode == GameMode.SOLO_PERSONAL_BEST and game.players:
            player = game.players[0]
            return {
                'mode': 'Solo Personal Best',
                'score': player.score,
                'height': player.max_height,
                'timestamp': None  # Would be set by leaderboard system
            }
        
        elif game.mode in [GameMode.RUSH_MULTIPLAYER, GameMode.RUSH_AI] and game.winner:
            return {
                'mode': game.mode.value.replace('_', ' ').title(),
                'winner': f"Player {game.winner.player_id}",
                'height': game.winner.max_height,
                'timestamp': None
            }
        
        return None


class ScoreSystem:
    """Handles scoring and statistics."""
    
    def __init__(self):
        self.high_scores = {
            'solo_personal_best': [],
            'rush_multiplayer': [],
            'rush_ai': []
        }
    
    def update_scores(self, game: Game):
        """Update scores for all players."""
        for player in game.players:
            # Height-based scoring
            height_score = max(0, int(-player.position.y / 10))
            player.score = max(player.score, height_score)
            player.max_height = max(player.max_height, -player.position.y)
    
    def add_high_score(self, mode: str, score_data: dict):
        """Add a high score entry."""
        if mode in self.high_scores:
            self.high_scores[mode].append(score_data)
            # Keep only top 10 scores
            self.high_scores[mode] = sorted(
                self.high_scores[mode],
                key=lambda x: x.get('score', x.get('height', 0)),
                reverse=True
            )[:10]
    
    def get_high_scores(self, mode: str) -> List[dict]:
        """Get high scores for a mode."""
        return self.high_scores.get(mode, [])
    
    def is_high_score(self, mode: str, score: int) -> bool:
        """Check if a score qualifies as a high score."""
        scores = self.get_high_scores(mode)
        if len(scores) < 10:
            return True
        return score > min(s.get('score', s.get('height', 0)) for s in scores)