"""
Tests for the wargame framework.
"""

import unittest
from terrain import TerrainType, HexTile
from unit import Unit
from hexmap import HexMap, HexCoordinate
from game import Game, TurnPhase


class TestTerrain(unittest.TestCase):
    """Test cases for terrain module."""
    
    def test_hex_tile_creation(self):
        """Test creating a hex tile."""
        tile = HexTile(TerrainType.CITY, victory_points=5)
        self.assertEqual(tile.terrain, TerrainType.CITY)
        self.assertEqual(tile.victory_points, 5)
        self.assertEqual(tile.defense_bonus, 2)
    
    def test_terrain_modifiers(self):
        """Test that terrain types have correct modifiers."""
        plains = HexTile(TerrainType.PLAINS)
        self.assertEqual(plains.movement_cost, 1.0)
        self.assertEqual(plains.defense_bonus, 0)
        
        mountain = HexTile(TerrainType.MOUNTAIN)
        self.assertEqual(mountain.movement_cost, 3.0)
        self.assertEqual(mountain.defense_bonus, 3)
        
        road = HexTile(TerrainType.ROAD)
        self.assertEqual(road.movement_cost, 0.5)


class TestUnit(unittest.TestCase):
    """Test cases for unit module."""
    
    def test_unit_creation(self):
        """Test creating a unit."""
        unit = Unit("Infantry", movement=3, ranged_attack=0, 
                   melee_attack=4, defense=3)
        self.assertEqual(unit.name, "Infantry")
        self.assertEqual(unit.movement, 3)
        self.assertEqual(unit.current_movement, 3)
    
    def test_unit_movement(self):
        """Test unit movement consumption."""
        unit = Unit("Cavalry", movement=5, ranged_attack=0,
                   melee_attack=5, defense=2)
        
        # Should be able to move with cost 2
        result = unit.move(2.0)
        self.assertTrue(result)
        self.assertEqual(unit.current_movement, 3.0)
        
        # Should not be able to move with cost 4 (only 3 left)
        result = unit.move(4.0)
        self.assertFalse(result)
        self.assertEqual(unit.current_movement, 3.0)
    
    def test_unit_reset_movement(self):
        """Test resetting unit movement."""
        unit = Unit("Infantry", movement=3, ranged_attack=0,
                   melee_attack=4, defense=3)
        unit.move(2.0)
        self.assertEqual(unit.current_movement, 1.0)
        
        unit.reset_movement()
        self.assertEqual(unit.current_movement, 3)
    
    def test_effective_defense(self):
        """Test effective defense calculation."""
        unit = Unit("Infantry", movement=3, ranged_attack=0,
                   melee_attack=4, defense=3)
        
        # No terrain bonus
        self.assertEqual(unit.get_effective_defense(0), 3)
        
        # With terrain bonus
        self.assertEqual(unit.get_effective_defense(2), 5)


class TestHexMap(unittest.TestCase):
    """Test cases for hex map module."""
    
    def test_hex_coordinate_distance(self):
        """Test hex coordinate distance calculation."""
        coord1 = HexCoordinate(0, 0)
        coord2 = HexCoordinate(3, 0)
        self.assertEqual(coord1.distance(coord2), 3)
        
        coord3 = HexCoordinate(0, 3)
        self.assertEqual(coord1.distance(coord3), 3)
    
    def test_hex_coordinate_neighbors(self):
        """Test getting hex neighbors."""
        coord = HexCoordinate(0, 0)
        neighbors = coord.neighbors()
        self.assertEqual(len(neighbors), 6)
    
    def test_map_creation(self):
        """Test creating a hex map."""
        game_map = HexMap(10, 10)
        self.assertEqual(game_map.width, 10)
        self.assertEqual(game_map.height, 10)
    
    def test_tile_placement(self):
        """Test placing tiles on map."""
        game_map = HexMap(10, 10)
        coord = HexCoordinate(5, 5)
        tile = HexTile(TerrainType.CITY, victory_points=5)
        
        game_map.set_tile(coord, tile)
        retrieved = game_map.get_tile(coord)
        
        self.assertEqual(retrieved.terrain, TerrainType.CITY)
        self.assertEqual(retrieved.victory_points, 5)
    
    def test_unit_placement(self):
        """Test placing units on map."""
        game_map = HexMap(10, 10)
        coord = HexCoordinate(5, 5)
        unit = Unit("Infantry", 3, 0, 4, 3)
        
        result = game_map.place_unit(coord, unit)
        self.assertTrue(result)
        self.assertEqual(unit.position, coord)
        
        # Should not be able to place another unit at same position
        unit2 = Unit("Cavalry", 5, 0, 5, 2)
        result = game_map.place_unit(coord, unit2)
        self.assertFalse(result)
    
    def test_unit_movement_on_map(self):
        """Test moving units on the map."""
        game_map = HexMap(10, 10)
        
        # Set up tiles
        coord1 = HexCoordinate(5, 5)
        coord2 = HexCoordinate(6, 5)
        game_map.set_tile(coord1, HexTile(TerrainType.PLAINS))
        game_map.set_tile(coord2, HexTile(TerrainType.PLAINS))
        
        # Place unit
        unit = Unit("Infantry", 3, 0, 4, 3)
        game_map.place_unit(coord1, unit)
        
        # Move unit
        result = game_map.move_unit(coord1, coord2)
        self.assertTrue(result)
        self.assertEqual(unit.position, coord2)
        self.assertIsNone(game_map.get_unit(coord1))
        self.assertEqual(game_map.get_unit(coord2), unit)


