"""
Terrain module for the wargame framework.
Defines terrain types and hexagonal tile properties.
"""

from enum import Enum
from typing import Optional


class TerrainType(Enum):
    """Enumeration of terrain types available in the game."""
    PLAINS = "plains"
    CITY = "city"
    RIVER = "river"
    HILL = "hill"
    MOUNTAIN = "mountain"
    ROAD = "road"
    FOREST = "forest"
    SWAMP = "swamp"
    DESERT = "desert"


class HexTile:
    """
    Represents a hexagonal tile on the game map.
    
    Attributes:
        terrain: The terrain type of this tile
        victory_points: Optional victory points associated with this tile
        movement_cost: Movement cost multiplier for this terrain
        defense_bonus: Defense bonus provided by this terrain
    """
    
    # Default terrain modifiers
    TERRAIN_MODIFIERS = {
        TerrainType.PLAINS: {"movement_cost": 1.0, "defense_bonus": 0},
        TerrainType.CITY: {"movement_cost": 1.0, "defense_bonus": 2},
        TerrainType.RIVER: {"movement_cost": 2.0, "defense_bonus": 1},
        TerrainType.HILL: {"movement_cost": 1.5, "defense_bonus": 1},
        TerrainType.MOUNTAIN: {"movement_cost": 3.0, "defense_bonus": 3},
        TerrainType.ROAD: {"movement_cost": 0.5, "defense_bonus": 0},
        TerrainType.FOREST: {"movement_cost": 2.0, "defense_bonus": 1},
        TerrainType.SWAMP: {"movement_cost": 2.5, "defense_bonus": 0},
        TerrainType.DESERT: {"movement_cost": 1.5, "defense_bonus": 0},
    }
    
    def __init__(self, terrain: TerrainType, victory_points: int = 0):
        """
        Initialize a hexagonal tile.
        
        Args:
            terrain: The type of terrain for this tile
            victory_points: Victory points associated with this tile (default: 0)
        """
        self.terrain = terrain
        self.victory_points = victory_points
        
        # Set modifiers based on terrain type
        modifiers = self.TERRAIN_MODIFIERS.get(terrain, {"movement_cost": 1.0, "defense_bonus": 0})
        self.movement_cost = modifiers["movement_cost"]
        self.defense_bonus = modifiers["defense_bonus"]
    
    def __repr__(self):
        return f"HexTile(terrain={self.terrain.value}, vp={self.victory_points}, mc={self.movement_cost}, db={self.defense_bonus})"
