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
    
    # Initialize game
    game = GameState(map_width=15, map_height=12)
    setup_demo_scenario(game)
    
    # Initialize renderer
    renderer = GameRenderer(game, hex_size=40)
    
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
    print("  - Q: Quit game")
    print("\nGame starts with BLUE team in MOVEMENT phase")
    print("=" * 50)
    
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    renderer.handle_click(event.pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                
                elif event.key == pygame.K_ESCAPE:
                    game.deselect_unit()
                
                elif event.key == pygame.K_SPACE:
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
