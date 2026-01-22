"""
Example demonstration of the wargame framework.
Shows how to set up and play a simple game scenario.
"""

from terrain import TerrainType, HexTile
from unit import Unit
from hexmap import HexMap, HexCoordinate
from game import Game


def create_sample_map() -> HexMap:
    """
    Create a sample game map with varied terrain.
    
    Returns:
        A configured HexMap instance
    """
    # Create a 10x10 hex map
    game_map = HexMap(10, 10)
    
    # Add terrain tiles
    for q in range(10):
        for r in range(10):
            coord = HexCoordinate(q, r)
            
            # Create varied terrain
            if q == 5 and r == 5:
                # Central city with victory points
                tile = HexTile(TerrainType.CITY, victory_points=5)
            elif (q + r) % 5 == 0:
                # Hills scattered across map
                tile = HexTile(TerrainType.HILL)
            elif q == 0 or q == 9:
                # Mountains at edges
                tile = HexTile(TerrainType.MOUNTAIN)
            elif r == 5:
                # River running horizontally
                tile = HexTile(TerrainType.RIVER)
            elif (q == 2 or q == 7) and (r % 2 == 0):
                # Some forests
                tile = HexTile(TerrainType.FOREST)
            else:
                # Default to plains
                tile = HexTile(TerrainType.PLAINS)
            
            game_map.set_tile(coord, tile)
    
    # Add a few victory point locations
    game_map.set_tile(HexCoordinate(2, 2), HexTile(TerrainType.CITY, victory_points=3))
    game_map.set_tile(HexCoordinate(7, 7), HexTile(TerrainType.CITY, victory_points=3))
    
    return game_map


def create_sample_units():
    """
    Create sample units for demonstration.
    
    Returns:
        Tuple of (player1_units, player2_units)
    """
    # Player 1 units (RED)
    red_infantry = Unit(
        name="Red Infantry",
        movement=3,
        ranged_attack=0,
        melee_attack=4,
        defense=3,
        custom_properties={"player": "Player1", "color": "red"}
    )
    
    red_cavalry = Unit(
        name="Red Cavalry",
        movement=5,
        ranged_attack=0,
        melee_attack=5,
        defense=2,
        custom_properties={"player": "Player1", "color": "red"}
    )
    
    red_archer = Unit(
        name="Red Archer",
        movement=2,
        ranged_attack=4,
        melee_attack=2,
        defense=2,
        custom_properties={"player": "Player1", "color": "red"}
    )
    
    # Player 2 units (BLUE)
    blue_infantry = Unit(
        name="Blue Infantry",
        movement=3,
        ranged_attack=0,
        melee_attack=4,
        defense=3,
        custom_properties={"player": "Player2", "color": "blue"}
    )
    
    blue_cavalry = Unit(
        name="Blue Cavalry",
        movement=5,
        ranged_attack=0,
        melee_attack=5,
        defense=2,
        custom_properties={"player": "Player2", "color": "blue"}
    )
    
    blue_archer = Unit(
        name="Blue Archer",
        movement=2,
        ranged_attack=4,
        melee_attack=2,
        defense=2,
        custom_properties={"player": "Player2", "color": "blue"}
    )
    
    return ([red_infantry, red_cavalry, red_archer], 
            [blue_infantry, blue_cavalry, blue_archer])


def run_example_game():
    """Run a simple example game scenario."""
    print("=" * 60)
    print("Wargame Framework - Example Scenario")
    print("=" * 60)
    
    # Create the map
    print("\n1. Creating game map...")
    game_map = create_sample_map()
    print(f"   Map size: {game_map.width}x{game_map.height}")
    
    # Create units
    print("\n2. Creating units...")
    player1_units, player2_units = create_sample_units()
    
    # Initialize game
    print("\n3. Initializing game...")
    game = Game(game_map, ["Player1", "Player2"])
    
    # Place Player 1 units
    print("\n4. Placing Player 1 units...")
    game_map.place_unit(HexCoordinate(1, 1), player1_units[0])
    game_map.place_unit(HexCoordinate(1, 2), player1_units[1])
    game_map.place_unit(HexCoordinate(1, 3), player1_units[2])
    
    for unit in player1_units:
        game.register_unit("Player1", unit)
    print(f"   Placed {len(player1_units)} units for Player1")
    
    # Place Player 2 units
    print("\n5. Placing Player 2 units...")
    game_map.place_unit(HexCoordinate(8, 8), player2_units[0])
    game_map.place_unit(HexCoordinate(8, 7), player2_units[1])
    game_map.place_unit(HexCoordinate(8, 6), player2_units[2])
    
    for unit in player2_units:
        game.register_unit("Player2", unit)
    print(f"   Placed {len(player2_units)} units for Player2")
    
    # Display initial game state
    print("\n6. Initial game state:")
    state = game.get_game_state()
    print(f"   Turn: {state['turn']}")
    print(f"   Current Player: {state['current_player']}")
    print(f"   Phase: {state['phase']}")
    print(f"   Victory Points: {state['victory_points']}")
    
    # Simulate Turn 1 - Player 1 movement phase
    print("\n7. Turn 1 - Player 1 Movement Phase")
    print(f"   Moving Red Infantry from (1,1) to (2,1)...")
    
    infantry_pos = HexCoordinate(1, 1)
    new_pos = HexCoordinate(2, 1)
    
    infantry = game_map.get_unit(infantry_pos)
    print(f"   Infantry movement before: {infantry.current_movement}")
    
    success = game_map.move_unit(infantry_pos, new_pos)
    print(f"   Move successful: {success}")
    print(f"   Infantry movement after: {infantry.current_movement}")
    
    # Show terrain effect
    terrain_tile = game_map.get_tile(new_pos)
    print(f"   Terrain at destination: {terrain_tile.terrain.value}")
    print(f"   Movement cost: {terrain_tile.movement_cost}")
    
    # Simulate attack phase
    print("\n8. Turn 1 - Player 1 Attack Phase")
    game.start_attack_phase()
    state = game.get_game_state()
    print(f"   Current phase: {state['phase']}")
    
    # End turn
    print("\n9. Ending turn...")
    game.end_turn()
    state = game.get_game_state()
    print(f"   New turn: {state['turn']}")
    print(f"   New current player: {state['current_player']}")
    print(f"   Phase: {state['phase']}")
    
    # Demonstrate combat
    print("\n10. Combat Demonstration")
    print("   Setting up combat scenario...")
    
    # Move units closer for combat demonstration
    attacker_coord = HexCoordinate(5, 4)
    defender_coord = HexCoordinate(5, 5)
    
    # Create test units for combat
    attacker = Unit("Attacker", 3, 0, 5, 3)
    defender = Unit("Defender", 3, 0, 4, 3)
    
    game_map.place_unit(attacker_coord, attacker)
    game_map.place_unit(defender_coord, defender)
    
    print(f"   Attacker: {attacker}")
    print(f"   Defender: {defender}")
    print(f"   Defender terrain: {game_map.get_tile(defender_coord).terrain.value}")
    print(f"   Defender terrain bonus: +{game_map.get_tile(defender_coord).defense_bonus}")
    
    result = game.resolve_melee_combat(attacker, attacker_coord, defender, defender_coord)
    print(f"\n   Combat result:")
    print(f"   - Attacker hits: {result.attacker_hits}")
    print(f"   - Defender hits: {result.defender_hits}")
    print(f"   - Attacker destroyed: {result.attacker_destroyed}")
    print(f"   - Defender destroyed: {result.defender_destroyed}")
    
    print("\n" + "=" * 60)
    print("Example completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    run_example_game()
