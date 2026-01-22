"""
Hexagonal grid system using axial coordinates.
Based on the excellent guide at https://www.redblobgames.com/grids/hexagons/
"""

import math
from typing import List, Tuple, Optional, Set
from dataclasses import dataclass


@dataclass(frozen=True)
class HexCoord:
    """
    Axial coordinates for hexagons (q, r).
    Using flat-top hexagon orientation.
    """
    q: int  # column
    r: int  # row
    
    def __lt__(self, other: 'HexCoord') -> bool:
        """Less than comparison for heap sorting."""
        if self.q != other.q:
            return self.q < other.q
        return self.r < other.r
    
    def __add__(self, other: 'HexCoord') -> 'HexCoord':
        return HexCoord(self.q + other.q, self.r + other.r)
    
    def __sub__(self, other: 'HexCoord') -> 'HexCoord':
        return HexCoord(self.q - other.q, self.r - other.r)
    
    def distance(self, other: 'HexCoord') -> int:
        """Calculate distance between two hexagons."""
        return (abs(self.q - other.q) + 
                abs(self.q + self.r - other.q - other.r) + 
                abs(self.r - other.r)) // 2
    
    def neighbors(self) -> List['HexCoord']:
        """Get all 6 neighboring hexagons."""
        directions = [
            HexCoord(1, 0), HexCoord(1, -1), HexCoord(0, -1),
            HexCoord(-1, 0), HexCoord(-1, 1), HexCoord(0, 1)
        ]
        return [self + d for d in directions]
    
    def to_pixel(self, size: float) -> Tuple[float, float]:
        """
        Convert hex coordinates to pixel coordinates for rectangular layout.
        size: the radius of the hexagon
        Returns (x, y) pixel coordinates
        """
        # For rectangular layout with flat-top hexagons (odd-q offset)
        x = size * 3/2 * self.q
        y = size * math.sqrt(3) * self.r
        # Shift odd columns down by half a hex height
        if self.q & 1:  # if column is odd
            y += size * math.sqrt(3) / 2
        return (x, y)
    
    @staticmethod
    def from_pixel(x: float, y: float, size: float) -> 'HexCoord':
        """
        Convert pixel coordinates to hex coordinates (odd-q offset).
        size: the radius of the hexagon
        """
        # Calculate column (q)
        q = (2/3 * x) / size
        q_int = round(q)
        
        # Adjust y for odd columns before calculating row
        y_adjusted = y
        if q_int & 1:  # if column is odd
            y_adjusted -= size * math.sqrt(3) / 2
        
        # Calculate row (r)
        r = y_adjusted / (size * math.sqrt(3))
        r_int = round(r)
        
        return HexCoord(q_int, r_int)
    
    @staticmethod
    def round_hex(q: float, r: float) -> 'HexCoord':
        """Round fractional hex coordinates to nearest hex."""
        s = -q - r
        q_round = round(q)
        r_round = round(r)
        s_round = round(s)
        
        q_diff = abs(q_round - q)
        r_diff = abs(r_round - r)
        s_diff = abs(s_round - s)
        
        if q_diff > r_diff and q_diff > s_diff:
            q_round = -r_round - s_round
        elif r_diff > s_diff:
            r_round = -q_round - s_round
            
        return HexCoord(q_round, r_round)


class HexGrid:
    """
    Manages a hexagonal grid with terrain and units.
    """
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.hexes = {}  # HexCoord -> HexTile
        
        # Initialize grid in rectangular layout
        # Store hexes by their column (q) and row (r) for rectangular display
        for col in range(width):
            for row in range(height):
                coord = HexCoord(col, row)
                self.hexes[coord] = None  # Will store HexTile objects
    
    def is_valid(self, coord: HexCoord) -> bool:
        """Check if coordinate is within grid bounds."""
        return coord in self.hexes
    
    def get_neighbors(self, coord: HexCoord) -> List[HexCoord]:
        """Get valid neighboring hexagons within grid bounds."""
        return [n for n in coord.neighbors() if self.is_valid(n)]
    
    def find_path(self, start: HexCoord, goal: HexCoord, 
                  movement_cost_fn) -> Optional[List[HexCoord]]:
        """
        Find path using A* algorithm.
        movement_cost_fn: function(HexCoord) -> float that returns movement cost
        """
        if not self.is_valid(start) or not self.is_valid(goal):
            return None
        
        from heapq import heappush, heappop
        from itertools import count
        
        counter = count()  # Tie-breaker for heap
        frontier = []
        heappush(frontier, (0, next(counter), start))
        came_from = {start: None}
        cost_so_far = {start: 0}
        
        while frontier:
            _, _, current = heappop(frontier)
            
            if current == goal:
                break
            
            for next_hex in self.get_neighbors(current):
                new_cost = cost_so_far[current] + movement_cost_fn(next_hex)
                
                if next_hex not in cost_so_far or new_cost < cost_so_far[next_hex]:
                    cost_so_far[next_hex] = new_cost
                    priority = new_cost + current.distance(goal)
                    heappush(frontier, (priority, next(counter), next_hex))
                    came_from[next_hex] = current
        
        # Reconstruct path
        if goal not in came_from:
            return None
        
        path = []
        current = goal
        while current is not None:
            path.append(current)
            current = came_from[current]
        path.reverse()
        
        return path
    
    def get_reachable_hexes(self, start: HexCoord, movement_points: int,
                           movement_cost_fn) -> Set[HexCoord]:
        """
        Get all hexes reachable within movement_points.
        Returns a set of HexCoord that can be reached.
        """
        visited = {start: 0}
        frontier = [start]
        
        while frontier:
            current = frontier.pop(0)
            current_cost = visited[current]
            
            for next_hex in self.get_neighbors(current):
                move_cost = movement_cost_fn(next_hex)
                new_cost = current_cost + move_cost
                
                if new_cost <= movement_points:
                    if next_hex not in visited or new_cost < visited[next_hex]:
                        visited[next_hex] = new_cost
                        if next_hex not in frontier:
                            frontier.append(next_hex)
        
        return set(visited.keys())
    
    def get_hexes_in_range(self, center: HexCoord, max_range: int) -> Set[HexCoord]:
        """Get all hexes within max_range distance from center."""
        result = set()
        for q in range(-max_range, max_range + 1):
            for r in range(max(-max_range, -q - max_range), 
                          min(max_range, -q + max_range) + 1):
                coord = HexCoord(center.q + q, center.r + r)
                if self.is_valid(coord):
                    result.add(coord)
        return result
