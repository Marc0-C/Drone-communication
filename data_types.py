
from dataclasses import dataclass

@dataclass
class Vec2:
	x: float
	y: float

	def __add__(self, other):
		return Vec2(self.x + other.x, self.y + other.y)

class Grid2D:
	def __init__(self, size: Vec2):
		self.size = size
		self.cells = [0.0] * (int(size.x) * int(size.y))

	def __setitem__(self, pos: Vec2, val: float):
		self.cells[int(pos.x) + int(self.size.x) * int(pos.y)] = val

	def __getitem__(self, pos: Vec2):
		return self.cells[int(pos.x) + int(self.size.x) * int(pos.y)]
