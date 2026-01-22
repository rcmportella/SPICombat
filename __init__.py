"""
SPICombat - A framework for hexagonal tile-based wargames.
"""

try:
    from .terrain import TerrainType, HexTile
    from .unit import Unit
    from .hexmap import HexMap, HexCoordinate
    from .game import Game, TurnPhase, CombatResult
except ImportError:
    from terrain import TerrainType, HexTile
    from unit import Unit
    from hexmap import HexMap, HexCoordinate
    from game import Game, TurnPhase, CombatResult

__version__ = "1.0.0"

__all__ = [
    "TerrainType",
    "HexTile",
    "Unit",
    "HexMap",
    "HexCoordinate",
    "Game",
    "TurnPhase",
    "CombatResult",
]
