# SPICombat - Hexagonal Wargame Framework

A Python-based framework for turn-based wargames on hexagonal maps, inspired by classic SPI board wargames.

## Features

- **Hexagonal Grid System**: Rectangular layout using odd-q offset coordinates for efficient hex map management
- **Full-Screen Display**: Automatically adapts to your screen resolution
- **Camera System**: Pan large maps with arrow keys or WASD for smooth navigation
- **Map Editor**: Visual tool to create custom battle maps with terrain painting
- **Terrain Effects**: Multiple terrain types (plains, forests, hills, mountains, etc.) that affect:
  - Unit movement costs
  - Defense bonuses
  - Line of sight
- **Military Units**: Classical military unit types with distinct properties:
  - Infantry
  - Cavalry
  - Artillery
  - Armor (Tanks)
  - Recon
  - Anti-Tank
- **Custom Unit Images**: Support for PNG/JPG images for units with automatic fallback to colored squares
- **Turn-Based Gameplay**: 
  - Two phases per turn: Movement and Combat
  - Two teams: Blue and Red
- **Combat System**: Realistic combat resolution with terrain modifiers and HP tracking
- **Pygame Visualization**: Interactive graphical interface with:
  - Rectangular hexagonal map rendering
  - Unit images or NATO-style square icons
  - Movement and attack range highlighting
  - Health bars for all units
  - UI panel with game information
- **Custom Map Support**: Load and save custom maps in JSON format

## Installation

### From Source

#### Requirements
- Python 3.8 or higher
- pygame

Install dependencies:

**Using pip:**
```bash
pip install pygame
```

**Using apt (Debian/Ubuntu):**
```bash
sudo apt install python3-pygame
```

### Standalone Executables

Pre-built executables are available for Windows and Linux that don't require Python installation.

Download the appropriate package from the releases page:
- `SPICombat-Windows.zip` - For Windows users
- `SPICombat-Linux.zip` - For Linux users

Extract and run the executables directly. See [BUILD.md](BUILD.md) for building your own distributables.

## Running the Game

### Main Game

```bash
# Play with randomly generated terrain
python3 main.py

# Play with a custom map
python3 main.py --map maps/custom_map.json

# Specify map size (if not using custom map)
python3 main.py --width 25 --height 20
```

### Map Editor

Create custom battle maps with the visual editor:

```bash
# Start with default size (15x12)
python3 map_editor.py

# Start with custom size
python3 map_editor.py --width 30 --height 25
```

See [MAP_EDITOR.md](MAP_EDITOR.md) for detailed editor instructions.

## Controls

### Main Game
- **Left Click**: Select unit or issue move/attack command
- **Arrow Keys / WASD**: Pan camera (for large maps)
- **SPACE**: Advance to next phase
- **ESC**: Deselect current unit
- **Q**: Quit game

### Map Editor
- **Left Click**: Paint terrain / Select terrain type
- **Arrow Keys / WASD**: Pan camera
- **S**: Save map
- **L**: Load map
- **N**: New map
- **Q / ESC**: Exit editor

## Game Rules

### Turn Structure
1. **Movement Phase**: Move your units on the map
   - Each unit has a movement allowance
   - Terrain affects movement cost
   - Cannot move through enemy units
   
2. **Combat Phase**: Attack enemy units
   - Select your unit, then click an enemy in range
   - Each unit can attack once per turn
   - Combat results depend on attack/defense strengths and terrain

### Unit Properties

| Unit Type | Movement | Attack | Defense | Range |
|-----------|----------|--------|---------|-------|
| Infantry  | 3        | 6      | 8       | 1     |
| Cavalry   | 6        | 8      | 6       | 1     |
| Artillery | 2        | 12     | 4       | 3     |
| Armor     | 5        | 10     | 10      | 1     |
| Recon     | 8        | 4      | 5       | 1     |
| Anti-Tank | 3        | 10     | 6       | 2     |

### Terrain Effects

| Terrain   | Movement Cost | Defense Bonus | Blocks LOS |
|-----------|--------------|---------------|------------|
| Plains    | 1            | 0%            | No         |
| Forest    | 2            | +20%          | Yes        |
| Hills     | 2            | +30%          | No         |
| Mountains | 3            | +50%          | Yes        |
| Road      | 0.5          | -10%          | No         |
| City      | 1            | +40%          | Yes        |
| Swamp     | 3            | +10%          | No         |
| Water     | Impassable   | -             | No         |

