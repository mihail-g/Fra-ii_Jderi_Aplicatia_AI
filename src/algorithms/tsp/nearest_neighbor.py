import numpy as np
import time

class NearestNeighbor:
    def __init__(self, dist_matrix, start_node=0):
        self.dist_matrix = dist_matrix
        self.n = len(dist_matrix)
        self.start_node = start_node

    def run(self, callback=None):
        start_time = time.time()
        unvisited = set(range(self.n))
        current_node = self.start_node
        unvisited.remove(current_node)
        route = [current_node]
        total_dist = 0
        history = [] # (time, dist)

        while unvisited:
            next_node = min(unvisited, key=lambda x: self.dist_matrix[current_node][x])
            total_dist += self.dist_matrix[current_node][next_node]
            current_node = next_node
            unvisited.remove(current_node)
            route.append(current_node)
            
            elapsed = time.time() - start_time
            history.append((elapsed, total_dist))
            
            if callback:
                callback(len(route), list(route), total_dist)
                # Small sleep for visualization if requested
                time.sleep(0.01)

        # Return to start
        total_dist += self.dist_matrix[current_node][self.start_node]
        elapsed = time.time() - start_time
        history.append((elapsed, total_dist))
        
        if callback:
            callback(len(route), list(route), total_dist)

        return route, total_dist, time.time() - start_time, history
