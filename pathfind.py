
from data_types import Vec2, Grid2D
import math
import heapq
from itertools import count

NEIGHBOUR_OFFSETS = (Vec2(0, 1), Vec2(1, 0), Vec2(0, -1), Vec2(-1, 0))

def pathfind(course: Grid2D, start: Vec2, goal: Vec2) -> Grid2D:
	if course[start] != 0:
		raise ValueError("Start cell is blocked.")
	if course[goal] != 0:
		raise ValueError("Goal cell is blocked.")

	def h(p: Vec2) -> int:
		return int(abs(p.x - goal.x) + abs(p.y - goal.y))

	distance_grid = Grid2D(course.size)
	distance_grid.cells = [math.inf] * len(distance_grid.cells)
	distance_grid[start] = 0

	queue: list[tuple[int, int, int, Vec2]] = []
	insertion_order = count()
	heapq.heappush(queue, (h(start), next(insertion_order), 0, start))

	while queue:
		_, _, dist, node_pos = heapq.heappop(queue)

		if dist != distance_grid[node_pos]:
			continue

		if node_pos == goal:
			break

		for offset in NEIGHBOUR_OFFSETS:
			neighbour_pos = node_pos + offset
			if 0 <= neighbour_pos.x < course.size.x and 0 <= neighbour_pos.y < course.size.y and course[neighbour_pos] == 0:
				new_dist = dist + 1
				if new_dist < distance_grid[neighbour_pos]:
					distance_grid[neighbour_pos] = new_dist
					heapq.heappush(
						queue, (new_dist + h(neighbour_pos), next(insertion_order), new_dist, neighbour_pos)
					)

	return distance_grid

def trace_distance_grid(distance_grid: Grid2D, goal: Vec2) -> list[Vec2]:
	max_dist = distance_grid[goal]
	if not math.isfinite(max_dist):
		print("Goal is unreachable.")
		return []

	steps = [goal]
	node_pos = goal
	dist = max_dist

	for _ in range(int(max_dist)):
		dist = dist - 1
		for offset in NEIGHBOUR_OFFSETS:
			neighbour_pos = node_pos + offset
			if 0 <= neighbour_pos.x < distance_grid.size.x and 0 <= neighbour_pos.y < distance_grid.size.y and distance_grid[neighbour_pos] == dist:
				node_pos = neighbour_pos
				steps.append(node_pos)
				break
		else:
			print("Distance grid could not be traced.")
			return []

	steps.reverse()
	return steps
