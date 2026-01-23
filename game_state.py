"""
Game state management and turn-based gameplay logic.
"""

from enum import Enum
from typing import List, Optional, Dict, Set
from hex_grid import HexGrid, HexCoord
from terrain import HexTile, TerrainType
from units import Unit, Team, CombatResolver


class GamePhase(Enum):
    """Phases of a game turn."""
    MOVEMENT = "movement"
    COMBAT = "combat"
    END_TURN = "end_turn"


class GameState:
    """Manages the complete game state."""
    
    def __init__(self, map_width: int = 15, map_height: int = 12, map_file: Optional[str] = None):
        self.grid = HexGrid(map_width, map_height)
        self.units: Dict[int, Unit] = {}  # unit_id -> Unit
        self.next_unit_id = 1
        
        # Game state
        self.current_turn = 1
        self.active_team = Team.BLUE
        self.current_phase = GamePhase.MOVEMENT
        
        # UI state
        self.selected_unit: Optional[Unit] = None
        self.reachable_hexes: Set[HexCoord] = set()
        self.attackable_hexes: Set[HexCoord] = set()
        
        # Initialize map with default terrain or load from file
        if map_file:
            self.load_map(map_file)
        else:
            self._initialize_map()
    
    def load_map(self, filename: str):
        """Load a map from a JSON file."""
        import json
        
        try:
            with open(filename, 'r') as f:
                map_data = json.load(f)
            
            # Resize grid if needed
            if map_data["width"] != self.grid.width or map_data["height"] != self.grid.height:
                self.grid = HexGrid(map_data["width"], map_data["height"])
            
            # Load tiles
            for key, terrain_value in map_data["tiles"].items():
                q, r = map(int, key.split(','))
                coord = HexCoord(q, r)
                terrain_type = TerrainType(terrain_value)
                self.grid.hexes[coord] = HexTile(terrain_type)
            
            print(f"Map loaded from {filename}")
        except FileNotFoundError:
            print(f"Map file {filename} not found, using random terrain")
            self._initialize_map()
        except Exception as e:
            print(f"Error loading map: {e}, using random terrain")
            self._initialize_map()
    
    def _initialize_map(self):
        """Initialize the map with terrain."""
        import random
        
        for coord in self.grid.hexes.keys():
            # Create varied terrain
            rand = random.random()
            if rand < 0.5:
                terrain = TerrainType.PLAINS
            elif rand < 0.7:
                terrain = TerrainType.FOREST
            elif rand < 0.85:
                terrain = TerrainType.HILLS
            elif rand < 0.92:
                terrain = TerrainType.ROAD
            else:
                terrain = TerrainType.MOUNTAINS
            
            self.grid.hexes[coord] = HexTile(terrain)
    
    def add_unit(self, unit_type, team: Team, position: HexCoord) -> Optional[Unit]:
        """Add a new unit to the game."""
        if not self.grid.is_valid(position):
            return None
        
        tile = self.grid.hexes[position]
        if tile.is_occupied():
            return None
        
        unit = Unit(unit_type, team, position, self.next_unit_id)
        self.next_unit_id += 1
        
        self.units[unit.unit_id] = unit
        tile.unit = unit
        
        return unit
    
    def remove_unit(self, unit: Unit):
        """Remove a unit from the game."""
        if unit.unit_id in self.units:
            # Clear from tile
            tile = self.grid.hexes.get(unit.position)
            if tile and tile.unit == unit:
                tile.unit = None
            
            # Remove from units dict
            del self.units[unit.unit_id]
    
    def get_unit_at(self, position: HexCoord) -> Optional[Unit]:
        """Get unit at a specific position."""
        if not self.grid.is_valid(position):
            return None
        tile = self.grid.hexes[position]
        return tile.unit if tile else None
    
    def select_unit(self, position: HexCoord) -> bool:
        """Select a unit at the given position."""
        unit = self.get_unit_at(position)
        
        if unit and unit.team == self.active_team and unit.is_alive:
            self.selected_unit = unit
            self._calculate_movement_range()
            self._calculate_attack_range()
            return True
        
        return False
    
    def deselect_unit(self):
        """Deselect the current unit."""
        self.selected_unit = None
        self.reachable_hexes.clear()
        self.attackable_hexes.clear()
    
    def _calculate_movement_range(self):
        """Calculate hexes reachable by selected unit."""
        if not self.selected_unit or self.current_phase != GamePhase.MOVEMENT:
            self.reachable_hexes.clear()
            return
        
        def movement_cost(coord: HexCoord) -> float:
            tile = self.grid.hexes.get(coord)
            if not tile:
                return 999.0
            if tile.is_occupied():
                return 999.0  # Can't move through other units
            return tile.get_movement_cost()
        
        self.reachable_hexes = self.grid.get_reachable_hexes(
            self.selected_unit.position,
            self.selected_unit.movement_remaining,
            movement_cost
        )
    
    def _calculate_attack_range(self):
        """Calculate hexes that selected unit can attack."""
        if not self.selected_unit or self.current_phase != GamePhase.COMBAT:
            self.attackable_hexes.clear()
            return
        
        if not self.selected_unit.can_attack():
            self.attackable_hexes.clear()
            return
        
        # Get all hexes in range
        in_range = self.grid.get_hexes_in_range(
            self.selected_unit.position,
            self.selected_unit.get_range()
        )
        
        # Filter to only enemy units
        self.attackable_hexes = {
            coord for coord in in_range
            if self.get_unit_at(coord) is not None
            and self.get_unit_at(coord).team != self.selected_unit.team
            and self.get_unit_at(coord).is_alive
        }
    
    def move_selected_unit(self, destination: HexCoord) -> bool:
        """Move the selected unit to destination."""
        if not self.selected_unit:
            return False
        
        if self.current_phase != GamePhase.MOVEMENT:
            return False
        
        if destination not in self.reachable_hexes:
            return False
        
        # Calculate path and movement cost
        def movement_cost(coord: HexCoord) -> float:
            tile = self.grid.hexes.get(coord)
            if not tile:
                return 999.0
            if tile.is_occupied() and coord != destination:
                return 999.0
            return tile.get_movement_cost()
        
        path = self.grid.find_path(
            self.selected_unit.position,
            destination,
            movement_cost
        )
        
        if not path:
            return False
        
        # Calculate total cost
        total_cost = sum(movement_cost(coord) for coord in path[1:])
        
        # Clear old position
        old_tile = self.grid.hexes[self.selected_unit.position]
        old_tile.unit = None
        
        # Move unit
        self.selected_unit.move_to(destination, int(total_cost))
        
        # Set new position
        new_tile = self.grid.hexes[destination]
        new_tile.unit = self.selected_unit
        
        # Update ranges
        self._calculate_movement_range()
        
        return True
    
    def attack_with_selected_unit(self, target_position: HexCoord) -> Optional[dict]:
        """Attack target with selected unit."""
        if not self.selected_unit:
            return None
        
        if self.current_phase != GamePhase.COMBAT:
            return None
        
        if target_position not in self.attackable_hexes:
            return None
        
        target = self.get_unit_at(target_position)
        if not target:
            return None
        
        # Get terrain bonus for defender
        defender_tile = self.grid.hexes[target_position]
        terrain_bonus = defender_tile.get_defense_bonus()
        
        # Resolve combat
        result = CombatResolver.resolve_attack(
            self.selected_unit,
            target,
            terrain_bonus
        )
        
        # Remove dead units
        if not target.is_alive:
            self.remove_unit(target)
        if not self.selected_unit.is_alive:
            self.remove_unit(self.selected_unit)
            self.deselect_unit()
        else:
            self._calculate_attack_range()
        
        return result
    
    def next_phase(self):
        """Advance to the next game phase."""
        if self.current_phase == GamePhase.MOVEMENT:
            self.current_phase = GamePhase.COMBAT
            self.deselect_unit()
        elif self.current_phase == GamePhase.COMBAT:
            self.end_turn()
    
    def end_turn(self):
        """End the current turn and start the next."""
        # Switch teams
        self.active_team = Team.RED if self.active_team == Team.BLUE else Team.BLUE
        
        # Reset phase to movement
        self.current_phase = GamePhase.MOVEMENT
        
        # Reset all units for the active team
        for unit in self.units.values():
            if unit.team == self.active_team:
                unit.reset_for_turn()
        
        # Increment turn if blue's turn (complete round)
        if self.active_team == Team.BLUE:
            self.current_turn += 1
        
        self.deselect_unit()
    
    def get_team_units(self, team: Team) -> List[Unit]:
        """Get all units for a team."""
        return [u for u in self.units.values() if u.team == team and u.is_alive]
    
    def is_game_over(self) -> Optional[Team]:
        """Check if game is over. Returns winning team or None."""
        blue_units = self.get_team_units(Team.BLUE)
        red_units = self.get_team_units(Team.RED)
        
        if not blue_units and not red_units:
            return None  # Draw
        elif not blue_units:
            return Team.RED
        elif not red_units:
            return Team.BLUE
        
        return None
