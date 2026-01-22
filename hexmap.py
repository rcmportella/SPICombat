"""
Hexagonal map module for the wargame framework.
Implements hexagonal grid using axial coordinates.
"""

from typing import Dict, Tuple, Optional, List
from terrain import HexTile
from unit import Unit


class HexCoordinate:
    """
    Represents a hexagonal coordinate using axial coordinate system.
    Uses q (column) and r (row) coordinates.
    """
    
    def __init__(self, q: int, r: int):
        """
        Initialize a hex coordinate.
        
        Args:
            q: Column coordinate
            r: Row coordinate
        """
        self.q = q
        self.r = r
    
    def __eq__(self, other):
        if not isinstance(other, HexCoordinate):
            return False
        return self.q == other.q and self.r == other.r
    
    def __hash__(self):
        return hash((self.q, self.r))
    
    def __repr__(self):
        return f"HexCoordinate(q={self.q}, r={self.r})"
    
    def distance(self, other: 'HexCoordinate') -> int:
        """
        Calculate the distance to another hex coordinate.
        
        Args:
            other: Another hex coordinate
            
        Returns:
            Manhattan distance in hex grid
        """
        return (abs(self.q - other.q) + abs(self.q + self.r - other.q - other.r) + abs(self.r - other.r)) // 2
    
    def neighbors(self) -> List['HexCoordinate']:
        """
        Get all neighboring hex coordinates.
        
        Returns:
            List of six neighboring coordinates
        """
        directions = [
            (1, 0), (1, -1), (0, -1),
            (-1, 0), (-1, 1), (0, 1)
        ]
        return [HexCoordinate(self.q + dq, self.r + dr) for dq, dr in directions]


class HexMap:
    """
    Represents the game map as a collection of hexagonal tiles.
    """
    
    def __init__(self, width: int, height: int):
        """
        Initialize a hexagonal map.
        
        Args:
            width: Map width in hexes
            height: Map height in hexes
        """
        self.width = width
        self.height = height
        self.tiles: Dict[HexCoordinate, HexTile] = {}
        self.units: Dict[HexCoordinate, Unit] = {}
    
    def set_tile(self, coord: HexCoordinate, tile: HexTile):
        """
        Set a tile at the specified coordinate.
        
        Args:
            coord: Hex coordinate
            tile: HexTile to place
        """
        self.tiles[coord] = tile
    
    def get_tile(self, coord: HexCoordinate) -> Optional[HexTile]:
        """
        Get the tile at the specified coordinate.
        
        Args:
            coord: Hex coordinate
            
        Returns:
            HexTile at that coordinate or None
        """
        return self.tiles.get(coord)
    
    def place_unit(self, coord: HexCoordinate, unit: Unit) -> bool:
        """
        Place a unit at the specified coordinate.
        
        Args:
            coord: Hex coordinate
            unit: Unit to place
            
        Returns:
            True if placement successful, False if space occupied
        """
        if coord in self.units:
            return False
        self.units[coord] = unit
        unit.position = coord
        return True
    
    def move_unit(self, from_coord: HexCoordinate, to_coord: HexCoordinate) -> bool:
        """
        Move a unit from one coordinate to another.
        
        Args:
            from_coord: Source coordinate
            to_coord: Destination coordinate
            
        Returns:
            True if move successful, False otherwise
        """
        if from_coord not in self.units:
            return False
        if to_coord in self.units:
            return False
        
        unit = self.units[from_coord]
        tile = self.get_tile(to_coord)
        
        if tile is None:
            return False
        
        # Check if unit has enough movement
        if not unit.move(tile.movement_cost):
            return False
        
        # Perform the move
        del self.units[from_coord]
        self.units[to_coord] = unit
        unit.position = to_coord
        return True
    
    def get_unit(self, coord: HexCoordinate) -> Optional[Unit]:
        """
        Get the unit at the specified coordinate.
        
        Args:
            coord: Hex coordinate
            
        Returns:
            Unit at that coordinate or None
        """
        return self.units.get(coord)
    
    def remove_unit(self, coord: HexCoordinate) -> Optional[Unit]:
        """
        Remove and return the unit at the specified coordinate.
        
        Args:
            coord: Hex coordinate
            
        Returns:
            The removed unit or None
        """
        if coord in self.units:
            unit = self.units[coord]
            del self.units[coord]
            unit.position = None
            return unit
        return None
    
    def get_neighbors_with_units(self, coord: HexCoordinate) -> List[Tuple[HexCoordinate, Unit]]:
        """
        Get all neighboring coordinates that contain units.
        
        Args:
            coord: Center hex coordinate
            
        Returns:
            List of (coordinate, unit) tuples
        """
        neighbors = coord.neighbors()
        return [(n, self.units[n]) for n in neighbors if n in self.units]
