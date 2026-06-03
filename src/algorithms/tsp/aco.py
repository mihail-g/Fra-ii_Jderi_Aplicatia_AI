import random
import numpy as np
import time

class AntColonyOptimization:
    def __init__(self, distance_matrix, n_ants=20, n_iterations=100, alpha=1, beta=2, evaporation_rate=0.5, Q=100):
        self.dist_matrix = distance_matrix
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha  # Pheromone importance
        self.beta = beta    # Distance importance
        self.evaporation_rate = evaporation_rate
        self.Q = Q          # Pheromone deposit factor
        self.num_cities = len(distance_matrix)
        
        # Initialize pheromones
        self.pheromones = np.ones((self.num_cities, self.num_cities))
        
        self.best_route = None
        self.best_distance = float('inf')
        self.history = []

    def _calculate_distance(self, route):
        distance = 0
        for i in range(len(route)):
            distance += self.dist_matrix[route[i]][route[(i + 1) % len(route)]]
        return distance

    def run(self, callback=None):
        start_time = time.time()
        
        for iteration in range(self.n_iterations):
            all_routes = []
            all_distances = []
            
            for ant in range(self.n_ants):
                route = self._build_route()
                dist = self._calculate_distance(route)
                all_routes.append(route)
                all_distances.append(dist)
                
                if dist < self.best_distance:
                    self.best_distance = dist
                    self.best_route = route
            
            elapsed = time.time() - start_time
            self.history.append((elapsed, self.best_distance))
            self._update_pheromones(all_routes, all_distances)
            
            if callback and iteration % 5 == 0:
                callback(iteration, self.best_route, self.best_distance)
                
        execution_time = time.time() - start_time
        return self.best_route, self.best_distance, execution_time, self.history

    def _build_route(self):
        route = [random.randint(0, self.num_cities - 1)]
        visited = {route[0]}
        
        while len(route) < self.num_cities:
            i = route[-1]
            probabilities = self._calculate_probabilities(i, visited)
            next_city = random.choices(range(self.num_cities), weights=probabilities)[0]
            route.append(next_city)
            visited.add(next_city)
            
        return route

    def _calculate_probabilities(self, i, visited):
        probs = []
        for j in range(self.num_cities):
            if j in visited:
                probs.append(0)
            else:
                pheromone = self.pheromones[i][j] ** self.alpha
                visibility = (1.0 / (self.dist_matrix[i][j] + 1e-10)) ** self.beta
                probs.append(pheromone * visibility)
        
        total = sum(probs)
        return [p / total for p in probs] if total > 0 else [1.0/self.num_cities] * self.num_cities

    def _update_pheromones(self, all_routes, all_distances):
        self.pheromones *= (1 - self.evaporation_rate)
        for route, dist in zip(all_routes, all_distances):
            deposit = self.Q / dist
            for i in range(len(route)):
                self.pheromones[route[i]][route[(i + 1) % len(route)]] += deposit
