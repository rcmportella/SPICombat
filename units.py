"""
Military units with properties and combat capabilities.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional
from hex_grid import HexCoord


class UnitType(Enum):
    """Different types of military units."""
    INFANTRY = "infantry"
    CAVALRY = "cavalry"
    ARTILLERY = "artillery"
    ARMOR = "armor"
    RECON = "recon"
    ANTI_TANK = "anti_tank"


class Team(Enum):
    """Teams/sides in the game."""
    BLUE = "blue"
    RED = "red"


@dataclass
class UnitStats:
    """Base statistics for a unit type."""
    name: str
    movement_allowance: int  # How many movement points per turn
    attack_strength: int     # Attack power
    defense_strength: int    # Defense power
    range: int              # Attack range (1 = adjacent only)
    icon_symbol: str        # Symbol for text representation


class UnitDatabase:
    """Database of unit types and their base statistics."""
    
    UNIT_DATA = {
        UnitType.INFANTRY: UnitStats(
            name="Infantry",
            movement_allowance=3,
            attack_strength=6,
            defense_strength=8,
            range=1,
            icon_symbol="⬛"  # Square for infantry
        ),
        UnitType.CAVALRY: UnitStats(
            name="Cavalry",
            movement_allowance=6,
            attack_strength=8,
            defense_strength=6,
            range=1,
            icon_symbol="⬛"  # Square
        ),
        UnitType.ARTILLERY: UnitStats(
            name="Artillery",
            movement_allowance=2,
            attack_strength=12,
            defense_strength=4,
            range=3,
            icon_symbol="⬛"  # Square
        ),
        UnitType.ARMOR: UnitStats(
            name="Armor",
            movement_allowance=5,
            attack_strength=10,
            defense_strength=10,
            range=1,
            icon_symbol="⬛"  # Square
        ),
        UnitType.RECON: UnitStats(
            name="Recon",
            movement_allowance=8,
            attack_strength=4,
            defense_strength=5,
            range=1,
            icon_symbol="⬛"  # Square
        ),
        UnitType.ANTI_TANK: UnitStats(
            name="Anti-Tank",
            movement_allowance=3,
            attack_strength=10,
            defense_strength=6,
            range=2,
            icon_symbol="⬛"  # Square
        ),
    }
    
    @classmethod
    def get(cls, unit_type: UnitType) -> UnitStats:
        """Get base stats for a unit type."""
        return cls.UNIT_DATA[unit_type]


class Unit:
    """Represents a military unit on the map."""
    
    def __init__(self, unit_type: UnitType, team: Team, position: HexCoord, 
                 unit_id: int):
        self.unit_type = unit_type
        self.team = team
        self.position = position
        self.unit_id = unit_id
        
        # Get base stats
        self.base_stats = UnitDatabase.get(unit_type)
        
        # Current state
        self.current_hp = 10  # Hit points (10 = full strength)
        self.movement_remaining = self.base_stats.movement_allowance
        self.has_attacked = False
        self.is_alive = True
        
    def get_movement_allowance(self) -> int:
        """Get base movement allowance."""
        return self.base_stats.movement_allowance
    
    def get_attack_strength(self) -> int:
        """Get effective attack strength (modified by HP)."""
        # Attack strength decreases proportionally with HP
        return int(self.base_stats.attack_strength * (self.current_hp / 10))
    
    def get_defense_strength(self, terrain_bonus: int = 0) -> int:
        """
        Get effective defense strength.
        terrain_bonus: percentage bonus from terrain
        """
        base_defense = int(self.base_stats.defense_strength * (self.current_hp / 10))
        bonus = base_defense * terrain_bonus // 100
        return base_defense + bonus
    
    def get_range(self) -> int:
        """Get attack range."""
        return self.base_stats.range
    
    def can_move(self) -> bool:
        """Check if unit can still move this turn."""
        return self.movement_remaining > 0 and self.is_alive
    
    def can_attack(self) -> bool:
        """Check if unit can attack this turn."""
        return not self.has_attacked and self.is_alive
    
    def move_to(self, new_position: HexCoord, movement_cost: int):
        """Move unit to new position."""
        self.position = new_position
        self.movement_remaining -= movement_cost
        if self.movement_remaining < 0:
            self.movement_remaining = 0
    
    def take_damage(self, damage: int):
        """Apply damage to unit."""
        self.current_hp -= damage
        if self.current_hp <= 0:
            self.current_hp = 0
            self.is_alive = False
    
    def reset_for_turn(self):
        """Reset unit state at the beginning of a new turn."""
        self.movement_remaining = self.base_stats.movement_allowance
        self.has_attacked = False
    
    def get_strength_ratio(self) -> float:
        """Get current strength as ratio (0.0 to 1.0)."""
        return self.current_hp / 10
    
    def get_icon(self) -> str:
        """Get icon symbol for this unit."""
        return self.base_stats.icon_symbol
    
    def __repr__(self):
        color = "🔵" if self.team == Team.BLUE else "🔴"
        return f"{color} {self.base_stats.name} (HP:{self.current_hp}/10)"


class CombatResolver:
    """Handles combat resolution between units."""
    
    @staticmethod
    def resolve_attack(attacker: Unit, defender: Unit, 
                      defender_terrain_bonus: int = 0) -> dict:
        """
        Resolve combat between attacker and defender.
        Returns dictionary with combat results.
        """
        import random
        
        # Get effective strengths
        attack_str = attacker.get_attack_strength()
        defense_str = defender.get_defense_strength(defender_terrain_bonus)
        
        # Calculate odds
        total = attack_str + defense_str
        attacker_odds = attack_str / total if total > 0 else 0.5
        
        # Add some randomness (±20%)
        random_factor = random.uniform(0.8, 1.2)
        modified_odds = attacker_odds * random_factor
        
        # Determine damage
        if modified_odds > 0.7:
            # Attacker wins decisively
            defender_damage = random.randint(3, 5)
            attacker_damage = random.randint(0, 1)
        elif modified_odds > 0.5:
            # Attacker wins narrowly
            defender_damage = random.randint(2, 3)
            attacker_damage = random.randint(1, 2)
        elif modified_odds > 0.3:
            # Defender wins narrowly
            defender_damage = random.randint(1, 2)
            attacker_damage = random.randint(2, 3)
        else:
            # Defender wins decisively
            defender_damage = random.randint(0, 1)
            attacker_damage = random.randint(3, 5)
        
        # Apply damage
        defender.take_damage(defender_damage)
        attacker.take_damage(attacker_damage)
        attacker.has_attacked = True
        
        return {
            'attacker_damage': attacker_damage,
            'defender_damage': defender_damage,
            'attacker_survived': attacker.is_alive,
            'defender_survived': defender.is_alive,
            'attacker_hp': attacker.current_hp,
            'defender_hp': defender.current_hp
        }
    
    @staticmethod
    def can_attack(attacker: Unit, defender: Unit) -> bool:
        """Check if attacker can attack defender."""
        if not attacker.can_attack():
            return False
        if not defender.is_alive:
            return False
        if attacker.team == defender.team:
            return False
        
        distance = attacker.position.distance(defender.position)
        return distance <= attacker.get_range()