class TestGame(unittest.TestCase):
    """Test cases for game module."""
    
    def test_game_creation(self):
        """Test creating a game."""
        game_map = HexMap(10, 10)
        game = Game(game_map, ["Player1", "Player2"])
        
        self.assertEqual(len(game.players), 2)
        self.assertEqual(game.current_turn, 1)
        self.assertEqual(game.current_phase, TurnPhase.MOVEMENT)
    
    def test_turn_progression(self):
        """Test turn progression."""
        game_map = HexMap(10, 10)
        game = Game(game_map, ["Player1", "Player2"])
        
        self.assertEqual(game.get_current_player(), "Player1")
        
        game.end_turn()
        self.assertEqual(game.get_current_player(), "Player2")
        self.assertEqual(game.current_turn, 1)
        
        game.end_turn()
        self.assertEqual(game.get_current_player(), "Player1")
        self.assertEqual(game.current_turn, 2)
    
    def test_phase_changes(self):
        """Test phase transitions."""
        game_map = HexMap(10, 10)
        game = Game(game_map, ["Player1", "Player2"])
        
        self.assertEqual(game.current_phase, TurnPhase.MOVEMENT)
        
        game.start_attack_phase()
        self.assertEqual(game.current_phase, TurnPhase.ATTACK)
        
        game.end_turn()
        self.assertEqual(game.current_phase, TurnPhase.MOVEMENT)
    
    def test_victory_points_calculation(self):
        """Test victory points calculation."""
        game_map = HexMap(10, 10)
        game = Game(game_map, ["Player1", "Player2"])
        
        # Create victory point tiles
        vp_coord1 = HexCoordinate(5, 5)
        vp_coord2 = HexCoordinate(6, 6)
        game_map.set_tile(vp_coord1, HexTile(TerrainType.CITY, victory_points=5))
        game_map.set_tile(vp_coord2, HexTile(TerrainType.CITY, victory_points=3))
        
        # Place units
        unit1 = Unit("P1 Infantry", 3, 0, 4, 3)
        unit2 = Unit("P2 Infantry", 3, 0, 4, 3)
        
        game_map.place_unit(vp_coord1, unit1)
        game_map.place_unit(vp_coord2, unit2)
        
        game.register_unit("Player1", unit1)
        game.register_unit("Player2", unit2)
        
        game.calculate_victory_points()
        
        self.assertEqual(game.victory_points["Player1"], 5)
        self.assertEqual(game.victory_points["Player2"], 3)
    
    def test_deterministic_combat(self):
        """Test that seeded random produces deterministic combat results."""
        game_map1 = HexMap(10, 10)
        game_map2 = HexMap(10, 10)
        
        # Create two games with the same seed
        game1 = Game(game_map1, ["P1", "P2"], random_seed=42)
        game2 = Game(game_map2, ["P1", "P2"], random_seed=42)
        
        # Set up identical scenarios
        coord1 = HexCoordinate(5, 5)
        coord2 = HexCoordinate(6, 5)
        
        game_map1.set_tile(coord1, HexTile(TerrainType.PLAINS))
        game_map1.set_tile(coord2, HexTile(TerrainType.PLAINS))
        game_map2.set_tile(coord1, HexTile(TerrainType.PLAINS))
        game_map2.set_tile(coord2, HexTile(TerrainType.PLAINS))
        
        attacker1 = Unit("Att1", 3, 0, 5, 3)
        defender1 = Unit("Def1", 3, 0, 4, 3)
        attacker2 = Unit("Att2", 3, 0, 5, 3)
        defender2 = Unit("Def2", 3, 0, 4, 3)
        
        # Both games should produce identical results
        result1 = game1.resolve_melee_combat(attacker1, coord1, defender1, coord2)
        result2 = game2.resolve_melee_combat(attacker2, coord1, defender2, coord2)
        
        self.assertEqual(result1.attacker_hits, result2.attacker_hits)
        self.assertEqual(result1.defender_hits, result2.defender_hits)
        self.assertEqual(result1.attacker_destroyed, result2.attacker_destroyed)
        self.assertEqual(result1.defender_destroyed, result2.defender_destroyed)


if __name__ == "__main__":
    unittest.main()
