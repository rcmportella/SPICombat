"""
Game logic module for the wargame framework.
Manages turn-based gameplay, phases, and combat resolution.
"""

from enum import Enum
from typing import List, Optional
import random
from hexmap import HexMap, HexCoordinate
from unit import Unit


class TurnPhase(Enum):
    """Enumeration of turn phases."""
    MOVEMENT = "movement"
    ATTACK = "attack"


class CombatResult:
    """Result of a combat action."""
    
    def __init__(self, attacker_hits: int, defender_hits: int, attacker_destroyed: bool, defender_destroyed: bool):
        self.attacker_hits = attacker_hits
        self.defender_hits = defender_hits
        self.attacker_destroyed = attacker_destroyed
        self.defender_destroyed = defender_destroyed


class Game:
    """
    Main game controller managing turns and gameplay.
    """
    
    def __init__(self, hex_map: HexMap, players: List[str], random_seed: Optional[int] = None):
        """
        Initialize a game.
        
        Args:
            hex_map: The game map
            players: List of player names/identifiers
            random_seed: Optional seed for random number generator (for reproducible games)
        """
        self.hex_map = hex_map
        self.players = players
        self.current_player_index = 0
        self.current_turn = 1
        self.current_phase = TurnPhase.MOVEMENT
        self.player_units: dict = {player: [] for player in players}
        self.victory_points: dict = {player: 0 for player in players}
        self.random = random.Random(random_seed)
    
    def get_current_player(self) -> str:
        """Get the current player's identifier."""
        return self.players[self.current_player_index]
    
    def register_unit(self, player: str, unit: Unit):
        """
        Register a unit as belonging to a player.
        
        Args:
            player: Player identifier
            unit: Unit to register
        """
        if player in self.player_units:
            self.player_units[player].append(unit)
    
    def start_movement_phase(self):
        """Start the movement phase of the current turn."""
        self.current_phase = TurnPhase.MOVEMENT
        current_player = self.get_current_player()
        
        # Reset movement for all units of the current player
        for unit in self.player_units[current_player]:
            unit.reset_movement()
    
    def start_attack_phase(self):
        """Start the attack phase of the current turn."""
        self.current_phase = TurnPhase.ATTACK
    
    def resolve_melee_combat(self, attacker: Unit, attacker_coord: HexCoordinate, 
                            defender: Unit, defender_coord: HexCoordinate) -> CombatResult:
        """
        Resolve melee combat between two units.
        
        Args:
            attacker: Attacking unit
            attacker_coord: Attacker's position
            defender: Defending unit
            defender_coord: Defender's position
            
        Returns:
            CombatResult with outcome details
        """
        # Get terrain bonus for defender
        defender_tile = self.hex_map.get_tile(defender_coord)
        terrain_bonus = defender_tile.defense_bonus if defender_tile else 0
        
        # Calculate effective values
        attack_strength = attacker.melee_attack
        defense_strength = defender.get_effective_defense(terrain_bonus)
        
        # Simple combat resolution using dice rolls (d6)
        attacker_roll = self.random.randint(1, 6)
        defender_roll = self.random.randint(1, 6)
        
        attacker_total = attack_strength + attacker_roll
        defender_total = defense_strength + defender_roll
        
        # Determine hits
        attacker_hits = max(0, attacker_total - defender_total)
        defender_hits = max(0, defender_total - attacker_total)
        
        # For simplicity, units are destroyed if they take hits exceeding a threshold
        attacker_destroyed = defender_hits > attacker.defense
        defender_destroyed = attacker_hits > defender.defense
        
        return CombatResult(attacker_hits, defender_hits, attacker_destroyed, defender_destroyed)
    
    def resolve_ranged_combat(self, attacker: Unit, attacker_coord: HexCoordinate,
                              defender: Unit, defender_coord: HexCoordinate) -> Optional[CombatResult]:
        """
        Resolve ranged combat between two units.
        
        Args:
            attacker: Attacking unit
            attacker_coord: Attacker's position
            defender: Defending unit
            defender_coord: Defender's position
            
        Returns:
            CombatResult with outcome details, or None if ranged attack not possible
        """
        # Check if attacker has ranged capability
        if attacker.ranged_attack == 0:
            return None
        
        # Get terrain bonus for defender
        defender_tile = self.hex_map.get_tile(defender_coord)
        terrain_bonus = defender_tile.defense_bonus if defender_tile else 0
        
        # Calculate effective values
        attack_strength = attacker.ranged_attack
        defense_strength = defender.get_effective_defense(terrain_bonus)
        
        # Ranged combat - defender doesn't counterattack
        attacker_roll = self.random.randint(1, 6)
        attacker_total = attack_strength + attacker_roll
        
        # Determine if hit
        attacker_hits = max(0, attacker_total - defense_strength)
        defender_destroyed = attacker_hits > defender.defense
        
        return CombatResult(attacker_hits, 0, False, defender_destroyed)
    
    def calculate_victory_points(self):
        """Calculate victory points for all players based on controlled tiles."""
        # Reset victory points
        for player in self.players:
            self.victory_points[player] = 0
        
        # Add victory points from controlled tiles
        for coord, unit in self.hex_map.units.items():
            tile = self.hex_map.get_tile(coord)
            if tile and tile.victory_points > 0:
                # Find which player owns this unit
                for player, units in self.player_units.items():
                    if unit in units:
                        self.victory_points[player] += tile.victory_points
                        break
    
    def end_turn(self):
        """End the current player's turn and advance to next player."""
        # Move to next player
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        
        # If we've cycled through all players, increment turn counter
        if self.current_player_index == 0:
            self.current_turn += 1
        
        # Start movement phase for next player
        self.start_movement_phase()
        
        # Recalculate victory points
        self.calculate_victory_points()
    
    def get_game_state(self) -> dict:
        """
        Get current game state as a dictionary.
        
        Returns:
            Dictionary containing current game state
        """
        return {
            "turn": self.current_turn,
            "current_player": self.get_current_player(),
            "phase": self.current_phase.value,
            "victory_points": self.victory_points.copy()
        }
