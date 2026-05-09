import itertools
from model import (
    LinearProblem, CornerPoint
    )

class GraphHelper:
    """
    Computes corner points of the feasible region for 2-variable problems.

    Usage:
        helper = GraphHelper(problem)
        points = helper.compute_corner_points()   # list of CornerPoint
    """

    def __init__(self, problem: LinearProblem):
        self.problem = problem

    def compute_corner_points(self):
        p           = self.problem
        constraints = p.constraints
        obj_coeffs  = p.obj_coeffs
        mode        = p.mode

        lines = [(con.coeffs[0], con.coeffs[1], con.rhs) for con in constraints]
        lines.append((1.0, 0.0, 0.0))
        lines.append((0.0, 1.0, 0.0))

        points = []

        for i, j in itertools.combinations(range(len(lines)), 2):
            pt = self._intersect(lines[i], lines[j])
            if pt is None:
                continue
            x, y = pt
            if x < -1e-6 or y < -1e-6:
                continue

            feasible = self._is_feasible(x, y, constraints)
            z        = round(obj_coeffs[0] * x + obj_coeffs[1] * y, 4)

            if any(abs(p.x - x) < 1e-4 and abs(p.y - y) < 1e-4 for p in points):
                continue

            points.append(CornerPoint(x=x, y=y, z=z, feasible=feasible))

        feasible_pts = [pt for pt in points if pt.feasible]
        if feasible_pts:
            opt_z = (max if mode == 'max' else min)(pt.z for pt in feasible_pts)
            for pt in points:
                pt.optimal = pt.feasible and abs(pt.z - opt_z) < 1e-4

        return points

    @staticmethod
    def _intersect(line1, line2):
        a1, b1, c1 = line1
        a2, b2, c2 = line2
        det = a1 * b2 - a2 * b1
        if abs(det) < 1e-10:
            return None
        return round((c1 * b2 - c2 * b1) / det, 4), round((a1 * c2 - a2 * c1) / det, 4)

    @staticmethod
    def _is_feasible(x, y, constraints):
        for con in constraints:
            a, b = con.coeffs[0], con.coeffs[1]
            val  = a * x + b * y
            if con.sign == '<=' and val > con.rhs + 1e-6:
                return False
            if con.sign == '>=' and val < con.rhs - 1e-6:
                return False
        return True
