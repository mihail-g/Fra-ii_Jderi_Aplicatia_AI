import heapq
import time
import math
from collections import deque

class BaseSearch:
    def __init__(self, grid, start, end, allow_diagonals=False):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0
        self.start = start
        self.end = end
        self.allow_diagonals = allow_diagonals
        
    def heuristic(self, a, b):
        if self.allow_diagonals:
            # Chebyshev distance for 8-way movement
            return max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        # Manhattan distance for 4-way movement
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
        
    def get_neighbors(self, node):
        r, c = node
        neighbors = []
        
        # Directions: 4-way or 8-way
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if self.allow_diagonals:
            directions += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
            
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid[nr][nc] == 0:
                neighbors.append((nr, nc))
        return neighbors

    def _build_path(self, came_from):
        current = self.end
        path = []
        while current in came_from:
            path.append(current)
            current = came_from[current]
        path.append(self.start)
        path.reverse()
        return path

class AStarSearch(BaseSearch):
    def run(self, callback=None):
        start_time = time.time()
        open_set = []
        # (f_score, node)
        heapq.heappush(open_set, (0, self.start))
        came_from = {}
        g_score = {self.start: 0}
        explored = set()
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            if current == self.end:
                return self._build_path(came_from), explored, time.time() - start_time
                
            explored.add(current)
            for neighbor in self.get_neighbors(current):
                # Weight is 1 for cardinal, sqrt(2) for diagonal? 
                # Keeping it 1 for simplicity and consistent grid behavior
                weight = 1 
                tentative_g_score = g_score[current] + weight
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score = tentative_g_score + self.heuristic(neighbor, self.end)
                    heapq.heappush(open_set, (f_score, neighbor))
            
            if callback and len(explored) % 10 == 0:
                callback(list(explored), [])
                time.sleep(0.005)
                
        return None, explored, time.time() - start_time

class DijkstraSearch(AStarSearch):
    def heuristic(self, a, b):
        return 0

class GreedyBestFirstSearch(BaseSearch):
    def run(self, callback=None):
        start_time = time.time()
        open_set = []
        heapq.heappush(open_set, (self.heuristic(self.start, self.end), self.start))
        came_from = {}
        explored = set()
        
        while open_set:
            current = heapq.heappop(open_set)[1]
            if current == self.end:
                return self._build_path(came_from), explored, time.time() - start_time
                
            explored.add(current)
            for neighbor in self.get_neighbors(current):
                if neighbor not in explored and neighbor not in came_from:
                    came_from[neighbor] = current
                    f_score = self.heuristic(neighbor, self.end)
                    heapq.heappush(open_set, (f_score, neighbor))
            
            if callback and len(explored) % 10 == 0:
                callback(list(explored), [])
                time.sleep(0.005)
                
        return None, explored, time.time() - start_time

class BreadthFirstSearch(BaseSearch):
    def run(self, callback=None):
        start_time = time.time()
        queue = deque([self.start])
        came_from = {self.start: None}
        explored = set()
        
        while queue:
            current = queue.popleft()
            if current == self.end:
                return self._build_path(came_from), explored, time.time() - start_time
                
            explored.add(current)
            for neighbor in self.get_neighbors(current):
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)
            
            if callback and len(explored) % 10 == 0:
                callback(list(explored), [])
                time.sleep(0.005)
                
        return None, explored, time.time() - start_time

class DepthFirstSearch(BaseSearch):
    def run(self, callback=None):
        start_time = time.time()
        stack = [self.start]
        came_from = {self.start: None}
        explored = set()
        
        while stack:
            current = stack.pop()
            if current == self.end:
                return self._build_path(came_from), explored, time.time() - start_time
                
            if current not in explored:
                explored.add(current)
                for neighbor in self.get_neighbors(current):
                    if neighbor not in explored:
                        came_from[neighbor] = current
                        stack.append(neighbor)
            
            if callback and len(explored) % 10 == 0:
                callback(list(explored), [])
                time.sleep(0.005)
                
        return None, explored, time.time() - start_time
