# SPICombat Map Editor

A visual map editor for creating custom hexagonal battle maps.

## Usage

### Starting the Editor

```bash
# Default map size (15x12)
python3 map_editor.py

# Custom map size
python3 map_editor.py --width 20 --height 15
```

## Features

### Map Creation
- **New Map**: Press `N` to create a new map (currently creates 20x15, can be modified)
- Maps are initialized with plains terrain by default

### Terrain Painting
1. Click on a terrain type in the right panel to select it
2. Click on hexes in the map to paint them with the selected terrain
3. Available terrain types:
   - Plains (light green) - Basic terrain
   - Forest (dark green) - Provides cover, slows movement
   - Hills (brown) - High ground advantage
   - Mountains (gray) - Difficult terrain
   - Water (blue) - Impassable
   - Road (gray) - Fast movement
   - City (silver) - Urban terrain with good defense
   - Swamp (olive) - Slow, marshy terrain

### Camera Controls
- **Arrow Keys** or **WASD**: Pan the camera to view different parts of large maps
- The camera smoothly scrolls when keys are held down

### Save and Load
- **Press S**: Save map to `maps/custom_map.json`
- **Press L**: Load map from `maps/custom_map.json`

### Exit
- **Press Q** or **ESC**: Exit the editor

## Map File Format

Maps are saved as JSON files with the following structure:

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

## Using Custom Maps in Game

To play with a custom map:

```bash
python3 main.py --map maps/custom_map.json
```

## Tips

1. **Plan Your Map**: Consider unit placement, strategic positions, and movement paths
2. **Use Terrain Strategically**: 
   - Place forests and cities near objectives for defensive positions
   - Use roads for quick reinforcement routes
   - Mountains can block movement and create natural barriers
3. **Test Your Maps**: Load them in the game to verify balance and playability
4. **Save Often**: Press S regularly to save your work

## Keyboard Reference

| Key | Action |
|-----|--------|
| Left Click | Paint terrain / Select terrain type |
| Arrow Keys / WASD | Pan camera |
| S | Save map |
| L | Load map |
| N | New map |
| Q / ESC | Exit |
