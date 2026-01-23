"""
Map Editor for SPICombat - Create and edit hexagonal maps.
"""

import pygame
import sys
import json
from typing import Optional, Dict
from hex_grid import HexGrid, HexCoord
from terrain import HexTile, TerrainType, TerrainDatabase
from renderer import GameRenderer
import math


class MapEditor:
    """Map editor for creating and editing game maps."""
    
    def __init__(self, map_width: int = 15, map_height: int = 12):
        pygame.init()
        
        # Get screen dimensions
        display_info = pygame.display.Info()
        self.screen_width = display_info.current_w
        self.screen_height = display_info.current_h
        
        # Create map grid
        self.grid = HexGrid(map_width, map_height)
        self.hex_size = 40
        
        # Initialize all tiles as plains
        self._initialize_plains()
        
        # UI state
        self.selected_terrain = TerrainType.PLAINS
        
        # Camera system
        self.camera_x = 0
        self.camera_y = 0
        self.camera_speed = 20
        
        # Calculate map dimensions
        self.map_width = self.hex_size * 3/2 * (self.grid.width - 1) + self.hex_size * 2
        self.map_height = self.hex_size * math.sqrt(3) * self.grid.height + self.hex_size
        
        # UI panel
        self.ui_panel_width = 300
        self.base_offset_x = self.hex_size
        self.base_offset_y = self.hex_size
        
        # Setup display
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("SPICombat - Map Editor")
        
        # Colors
        self.COLOR_SELECTED = (255, 255, 0)
        self.COLOR_GRID = (50, 50, 50)
        self.COLOR_TEXT = (255, 255, 255)
        self.COLOR_UI_BG = (40, 40, 40)
        self.COLOR_BUTTON_BG = (60, 60, 60)
        self.COLOR_BUTTON_SELECTED = (100, 100, 255)
        
        # Fonts
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_large = pygame.font.Font(None, 36)
    
    def _initialize_plains(self):
        """Initialize all tiles as plains."""
        for coord in self.grid.hexes.keys():
            self.grid.hexes[coord] = HexTile(TerrainType.PLAINS)
    
    def hex_to_pixel(self, coord: HexCoord) -> tuple:
        """Convert hex coordinates to screen pixel coordinates."""
        x, y = coord.to_pixel(self.hex_size)
        return (x + self.base_offset_x - self.camera_x, 
                y + self.base_offset_y - self.camera_y)
    
    def pixel_to_hex(self, x: float, y: float) -> HexCoord:
        """Convert screen pixel coordinates to hex coordinates."""
        adj_x = x - self.base_offset_x + self.camera_x
        adj_y = y - self.base_offset_y + self.camera_y
        return HexCoord.from_pixel(adj_x, adj_y, self.hex_size)
    
    def move_camera(self, dx: int, dy: int):
        """Move the camera by dx, dy pixels."""
        self.camera_x += dx
        self.camera_y += dy
        self._clamp_camera()
    
    def _clamp_camera(self):
        """Ensure camera stays within map bounds."""
        viewport_width = self.screen_width - self.ui_panel_width
        viewport_height = self.screen_height
        
        max_camera_x = max(0, self.map_width - viewport_width + self.base_offset_x * 2)
        max_camera_y = max(0, self.map_height - viewport_height + self.base_offset_y * 2)
        
        self.camera_x = max(0, min(self.camera_x, max_camera_x))
        self.camera_y = max(0, min(self.camera_y, max_camera_y))
    
    def is_hex_visible(self, coord: HexCoord) -> bool:
        """Check if a hex is visible in the current viewport."""
        pixel_pos = self.hex_to_pixel(coord)
        viewport_width = self.screen_width - self.ui_panel_width
        margin = self.hex_size * 2
        
        return (-margin <= pixel_pos[0] <= viewport_width + margin and
                -margin <= pixel_pos[1] <= self.screen_height + margin)
    
    def draw_hexagon(self, surface, center: tuple, color: tuple, 
                     border_color: tuple = None, border_width: int = 1):
        """Draw a hexagon at the given center position."""
        angles = [60 * i for i in range(6)]
        points = []
        for angle in angles:
            x = center[0] + self.hex_size * math.cos(math.radians(angle))
            y = center[1] + self.hex_size * math.sin(math.radians(angle))
            points.append((x, y))
        
        pygame.draw.polygon(surface, color, points)
        
        if border_color:
            pygame.draw.polygon(surface, border_color, points, border_width)
    
    def draw_map(self):
        """Draw the hex map with terrain."""
        for coord, tile in self.grid.hexes.items():
            if tile and self.is_hex_visible(coord):
                center = self.hex_to_pixel(coord)
                color = tile.properties.color
                border_color = self.COLOR_GRID
                border_width = 1
                
                self.draw_hexagon(self.screen, center, color, border_color, border_width)
    
    def draw_ui_panel(self):
        """Draw the UI panel on the right side."""
        panel_x = self.screen_width - self.ui_panel_width
        panel_width = self.ui_panel_width
        
        # Background
        pygame.draw.rect(self.screen, self.COLOR_UI_BG,
                        (panel_x, 0, panel_width, self.screen_height))
        
        # Title
        y_offset = 20
        title = self.font_large.render("Map Editor", True, self.COLOR_TEXT)
        self.screen.blit(title, (panel_x + 10, y_offset))
        y_offset += 50
        
        # Map info
        info_text = self.font_small.render(f"Size: {self.grid.width}x{self.grid.height}", 
                                          True, self.COLOR_TEXT)
        self.screen.blit(info_text, (panel_x + 10, y_offset))
        y_offset += 30
        
        # Terrain selector
        terrain_title = self.font_medium.render("Terrain Types:", True, self.COLOR_TEXT)
        self.screen.blit(terrain_title, (panel_x + 10, y_offset))
        y_offset += 40
        
        # Terrain buttons
        self.terrain_buttons = {}
        button_height = 35
        button_spacing = 5
        
        for terrain_type in TerrainType:
            props = TerrainDatabase.get(terrain_type)
            
            # Button background
            button_color = self.COLOR_BUTTON_SELECTED if terrain_type == self.selected_terrain else self.COLOR_BUTTON_BG
            button_rect = pygame.Rect(panel_x + 10, y_offset, panel_width - 20, button_height)
            pygame.draw.rect(self.screen, button_color, button_rect)
            pygame.draw.rect(self.screen, self.COLOR_GRID, button_rect, 2)
            
            # Color swatch
            swatch_size = 25
            swatch_rect = pygame.Rect(panel_x + 15, y_offset + 5, swatch_size, swatch_size)
            pygame.draw.rect(self.screen, props.color, swatch_rect)
            pygame.draw.rect(self.screen, self.COLOR_TEXT, swatch_rect, 1)
            
            # Terrain name
            text = self.font_small.render(props.name, True, self.COLOR_TEXT)
            self.screen.blit(text, (panel_x + 50, y_offset + 8))
            
            # Store button for click detection
            self.terrain_buttons[terrain_type] = button_rect
            
            y_offset += button_height + button_spacing
        
        # Instructions
        y_offset += 30
        pygame.draw.line(self.screen, self.COLOR_GRID,
                        (panel_x + 10, y_offset),
                        (panel_x + panel_width - 10, y_offset), 2)
        y_offset += 20
        
        instructions = [
            "Controls:",
            "- Click terrain to select",
            "- Click map to paint",
            "- Arrow/WASD: Pan camera",
            "- S: Save map",
            "- L: Load map",
            "- N: New map",
            "- ESC/Q: Exit"
        ]
        
        for line in instructions:
            text = self.font_small.render(line, True, self.COLOR_TEXT)
            self.screen.blit(text, (panel_x + 10, y_offset))
            y_offset += 25
    
    def handle_click(self, pos: tuple):
        """Handle mouse clicks."""
        x, y = pos
        
        # Check if click is in UI panel
        panel_x = self.screen_width - self.ui_panel_width
        if x >= panel_x:
            # Check terrain buttons
            for terrain_type, button_rect in self.terrain_buttons.items():
                if button_rect.collidepoint(pos):
                    self.selected_terrain = terrain_type
                    return
        else:
            # Paint terrain on map
            coord = self.pixel_to_hex(x, y)
            if self.grid.is_valid(coord):
                self.grid.hexes[coord] = HexTile(self.selected_terrain)
    
    def save_map(self, filename: str = "maps/custom_map.json"):
        """Save the current map to a file."""
        import os
        
        # Create maps directory if it doesn't exist
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        map_data = {
            "width": self.grid.width,
            "height": self.grid.height,
            "tiles": {}
        }
        
        for coord, tile in self.grid.hexes.items():
            key = f"{coord.q},{coord.r}"
            map_data["tiles"][key] = tile.terrain_type.value
        
        with open(filename, 'w') as f:
            json.dump(map_data, f, indent=2)
        
        print(f"Map saved to {filename}")
    
    def load_map(self, filename: str = "maps/custom_map.json"):
        """Load a map from a file."""
        try:
            with open(filename, 'r') as f:
                map_data = json.load(f)
            
            # Resize grid if needed
            if map_data["width"] != self.grid.width or map_data["height"] != self.grid.height:
                self.grid = HexGrid(map_data["width"], map_data["height"])
                self._initialize_plains()
            
            # Load tiles
            for key, terrain_value in map_data["tiles"].items():
                q, r = map(int, key.split(','))
                coord = HexCoord(q, r)
                terrain_type = TerrainType(terrain_value)
                self.grid.hexes[coord] = HexTile(terrain_type)
            
            print(f"Map loaded from {filename}")
        except FileNotFoundError:
            print(f"File {filename} not found")
        except Exception as e:
            print(f"Error loading map: {e}")
    
    def new_map(self, width: int, height: int):
        """Create a new map with specified dimensions."""
        self.grid = HexGrid(width, height)
        self._initialize_plains()
        
        # Recalculate map dimensions
        self.map_width = self.hex_size * 3/2 * (self.grid.width - 1) + self.hex_size * 2
        self.map_height = self.hex_size * math.sqrt(3) * self.grid.height + self.hex_size
        
        # Reset camera
        self.camera_x = 0
        self.camera_y = 0
        
        print(f"New map created: {width}x{height}")
    
    def render(self):
        """Render the entire editor."""
        self.screen.fill((0, 0, 0))
        self.draw_map()
        self.draw_ui_panel()
        pygame.display.flip()
    
    def run(self):
        """Main editor loop."""
        clock = pygame.time.Clock()
        running = True
        
        print("=" * 50)
        print("SPICombat - Map Editor")
        print("=" * 50)
        print("Use the terrain selector on the right to choose terrain types")
        print("Click on the map to paint terrain")
        print("=" * 50)
        
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                        running = False
                    
                    elif event.key == pygame.K_s:
                        self.save_map()
                    
                    elif event.key == pygame.K_l:
                        self.load_map()
                    
                    elif event.key == pygame.K_n:
                        # Prompt for new map size (for now, use default)
                        self.new_map(20, 15)
            
            # Handle continuous key presses for camera panning
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.move_camera(-self.camera_speed, 0)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.move_camera(self.camera_speed, 0)
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.move_camera(0, -self.camera_speed)
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.move_camera(0, self.camera_speed)
            
            # Render
            self.render()
            
            # Cap framerate
            clock.tick(60)
        
        pygame.quit()
        sys.exit()


def main():
    """Entry point for map editor."""
    import argparse
    
    parser = argparse.ArgumentParser(description='SPICombat Map Editor')
    parser.add_argument('--width', type=int, default=15, help='Map width (default: 15)')
    parser.add_argument('--height', type=int, default=12, help='Map height (default: 12)')
    args = parser.parse_args()
    
    editor = MapEditor(args.width, args.height)
    editor.run()


if __name__ == "__main__":
    main()
