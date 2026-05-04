import sys
import heapq
 
 
class Node():
    def __init__(self, state, parent, action, cost=0, heuristic=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.cost = cost          # g(n): costo acumulado desde el inicio
        self.heuristic = heuristic  # h(n): heurística estimada al objetivo
 
    def __lt__(self, other):
        """Permite comparar nodos en la cola de prioridad (heapq)."""
        return (self.cost + self.heuristic) < (other.cost + other.heuristic)
 
 
# ──────────────────────────────────────────────
#  FRONTERAS
# ──────────────────────────────────────────────
 
class StackFrontier():
    """DFS – último en entrar, primero en salir."""
 
    def __init__(self):
        self.frontier = []
 
    def add(self, node):
        self.frontier.append(node)
 
    def contains_state(self, state):
        return any(node.state == state for node in self.frontier)
 
    def empty(self):
        return len(self.frontier) == 0
 
    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        node = self.frontier[-1]
        self.frontier = self.frontier[:-1]
        return node
 
 
class QueueFrontier(StackFrontier):
    """BFS – primero en entrar, primero en salir."""
 
    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        node = self.frontier[0]
        self.frontier = self.frontier[1:]
        return node
 
 
class GreedyFrontier():
    """
    Greedy Best-First Search.
    Expande el nodo con menor valor heurístico h(n).
    """
 
    def __init__(self):
        self._heap = []
        self._counter = 0   # desempate estable
 
    def add(self, node):
        # Ordenar solo por h(n)
        heapq.heappush(self._heap, (node.heuristic, self._counter, node))
        self._counter += 1
 
    def contains_state(self, state):
        return any(n.state == state for _, _, n in self._heap)
 
    def empty(self):
        return len(self._heap) == 0
 
    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        _, _, node = heapq.heappop(self._heap)
        return node
 
 
class AStarFrontier():
    """
    A* Search.
    Expande el nodo con menor f(n) = g(n) + h(n).
    """
 
    def __init__(self):
        self._heap = []
        self._counter = 0
 
    def add(self, node):
        f = node.cost + node.heuristic
        heapq.heappush(self._heap, (f, self._counter, node))
        self._counter += 1
 
    def contains_state(self, state):
        return any(n.state == state for _, _, n in self._heap)
 
    def empty(self):
        return len(self._heap) == 0
 
    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        _, _, node = heapq.heappop(self._heap)
        return node
 
 
# ──────────────────────────────────────────────
#  LABERINTO
# ──────────────────────────────────────────────
 
class Maze():
 
    def __init__(self, filename):
        with open(filename) as f:
            contents = f.read()
 
        if contents.count("A") != 1:
            raise Exception("maze must have exactly one start point")
        if contents.count("B") != 1:
            raise Exception("maze must have exactly one goal")
 
        contents = contents.splitlines()
        self.height = len(contents)
        self.width = max(len(line) for line in contents)
 
        self.walls = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                try:
                    if contents[i][j] == "A":
                        self.start = (i, j)
                        row.append(False)
                    elif contents[i][j] == "B":
                        self.goal = (i, j)
                        row.append(False)
                    elif contents[i][j] == " ":
                        row.append(False)
                    else:
                        row.append(True)
                except IndexError:
                    row.append(False)
            self.walls.append(row)
 
        self.solution = None
 
    # ── heurística ─────────────────────────────
    def heuristic(self, state):
        """Distancia Manhattan desde 'state' hasta el objetivo."""
        r, c = state
        gr, gc = self.goal
        return abs(r - gr) + abs(c - gc)
 
    # ── impresión en consola ────────────────────
    def print(self):
        solution = self.solution[1] if self.solution is not None else None
        print()
        for i, row in enumerate(self.walls):
            for j, col in enumerate(row):
                if col:
                    print("█", end="")
                elif (i, j) == self.start:
                    print("A", end="")
                elif (i, j) == self.goal:
                    print("B", end="")
                elif solution is not None and (i, j) in solution:
                    print("*", end="")
                else:
                    print(" ", end="")
            print()
        print()
 
    # ── vecinos válidos ─────────────────────────
    def neighbors(self, state):
        row, col = state
        candidates = [
            ("up",    (row - 1, col)),
            ("down",  (row + 1, col)),
            ("left",  (row, col - 1)),
            ("right", (row, col + 1))
        ]
        return [
            (action, (r, c))
            for action, (r, c) in candidates
            if 0 <= r < self.height and 0 <= c < self.width and not self.walls[r][c]
        ]
 
    # ── solver genérico ─────────────────────────
    def solve(self, algorithm="bfs"):
        """
        Resuelve el laberinto con el algoritmo indicado.
 
        Parámetros
        ----------
        algorithm : str
            "dfs"    → Depth-First Search      (StackFrontier)
            "bfs"    → Breadth-First Search     (QueueFrontier)  [default]
            "greedy" → Greedy Best-First Search (GreedyFrontier)
            "astar"  → A* Search                (AStarFrontier)
        """
        algorithm = algorithm.lower()
 
        if algorithm == "dfs":
            frontier = StackFrontier()
        elif algorithm == "bfs":
            frontier = QueueFrontier()
        elif algorithm == "greedy":
            frontier = GreedyFrontier()
        elif algorithm == "astar":
            frontier = AStarFrontier()
        else:
            raise ValueError(f"Algoritmo desconocido: '{algorithm}'. "
                             "Usa 'dfs', 'bfs', 'greedy' o 'astar'.")
 
        self.num_explored = 0
 
        start = Node(
            state=self.start,
            parent=None,
            action=None,
            cost=0,
            heuristic=self.heuristic(self.start)
        )
        frontier.add(start)
        self.explored = set()
 
        while True:
            if frontier.empty():
                raise Exception("no solution")
 
            node = frontier.remove()
            self.num_explored += 1
 
            if node.state == self.goal:
                actions, cells = [], []
                while node.parent is not None:
                    actions.append(node.action)
                    cells.append(node.state)
                    node = node.parent
                actions.reverse()
                cells.reverse()
                self.solution = (actions, cells)
                return
 
            self.explored.add(node.state)
 
            for action, state in self.neighbors(node.state):
                if not frontier.contains_state(state) and state not in self.explored:
                    child = Node(
                        state=state,
                        parent=node,
                        action=action,
                        cost=node.cost + 1,          # cada paso cuesta 1
                        heuristic=self.heuristic(state)
                    )
                    frontier.add(child)
 
    # ── imagen de salida ────────────────────────
    def output_image(self, filename, show_solution=True, show_explored=False):
        from PIL import Image, ImageDraw
        cell_size = 50
        cell_border = 2
 
        img = Image.new(
            "RGBA",
            (self.width * cell_size, self.height * cell_size),
            "black"
        )
        draw = ImageDraw.Draw(img)
 
        solution = self.solution[1] if self.solution is not None else None
        for i, row in enumerate(self.walls):
            for j, col in enumerate(row):
                if col:
                    fill = (40, 40, 40)
                elif (i, j) == self.start:
                    fill = (255, 0, 0)
                elif (i, j) == self.goal:
                    fill = (0, 171, 28)
                elif solution is not None and show_solution and (i, j) in solution:
                    fill = (220, 235, 113)
                elif solution is not None and show_explored and (i, j) in self.explored:
                    fill = (212, 97, 85)
                else:
                    fill = (237, 240, 252)
 
                draw.rectangle(
                    ([(j * cell_size + cell_border, i * cell_size + cell_border),
                      ((j + 1) * cell_size - cell_border, (i + 1) * cell_size - cell_border)]),
                    fill=fill
                )
 
        img.save(filename)
 
 
# ──────────────────────────────────────────────
#  PUNTO DE ENTRADA
# ──────────────────────────────────────────────
 
USAGE = "Usage: python Laberinto.py maze.txt [dfs|bfs|greedy|astar]"
 
if len(sys.argv) < 2 or len(sys.argv) > 3:
    sys.exit(USAGE)
 
maze_file = sys.argv[1]
algorithm = sys.argv[2] if len(sys.argv) == 3 else "bfs"
 
m = Maze(maze_file)
print(f"\nAlgoritmo: {algorithm.upper()}")
print("Laberinto:")
m.print()
print("Resolviendo...")
m.solve(algorithm=algorithm)
print(f"Estados explorados: {m.num_explored}")
print(f"Longitud de la solución: {len(m.solution[0])} pasos")
print("Solución:")
m.print()
m.output_image(f"maze_{algorithm}.png", show_explored=True)
print(f"Imagen guardada: maze_{algorithm}.png")