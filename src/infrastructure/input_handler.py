"""
Input handling system for player controls.
"""

import pygame
from typing import Dict, Set, Callable
from enum import Enum


class InputAction(Enum):
    """Input actions that can be performed in the game."""
    PLAYER1_LEFT = "p1_left"
    PLAYER1_RIGHT = "p1_right" 
    PLAYER1_UP = "p1_up"
    PLAYER1_DOWN = "p1_down"
    PLAYER1_JUMP = "p1_jump"
    
    PLAYER2_LEFT = "p2_left"
    PLAYER2_RIGHT = "p2_right"
    PLAYER2_UP = "p2_up"
    PLAYER2_DOWN = "p2_down"
    PLAYER2_JUMP = "p2_jump"
    
    PAUSE = "pause"
    MENU = "menu"
    QUIT = "quit"


class InputHandler:
    """Handles input mapping and processing."""
    
    def __init__(self):
        # Default key mappings
        self.key_mappings: Dict[int, InputAction] = {
            # Player 1 controls (ZQSD + Space)
            pygame.K_q: InputAction.PLAYER1_LEFT,
            pygame.K_d: InputAction.PLAYER1_RIGHT,
            pygame.K_z: InputAction.PLAYER1_UP,
            pygame.K_s: InputAction.PLAYER1_DOWN,
            pygame.K_SPACE: InputAction.PLAYER1_JUMP,
            
            # Player 2 controls (Arrow keys + Enter)
            pygame.K_LEFT: InputAction.PLAYER2_LEFT,
            pygame.K_RIGHT: InputAction.PLAYER2_RIGHT,
            pygame.K_UP: InputAction.PLAYER2_UP,
            pygame.K_DOWN: InputAction.PLAYER2_DOWN,
            pygame.K_RETURN: InputAction.PLAYER2_JUMP,
            
            # System controls
            pygame.K_ESCAPE: InputAction.PAUSE,
            pygame.K_TAB: InputAction.MENU,
        }
        
        # Track currently pressed keys
        self.pressed_keys: Set[int] = set()
        self.just_pressed: Set[InputAction] = set()
        self.just_released: Set[InputAction] = set()
        
        # Action callbacks
        self.action_callbacks: Dict[InputAction, Callable] = {}
    
    def register_callback(self, action: InputAction, callback: Callable):
        """Register a callback for an input action."""
        self.action_callbacks[action] = callback
    
    def unregister_callback(self, action: InputAction):
        """Remove a callback for an input action."""
        if action in self.action_callbacks:
            del self.action_callbacks[action]
    
    def handle_event(self, event: pygame.event.Event):
        """Handle a pygame event."""
        if event.type == pygame.KEYDOWN:
            if event.key in self.key_mappings:
                action = self.key_mappings[event.key]
                self.just_pressed.add(action)
                
                # Call registered callback
                if action in self.action_callbacks:
                    self.action_callbacks[action]()
            
            self.pressed_keys.add(event.key)
        
        elif event.type == pygame.KEYUP:
            if event.key in self.key_mappings:
                action = self.key_mappings[event.key]
                self.just_released.add(action)
            
            self.pressed_keys.discard(event.key)
    
    def update(self):
        """Update input state (call once per frame)."""
        self.just_pressed.clear()
        self.just_released.clear()
    
    def is_action_pressed(self, action: InputAction) -> bool:
        """Check if an action is currently being pressed."""
        for key, mapped_action in self.key_mappings.items():
            if mapped_action == action and key in self.pressed_keys:
                return True
        return False
    
    def is_action_just_pressed(self, action: InputAction) -> bool:
        """Check if an action was just pressed this frame."""
        return action in self.just_pressed
    
    def is_action_just_released(self, action: InputAction) -> bool:
        """Check if an action was just released this frame."""
        return action in self.just_released
    
    def get_player_input(self, player_id: int) -> Dict[str, bool]:
        """Get current input state for a specific player."""
        if player_id == 1:
            return {
                'left': self.is_action_pressed(InputAction.PLAYER1_LEFT),
                'right': self.is_action_pressed(InputAction.PLAYER1_RIGHT),
                'up': self.is_action_pressed(InputAction.PLAYER1_UP),
                'down': self.is_action_pressed(InputAction.PLAYER1_DOWN),
                'jump': self.is_action_just_pressed(InputAction.PLAYER1_JUMP),
                'jump_held': self.is_action_pressed(InputAction.PLAYER1_JUMP)
            }
        elif player_id == 2:
            return {
                'left': self.is_action_pressed(InputAction.PLAYER2_LEFT),
                'right': self.is_action_pressed(InputAction.PLAYER2_RIGHT),
                'up': self.is_action_pressed(InputAction.PLAYER2_UP),
                'down': self.is_action_pressed(InputAction.PLAYER2_DOWN),
                'jump': self.is_action_just_pressed(InputAction.PLAYER2_JUMP),
                'jump_held': self.is_action_pressed(InputAction.PLAYER2_JUMP)
            }
        else:
            return {
                'left': False,
                'right': False,
                'up': False,
                'down': False,
                'jump': False,
                'jump_held': False
            }
    
    def set_key_mapping(self, key: int, action: InputAction):
        """Set a custom key mapping."""
        self.key_mappings[key] = action
    
    def remove_key_mapping(self, key: int):
        """Remove a key mapping."""
        if key in self.key_mappings:
            del self.key_mappings[key]
    
    def get_key_for_action(self, action: InputAction) -> int:
        """Get the key mapped to an action."""
        for key, mapped_action in self.key_mappings.items():
            if mapped_action == action:
                return key
        return None