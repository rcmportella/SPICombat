"""
Unit module for the wargame framework.
Defines game units with their properties and capabilities.
"""

from typing import Dict, Any, Optional


class Unit:
    """
    Represents a military unit in the game.
    
    Attributes:
        name: The name/type of this unit
        movement: Maximum movement points per turn
        ranged_attack: Ranged attack strength (0 if no ranged capability)
        melee_attack: Melee attack strength
        defense: Base defense value
        current_movement: Remaining movement points this turn
        custom_properties: Dictionary for additional custom properties
    """
    
    def __init__(
        self,
        name: str,
        movement: int,
        ranged_attack: int,
        melee_attack: int,
        defense: int,
        custom_properties: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize a unit.
        
        Args:
            name: Name/type of the unit
            movement: Maximum movement points per turn
            ranged_attack: Ranged attack strength
            melee_attack: Melee attack strength
            defense: Base defense value
            custom_properties: Optional dictionary of custom properties
        """
        self.name = name
        self.movement = movement
        self.ranged_attack = ranged_attack
        self.melee_attack = melee_attack
        self.defense = defense
        self.current_movement = float(movement)
        self.custom_properties = custom_properties or {}
        self.position = None  # Will be set when placed on map
    
    def reset_movement(self):
        """Reset movement points to maximum at the start of a turn."""
        self.current_movement = float(self.movement)
    
    def move(self, cost: float) -> bool:
        """
        Attempt to move the unit, consuming movement points.
        
        Args:
            cost: Movement cost of the destination
            
        Returns:
            True if the move was successful, False if insufficient movement
        """
        if self.current_movement >= cost:
            self.current_movement -= cost
            return True
        return False
    
    def get_effective_defense(self, terrain_bonus: int) -> int:
        """
        Calculate effective defense including terrain bonuses.
        
        Args:
            terrain_bonus: Defense bonus from terrain
            
        Returns:
            Total effective defense value
        """
        return self.defense + terrain_bonus
    
    def __repr__(self):
        return f"Unit(name={self.name}, mv={self.movement}, ra={self.ranged_attack}, ma={self.melee_attack}, def={self.defense})"
