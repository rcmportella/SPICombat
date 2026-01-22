"""
Terrain types and their effects on gameplay.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict


class TerrainType(Enum):
    """Different types of terrain."""
    PLAINS = "plains"
    FOREST = "forest"
    HILLS = "hills"
    MOUNTAINS = "mountains"
    WATER = "water"
    ROAD = "road"
    CITY = "city"
    SWAMP = "swamp"


@dataclass
class TerrainProperties:
    """Properties of a terrain type."""
    name: str
    movement_cost: float  # Cost to enter this hex
    defense_bonus: int    # Defense bonus percentage (e.g., 20 = +20% defense)
    blocks_los: bool      # Does it block line of sight?
    passable: bool        # Can units enter this terrain?
    color: tuple          # RGB color for rendering
    
    
class TerrainDatabase:
    """Database of all terrain types and their properties."""
    
    TERRAIN_DATA: Dict[TerrainType, TerrainProperties] = {
        TerrainType.PLAINS: TerrainProperties(
            name="Plains",
            movement_cost=1.0,
            defense_bonus=0,
            blocks_los=False,
            passable=True,
            color=(144, 238, 144)  # Light green
        ),
        TerrainType.FOREST: TerrainProperties(
            name="Forest",
            movement_cost=2.0,
            defense_bonus=20,
            blocks_los=True,
            passable=True,
            color=(34, 139, 34)  # Forest green
        ),
        TerrainType.HILLS: TerrainProperties(
            name="Hills",
            movement_cost=2.0,
            defense_bonus=30,
            blocks_los=False,
            passable=True,
            color=(139, 90, 43)  # Brown
        ),
        TerrainType.MOUNTAINS: TerrainProperties(
            name="Mountains",
            movement_cost=3.0,
            defense_bonus=50,
            blocks_los=True,
            passable=True,
            color=(105, 105, 105)  # Dim gray
        ),
        TerrainType.WATER: TerrainProperties(
            name="Water",
            movement_cost=999.0,  # Effectively impassable for most units
            defense_bonus=0,
            blocks_los=False,
            passable=False,
            color=(65, 105, 225)  # Royal blue
        ),
        TerrainType.ROAD: TerrainProperties(
            name="Road",
            movement_cost=0.5,
            defense_bonus=-10,  # Penalty for being on road
            blocks_los=False,
            passable=True,
            color=(139, 137, 137)  # Gray
        ),
        TerrainType.CITY: TerrainProperties(
            name="City",
            movement_cost=1.0,
            defense_bonus=40,
            blocks_los=True,
            passable=True,
            color=(192, 192, 192)  # Silver
        ),
        TerrainType.SWAMP: TerrainProperties(
            name="Swamp",
            movement_cost=3.0,
            defense_bonus=10,
            blocks_los=False,
            passable=True,
            color=(107, 142, 35)  # Olive drab
        ),
    }
    
    @classmethod
    def get(cls, terrain_type: TerrainType) -> TerrainProperties:
        """Get properties for a terrain type."""
        return cls.TERRAIN_DATA[terrain_type]
    
    @classmethod
    def get_movement_cost(cls, terrain_type: TerrainType) -> float:
        """Get movement cost for a terrain type."""
        return cls.TERRAIN_DATA[terrain_type].movement_cost
    
    @classmethod
    def get_defense_bonus(cls, terrain_type: TerrainType) -> int:
        """Get defense bonus for a terrain type."""
        return cls.TERRAIN_DATA[terrain_type].defense_bonus


class HexTile:
    """Represents a single hexagonal tile with terrain."""
    
    def __init__(self, terrain_type: TerrainType):
        self.terrain_type = terrain_type
        self.properties = TerrainDatabase.get(terrain_type)
        self.unit = None  # Will hold Unit object if occupied
    
    def is_occupied(self) -> bool:
        """Check if this tile has a unit on it."""
        return self.unit is not None
    
    def can_enter(self) -> bool:
        """Check if units can enter this tile."""
        return self.properties.passable and not self.is_occupied()
    
    def get_movement_cost(self) -> float:
        """Get the movement cost to enter this tile."""
        return self.properties.movement_cost
    
    def get_defense_bonus(self) -> int:
        """Get the defense bonus of this tile."""
        return self.properties.defense_bonus
    
    def __repr__(self):
        return f"HexTile({self.terrain_type.value})"
