"""
Pygame-based visualization for the hexagonal wargame.
"""

import pygame
import math
from typing import Tuple, Optional
from hex_grid import HexCoord
from game_state import GameState, GamePhase
from units import Team, UnitType


class GameRenderer:
    """Handles rendering the game using pygame."""
    
    def __init__(self, game_state: GameState, hex_size: int = 40, screen_width: int = 1280, screen_height: int = 720):
        pygame.init()
        
        self.game_state = game_state
        self.hex_size = hex_size
        
        # Fixed screen size
        self.ui_panel_width = 300
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        self.screen = pygame.display.set_mode((screen_width, screen_height))
        pygame.display.set_caption("SPICombat - Hexagonal Wargame")
        
        # Calculate actual map dimensions for camera bounds
        self.map_width = hex_size * 3/2 * (game_state.grid.width - 1) + hex_size * 2
        self.map_height = hex_size * math.sqrt(3) * game_state.grid.height + hex_size
        
        # Camera system - tracks top-left corner of viewport
        self.camera_x = 0
        self.camera_y = 0
        self.camera_speed = 20  # pixels per movement
        
        # Base offset for map padding
        self.base_offset_x = hex_size
        self.base_offset_y = hex_size
        
        # Current offset (base + camera)
        self.offset_x = self.base_offset_x
        self.offset_y = self.base_offset_y
        
        # Colors
        self.COLOR_SELECTED = (255, 255, 0)  # Yellow
        self.COLOR_REACHABLE = (100, 255, 100, 100)  # Light green
        self.COLOR_ATTACKABLE = (255, 100, 100, 100)  # Light red
        self.COLOR_GRID = (50, 50, 50)  # Dark gray
        self.COLOR_TEXT = (255, 255, 255)  # White
        self.COLOR_UI_BG = (40, 40, 40)  # Dark background
        
        # Fonts
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_large = pygame.font.Font(None, 36)
        # Load unit images
        self.unit_images = {}
        # Load images for each unit type and team
        for unit_type in UnitType:
            for team in Team:
                # Example: "images/blue_infantry.png"
                filename = f"images/{team.value}_{unit_type.value}.png"
                try:
                    image = pygame.image.load(filename)
                    # Scale to fit hex
                    image = pygame.transform.scale(image, (int(hex_size * 0.8), int(hex_size * 0.8)))
                    self.unit_images[(unit_type, team)] = image
                    print(f"Loaded: {filename}")
                except Exception as e:
                    print(f"Could not load {filename}: {e}")
        
    def hex_to_pixel(self, coord: HexCoord) -> Tuple[float, float]:
        """Convert hex coordinates to screen pixel coordinates."""
        x, y = coord.to_pixel(self.hex_size)
        return (x + self.offset_x - self.camera_x, y + self.offset_y - self.camera_y)
    
    def pixel_to_hex(self, x: float, y: float) -> HexCoord:
        """Convert screen pixel coordinates to hex coordinates."""
        adj_x = x - self.offset_x + self.camera_x
        adj_y = y - self.offset_y + self.camera_y
        return HexCoord.from_pixel(adj_x, adj_y, self.hex_size)
    
    def move_camera(self, dx: int, dy: int):
        """Move the camera by dx, dy pixels."""
        self.camera_x += dx
        self.camera_y += dy
        self._clamp_camera()
    
    def _clamp_camera(self):
        """Ensure camera stays within map bounds."""
        # Calculate viewport size (excluding UI panel)
        viewport_width = self.screen_width - self.ui_panel_width
        viewport_height = self.screen_height
        
        # Calculate max camera positions
        max_camera_x = max(0, self.map_width - viewport_width + self.base_offset_x * 2)
        max_camera_y = max(0, self.map_height - viewport_height + self.base_offset_y * 2)
        
        # Clamp camera position
        self.camera_x = max(0, min(self.camera_x, max_camera_x))
        self.camera_y = max(0, min(self.camera_y, max_camera_y))
    
    def is_hex_visible(self, coord: HexCoord) -> bool:
        """Check if a hex is visible in the current viewport."""
        pixel_pos = self.hex_to_pixel(coord)
        viewport_width = self.screen_width - self.ui_panel_width
        
        # Add margin for hexes partially visible
        margin = self.hex_size * 2
        
        return (-margin <= pixel_pos[0] <= viewport_width + margin and
                -margin <= pixel_pos[1] <= self.screen_height + margin)
    
    def draw_hexagon(self, surface, center: Tuple[float, float], 
                     color: Tuple[int, int, int], border_color: Tuple[int, int, int] = None,
                     border_width: int = 1):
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
        for coord, tile in self.game_state.grid.hexes.items():
            if tile and self.is_hex_visible(coord):  # Only draw visible hexes
                center = self.hex_to_pixel(coord)
                color = tile.properties.color
                
                # Highlight special hexes
                border_color = self.COLOR_GRID
                border_width = 1
                
                if (self.game_state.selected_unit and 
                    coord == self.game_state.selected_unit.position):
                    border_color = self.COLOR_SELECTED
                    border_width = 3
                
                self.draw_hexagon(self.screen, center, color, border_color, border_width)
    
    def draw_movement_range(self):
        """Draw reachable hexes for movement."""
        if not self.game_state.reachable_hexes:
            return
        
        # Create semi-transparent surface
        overlay = pygame.Surface((self.screen.get_width(), self.screen.get_height()))
        overlay.set_alpha(80)
        overlay.fill((0, 0, 0, 0))
        overlay.set_colorkey((0, 0, 0))
        
        for coord in self.game_state.reachable_hexes:
            if coord != self.game_state.selected_unit.position and self.is_hex_visible(coord):
                center = self.hex_to_pixel(coord)
                self.draw_hexagon(overlay, center, self.COLOR_REACHABLE)
        
        self.screen.blit(overlay, (0, 0))
    
    def draw_attack_range(self):
        """Draw attackable hexes."""
        if not self.game_state.attackable_hexes:
            return
        
        overlay = pygame.Surface((self.screen.get_width(), self.screen.get_height()))
        overlay.set_alpha(80)
        overlay.fill((0, 0, 0, 0))
        overlay.set_colorkey((0, 0, 0))
        
        for coord in self.game_state.attackable_hexes:
            if self.is_hex_visible(coord):
                center = self.hex_to_pixel(coord)
                self.draw_hexagon(overlay, center, self.COLOR_ATTACKABLE)
        
        self.screen.blit(overlay, (0, 0))
        overlay.set_alpha(80)
        overlay.fill((0, 0, 0, 0))
        overlay.set_colorkey((0, 0, 0))
        
        for coord in self.game_state.attackable_hexes:
            center = self.hex_to_pixel(coord)
            self.draw_hexagon(overlay, center, self.COLOR_ATTACKABLE)
        
        self.screen.blit(overlay, (0, 0))
    
    def draw_units(self):
        """Draw all units on the map."""
        for unit in self.game_state.units.values():
            if unit.is_alive and self.is_hex_visible(unit.position):  # Only draw visible units
                center = self.hex_to_pixel(unit.position)
                square_size = self.hex_size * 0.8
                
                # Try to draw image, fall back to square if not available
                if self.unit_images and (unit.unit_type, unit.team) in self.unit_images:
                    image = self.unit_images[(unit.unit_type, unit.team)]
                    image_rect = image.get_rect(center=center)
                    self.screen.blit(image, image_rect)
                else:
                    # Draw unit square
                    color = (0, 100, 255) if unit.team == Team.BLUE else (255, 50, 50)
                    
                    rect = pygame.Rect(
                        center[0] - square_size / 2,
                        center[1] - square_size / 2,
                        square_size,
                        square_size
                    )
                    pygame.draw.rect(self.screen, color, rect)
                    pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
                    
                    # Draw unit type icon (simplified)
                    icon_map = {
                        UnitType.INFANTRY: "I",
                        UnitType.CAVALRY: "C",
                        UnitType.ARTILLERY: "A",
                        UnitType.ARMOR: "T",
                        UnitType.RECON: "R",
                        UnitType.ANTI_TANK: "AT"
                    }
                    
                    icon_text = icon_map.get(unit.unit_type, "?")
                    text_surface = self.font_small.render(icon_text, True, (255, 255, 255))
                    text_rect = text_surface.get_rect(center=center)
                    self.screen.blit(text_surface, text_rect)
                
                # Draw HP bar (for both images and squares)
                hp_ratio = unit.get_strength_ratio()
                bar_width = square_size
                bar_height = 4
                bar_x = center[0] - bar_width / 2
                bar_y = center[1] + square_size / 2 + 4
                
                # Background
                pygame.draw.rect(self.screen, (100, 0, 0), 
                               (bar_x, bar_y, bar_width, bar_height))
                # HP
                pygame.draw.rect(self.screen, (0, 255, 0),
                               (bar_x, bar_y, bar_width * hp_ratio, bar_height))
    
    def draw_ui_panel(self):
        """Draw the UI panel on the right side."""
        panel_x = self.screen.get_width() - 290
        panel_width = 290
        
        # Background
        pygame.draw.rect(self.screen, self.COLOR_UI_BG,
                        (panel_x, 0, panel_width, self.screen.get_height()))
        
        y_offset = 20
        
        # Title
        title = self.font_large.render("SPICombat", True, self.COLOR_TEXT)
        self.screen.blit(title, (panel_x + 10, y_offset))
        y_offset += 50
        
        # Turn info
        turn_text = f"Turn: {self.game_state.current_turn}"
        team_color = "BLUE" if self.game_state.active_team == Team.BLUE else "RED"
        team_text = f"Active: {team_color}"
        phase_text = f"Phase: {self.game_state.current_phase.value.upper()}"
        
        self.screen.blit(self.font_medium.render(turn_text, True, self.COLOR_TEXT),
                        (panel_x + 10, y_offset))
        y_offset += 30
        
        color = (100, 150, 255) if self.game_state.active_team == Team.BLUE else (255, 100, 100)
        self.screen.blit(self.font_medium.render(team_text, True, color),
                        (panel_x + 10, y_offset))
        y_offset += 30
        
        self.screen.blit(self.font_medium.render(phase_text, True, self.COLOR_TEXT),
                        (panel_x + 10, y_offset))
        y_offset += 40
        
        # Selected unit info
        if self.game_state.selected_unit:
            unit = self.game_state.selected_unit
            
            pygame.draw.line(self.screen, self.COLOR_TEXT,
                           (panel_x + 10, y_offset),
                           (panel_x + panel_width - 10, y_offset), 2)
            y_offset += 20
            
            name_text = unit.base_stats.name
            self.screen.blit(self.font_medium.render(name_text, True, self.COLOR_TEXT),
                           (panel_x + 10, y_offset))
            y_offset += 30
            
            hp_text = f"HP: {unit.current_hp}/10"
            move_text = f"Movement: {unit.movement_remaining}/{unit.get_movement_allowance()}"
            attack_text = f"Attack: {unit.base_stats.attack_strength}"
            defense_text = f"Defense: {unit.base_stats.defense_strength}"
            range_text = f"Range: {unit.get_range()}"
            
            for text in [hp_text, move_text, attack_text, defense_text, range_text]:
                self.screen.blit(self.font_small.render(text, True, self.COLOR_TEXT),
                               (panel_x + 10, y_offset))
                y_offset += 25
        
        y_offset += 20
        
        # Controls
        pygame.draw.line(self.screen, self.COLOR_TEXT,
                       (panel_x + 10, y_offset),
                       (panel_x + panel_width - 10, y_offset), 2)
        y_offset += 20
        
        controls = [
            "Controls:",
            "Click: Select unit",
            "Click hex: Move/Attack",
            "SPACE: Next phase",
            "ESC: Deselect",
            "Q: Quit"
        ]
        
        for text in controls:
            self.screen.blit(self.font_small.render(text, True, self.COLOR_TEXT),
                           (panel_x + 10, y_offset))
            y_offset += 25
        
        # Unit counts
        y_offset = self.screen.get_height() - 100
        pygame.draw.line(self.screen, self.COLOR_TEXT,
                       (panel_x + 10, y_offset),
                       (panel_x + panel_width - 10, y_offset), 2)
        y_offset += 20
        
        blue_count = len(self.game_state.get_team_units(Team.BLUE))
        red_count = len(self.game_state.get_team_units(Team.RED))
        
        blue_text = f"Blue units: {blue_count}"
        red_text = f"Red units: {red_count}"
        
        self.screen.blit(self.font_small.render(blue_text, True, (100, 150, 255)),
                       (panel_x + 10, y_offset))
        y_offset += 25
        self.screen.blit(self.font_small.render(red_text, True, (255, 100, 100)),
                       (panel_x + 10, y_offset))
    
    def render(self):
        """Render the complete game state."""
        self.screen.fill((0, 0, 0))
        
        self.draw_map()
        self.draw_movement_range()
        self.draw_attack_range()
        self.draw_units()
        self.draw_ui_panel()
        
        pygame.display.flip()
    
    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse click on the map."""
        hex_coord = self.pixel_to_hex(pos[0], pos[1])
        
        if not self.game_state.grid.is_valid(hex_coord):
            return
        
        # If in movement phase
        if self.game_state.current_phase == GamePhase.MOVEMENT:
            # Try to select a unit
            if self.game_state.select_unit(hex_coord):
                return
            
            # Try to move selected unit
            if self.game_state.selected_unit:
                if self.game_state.move_selected_unit(hex_coord):
                    return
        
        # If in combat phase
        elif self.game_state.current_phase == GamePhase.COMBAT:
            # Try to select a unit
            if self.game_state.select_unit(hex_coord):
                return
            
            # Try to attack
            if self.game_state.selected_unit:
                result = self.game_state.attack_with_selected_unit(hex_coord)
                if result:
                    print(f"Combat: Attacker took {result['attacker_damage']}, "
                          f"Defender took {result['defender_damage']}")
