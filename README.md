# SPICombat
Generic engine designed to play old SPI wargames

## Overview

SPICombat is a Python framework for creating hexagonal tile-based wargames. The framework provides a complete system for managing hexagonal maps, military units, turn-based gameplay, and combat resolution.

## Features

- **Hexagonal Map System**: Uses axial coordinate system for hexagonal tiles
- **Varied Terrain Types**: Cities, rivers, hills, mountains, roads, forests, swamps, deserts, and plains
- **Terrain Effects**: Each terrain type affects movement cost and provides defense bonuses
- **Military Units**: Customizable units with movement, ranged attack, melee attack, and defense properties
- **Turn-Based Gameplay**: Structured turns with movement and attack phases
- **Combat System**: Melee and ranged combat with terrain bonuses
- **Victory Points**: Map tiles can have associated victory points for objective-based gameplay

## Quick Start

### Running the Example

```bash
python3 example.py
```

This runs a demonstration showing:
- Map creation with varied terrain
- Unit placement and registration
- Turn management and phase transitions
- Movement with terrain effects
- Combat resolution

### Running Tests

```bash
python3 -m unittest test_framework.py -v
```

## Framework Components

### 1. Terrain Module (`terrain.py`)

Defines terrain types and hexagonal tile properties.

```python
from terrain import TerrainType, HexTile

# Create a city tile with victory points
city = HexTile(TerrainType.CITY, victory_points=5)

# Create a mountain tile
mountain = HexTile(TerrainType.MOUNTAIN)
print(f"Movement cost: {mountain.movement_cost}")  # 3.0
print(f"Defense bonus: {mountain.defense_bonus}")  # +3
```

**Available Terrain Types:**
- `PLAINS` - Base terrain (movement: 1.0, defense: 0)
- `CITY` - Urban areas (movement: 1.0, defense: +2)
- `RIVER` - Water obstacles (movement: 2.0, defense: +1)
- `HILL` - Elevated terrain (movement: 1.5, defense: +1)
- `MOUNTAIN` - High elevation (movement: 3.0, defense: +3)
- `ROAD` - Improved movement (movement: 0.5, defense: 0)
- `FOREST` - Wooded areas (movement: 2.0, defense: +1)
- `SWAMP` - Difficult terrain (movement: 2.5, defense: 0)
- `DESERT` - Arid terrain (movement: 1.5, defense: 0)

### 2. Unit Module (`unit.py`)

Defines military units with various capabilities.

```python
from unit import Unit

# Create an infantry unit
infantry = Unit(
    name="Infantry",
    movement=3,
    ranged_attack=0,
    melee_attack=4,
    defense=3,
    custom_properties={"morale": 5, "experience": "veteran"}
)

# Create an archer with ranged capability
archer = Unit(
    name="Archer",
    movement=2,
    ranged_attack=4,
    melee_attack=2,
    defense=2
)
```

### 3. Hex Map Module (`hexmap.py`)

Manages the hexagonal game board.

```python
from hexmap import HexMap, HexCoordinate

# Create a 10x10 hex map
game_map = HexMap(10, 10)

# Add terrain tiles
coord = HexCoordinate(5, 5)
game_map.set_tile(coord, HexTile(TerrainType.CITY, victory_points=5))

# Place units
unit = Unit("Infantry", 3, 0, 4, 3)
game_map.place_unit(coord, unit)

# Move units
game_map.move_unit(coord, HexCoordinate(6, 5))
```

**Hex Coordinate System:**
- Uses axial coordinates (q, r)
- Six neighbors for each hex
- Distance calculation for range checks

### 4. Game Module (`game.py`)

Manages turn-based gameplay and combat.

```python
from game import Game, TurnPhase

# Initialize game
game = Game(game_map, ["Player1", "Player2"])

# Register units to players
game.register_unit("Player1", unit1)
game.register_unit("Player2", unit2)

# Game flow
game.start_movement_phase()  # Units can move
game.start_attack_phase()    # Units can attack
game.end_turn()              # Next player's turn

# Combat
result = game.resolve_melee_combat(attacker, attacker_pos, defender, defender_pos)
result = game.resolve_ranged_combat(attacker, attacker_pos, defender, defender_pos)

# Check game state
state = game.get_game_state()
print(f"Turn: {state['turn']}")
print(f"Victory Points: {state['victory_points']}")
```

## Creating Your Own Game

Here's a minimal example to create your own game:

```python
from terrain import TerrainType, HexTile
from unit import Unit
from hexmap import HexMap, HexCoordinate
from game import Game

# 1. Create the map
game_map = HexMap(10, 10)

# 2. Add terrain
for q in range(10):
    for r in range(10):
        coord = HexCoordinate(q, r)
        tile = HexTile(TerrainType.PLAINS)
        game_map.set_tile(coord, tile)

# Add special locations
game_map.set_tile(HexCoordinate(5, 5), HexTile(TerrainType.CITY, victory_points=10))

# 3. Create units
player1_unit = Unit("Red Army", movement=3, ranged_attack=0, melee_attack=5, defense=4)
player2_unit = Unit("Blue Army", movement=3, ranged_attack=0, melee_attack=5, defense=4)

# 4. Initialize game
game = Game(game_map, ["Player1", "Player2"])

# 5. Place units
game_map.place_unit(HexCoordinate(1, 1), player1_unit)
game_map.place_unit(HexCoordinate(8, 8), player2_unit)

# 6. Register units
game.register_unit("Player1", player1_unit)
game.register_unit("Player2", player2_unit)

# 7. Play!
game.start_movement_phase()
# ... your game logic here
```

## Architecture

The framework is designed with modularity and extensibility in mind:

- **Separation of Concerns**: Each module handles a specific aspect (terrain, units, map, game logic)
- **Extensible**: Easy to add new terrain types, unit types, or custom properties
- **Testable**: Comprehensive unit tests for all major components
- **Clear APIs**: Well-documented methods and classes

## License

This project is open source and available under standard licensing terms.
