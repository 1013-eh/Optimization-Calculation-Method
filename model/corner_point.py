class CornerPoint:
    """
    One vertex of the feasible region (used for the 2-variable graph).

    Attributes:
        x, y     : coordinates
        z        : objective value at this point
        feasible : True if the point satisfies all constraints
        optimal  : True if this is the optimal vertex
    """

    def __init__(self, x: float, y: float, z: float,
                 feasible: bool = False, optimal: bool = False):
        self.x        = round(x, 4)
        self.y        = round(y, 4)
        self.z        = round(z, 4)
        self.feasible = feasible
        self.optimal  = optimal

    def to_dict(self) -> dict:
        return {
            'x': self.x, 'y': self.y, 'z': self.z,
            'feasible': self.feasible, 'optimal': self.optimal
        }

    def __repr__(self):
        return (f'CornerPoint(x={self.x}, y={self.y}, z={self.z}, '
                f'feasible={self.feasible}, optimal={self.optimal})')
