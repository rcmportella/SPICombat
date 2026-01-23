"""
Main game loop for SPICombat - Hexagonal Wargame
"""

import pygame
import sys
from game_state import GameState, GamePhase
from renderer import GameRenderer
from units import UnitType, Team
from hex_grid import HexCoord


def setup_demo_scenario(game: GameState):
    """Set up a demo scenario with some units."""
    
    # Blue team (left side)
    game.add_unit(UnitType.INFANTRY, Team.BLUE, HexCoord(2, 3))
    game.add_unit(UnitType.INFANTRY, Team.BLUE, HexCoord(2, 5))
    game.add_unit(UnitType.CAVALRY, Team.BLUE, HexCoord(3, 4))
    game.add_unit(UnitType.ARTILLERY, Team.BLUE, HexCoord(1, 4))
    game.add_unit(UnitType.ARMOR, Team.BLUE, HexCoord(3, 6))
    game.add_unit(UnitType.RECON, Team.BLUE, HexCoord(4, 3))
    
    # Red team (right side)
    game.add_unit(UnitType.INFANTRY, Team.RED, HexCoord(12, 3))
    game.add_unit(UnitType.INFANTRY, Team.RED, HexCoord(12, 5))
    game.add_unit(UnitType.CAVALRY, Team.RED, HexCoord(11, 4))
    game.add_unit(UnitType.ARTILLERY, Team.RED, HexCoord(13, 4))
    game.add_unit(UnitType.ARMOR, Team.RED, HexCoord(11, 6))
    game.add_unit(UnitType.ANTI_TANK, Team.RED, HexCoord(10, 3))


def main():
    """Main game loop."""
    import argparse
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='SPICombat - Hexagonal Wargame')
    parser.add_argument('--map', type=str, help='Load a custom map file (JSON)')
    parser.add_argument('--width', type=int, default=30, help='Map width (default: 30)')
    parser.add_argument('--height', type=int, default=30, help='Map height (default: 30)')
    args = parser.parse_args()
    
    # Initialize pygame to get display info
    pygame.init()
    display_info = pygame.display.Info()
    screen_width = display_info.current_w
    screen_height = display_info.current_h
    
    # Initialize game
    if args.map:
        game = GameState(map_file=args.map)
    else:
        game = GameState(map_width=args.width, map_height=args.height)
    setup_demo_scenario(game)
    
    # Initialize renderer with full screen dimensions
    renderer = GameRenderer(game, hex_size=40, screen_width=screen_width, screen_height=screen_height)
    
    # Game loop
    clock = pygame.time.Clock()
    running = True
    
    print("=" * 50)
    print("SPICombat - Hexagonal Wargame")
    print("=" * 50)
    print("\nControls:")
    print("  - Click to select units")
    print("  - Click highlighted hexes to move (movement phase)")
    print("  - Click enemy units to attack (combat phase)")
    print("  - SPACE: Next phase")
    print("  - ESC: Deselect unit")
    print("  - Arrow Keys or WASD: Pan camera")
    print("  - Q: Quit game")
    print("\nGame starts with BLUE team in MOVEMENT phase")
    print("=" * 50)
    
    while running:
        # Handle events
        for event in pygame.event.get():
            match event.type:
                case pygame.QUIT:
                    running = False
                
                case pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        renderer.handle_click(event.pos)
                
                case pygame.KEYDOWN:
                    match event.key:
                        case pygame.K_q:
                            running = False
                        
                        case pygame.K_ESCAPE:
                            game.deselect_unit()
                        
                        case pygame.K_SPACE:
                            # Advance to next phase
                            old_phase = game.current_phase
                            old_team = game.active_team
                            game.next_phase()
                            
                            if old_team != game.active_team:
                                print(f"\n{'='*50}")
                                print(f"Turn {game.current_turn} - {game.active_team.value.upper()} team")
                                print(f"Phase: {game.current_phase.value.upper()}")
                                print(f"{'='*50}")
                            elif old_phase != game.current_phase:
                                print(f"\nPhase changed to: {game.current_phase.value.upper()}")
        
        # Handle continuous key presses for camera panning
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            renderer.move_camera(-renderer.camera_speed, 0)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            renderer.move_camera(renderer.camera_speed, 0)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            renderer.move_camera(0, -renderer.camera_speed)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            renderer.move_camera(0, renderer.camera_speed)
        
        # Check for game over
        winner = game.is_game_over()
        if winner:
            print(f"\n{'='*50}")
            print(f"GAME OVER! {winner.value.upper()} team wins!")
            print(f"{'='*50}")
            running = False
        
        # Render
        renderer.render()
        
        # Cap framerate
        clock.tick(60)
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