## Code Structure

```
SPICombat/
├── main.py           # Main game loop and entry point
├── map_editor.py     # Visual map editor for creating custom maps
├── game_state.py     # Game state management and turn logic
├── hex_grid.py       # Hexagonal grid system and pathfinding
├── terrain.py        # Terrain types and properties
├── units.py          # Unit classes and combat resolution
├── renderer.py       # Pygame visualization with camera system
├── requirements.txt  # Python dependencies
├── images/           # Unit image files (optional)
│   ├── blue_infantry.png
│   ├── red_infantry.png
│   ├── blue_cavalry.png
│   └── ...
├── maps/             # Custom map files (JSON)
│   └── custom_map.json
├── README.md         # This file
└── MAP_EDITOR.md     # Map editor documentation
```

## Architecture

### Camera System
The game now supports maps of any size with a camera/viewport system:
- Window size is fixed and adapts to your screen resolution
- Camera can be panned using arrow keys or WASD
- Only visible hexes are rendered for optimal performance
- Camera automatically clamps to map boundaries

### Hex Coordinate System
The framework uses **odd-q offset coordinates** for rectangular hexagonal grid layout. Internally, it uses axial coordinates (q, r) for efficient hex operations like distance calculation, neighbor finding, and pathfinding. Odd columns are offset down by half a hex height to create the classic interlocking hex pattern.

### Map Files
Custom maps are stored as JSON files with the following structure:
```json
{
  "width": 15,
  "height": 12,
  "tiles": {
    "0,0": "plains",
    "0,1": "forest",
    "1,0": "hills"
  }
}
```

Maps can be created using the visual map editor and loaded in the main game.

### Custom Unit Images
To use custom images for units, place PNG or JPG files in the `images/` directory with the naming convention:
```
{team}_{unit_type}.png
```

Examples:
- `blue_infantry.png`
- `red_cavalry.png`
- `blue_artillery.png`

Images are automatically scaled to fit hexagons. If an image is not found, the game falls back to colored squares with text labels.

### Game Flow
```
GameState
  ├── HexGrid (terrain map)
  ├── Units (dictionary of all units)
  └── Game Logic (turns, phases, selection)

GameRenderer
  ├── Draw map with terrain
  ├── Highlight movement/attack ranges
  ├── Render units with icons
  └── Display UI panel
```

## Extending the Framework

### Adding New Unit Types
Edit `units.py` and add to the `UnitType` enum and `UnitDatabase.UNIT_DATA`:

```python
class UnitType(Enum):
    YOUR_NEW_UNIT = "your_new_unit"

# In UnitDatabase.UNIT_DATA:
UnitType.YOUR_NEW_UNIT: UnitStats(
    name="Your Unit",
    movement_allowance=4,
    attack_strength=7,
    defense_strength=7,
    range=2,
    icon_symbol="⬛"
)
```

### Adding New Terrain Types
Edit `terrain.py` and add to the `TerrainType` enum and `TerrainDatabase.TERRAIN_DATA`:

```python
class TerrainType(Enum):
    YOUR_TERRAIN = "your_terrain"

# In TerrainDatabase.TERRAIN_DATA:
TerrainType.YOUR_TERRAIN: TerrainProperties(
    name="Your Terrain",
    movement_cost=2.0,
    defense_bonus=15,
    blocks_los=False,
    passable=True,
    color=(R, G, B)
)
```

### Custom Scenarios
Create your own scenarios by modifying `setup_demo_scenario()` in `main.py`:

```python
def setup_custom_scenario(game: GameState):
    game.add_unit(UnitType.INFANTRY, Team.BLUE, HexCoord(1, 1))
    # Add more units...
```

## Future Enhancements

Potential features to add:
- ~~Map editor~~ ✅ Implemented
- ~~Camera system for large maps~~ ✅ Implemented  
- ~~Full-screen support~~ ✅ Implemented
- Save/Load game state
- AI opponents
- Campaign mode with multiple scenarios
- More unit types (air units, naval units)
- Supply system
- Zone of control
- Fortifications
- Weather effects
- Multiplayer support

## Credits

Hexagonal grid implementation based on the excellent guide at [Red Blob Games](https://www.redblobgames.com/grids/hexagons/).

## License

This framework is provided as-is for educational and personal use.
