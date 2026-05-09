from .constraint import Constraint
class LinearProblem:
    """
    Represents the full linear programming problem.

    Attributes:
        mode        : 'max' or 'min'
        n_vars      : number of decision variables
        n_cons      : number of constraints
        obj_coeffs  : objective function coefficients  [c1, c2, ..., cn]
        constraints : list of Constraint objects
    """

    def __init__(self, mode: str, n_vars: int, n_cons: int,
                 obj_coeffs: list, constraints: list):
        self.mode        = mode
        self.n_vars      = int(n_vars)
        self.n_cons      = int(n_cons)
        self.obj_coeffs  = [float(c) for c in obj_coeffs]
        self.constraints = constraints   # list of Constraint

    @classmethod
    def from_dict(cls, d: dict) -> 'LinearProblem':
        """Build a LinearProblem from a JSON-decoded dict (from the front-end)."""
        constraints = [Constraint.from_dict(c) for c in d.get('constraints', [])]
        return cls(
            mode=d.get('mode', 'max'),
            n_vars=d.get('n_vars', 2),
            n_cons=d.get('n_cons', len(constraints)),
            obj_coeffs=d.get('obj_coeffs', []),
            constraints=constraints
        )

    def to_dict(self) -> dict:
        return {
            'mode': self.mode,
            'n_vars': self.n_vars,
            'n_cons': self.n_cons,
            'obj_coeffs': self.obj_coeffs,
            'constraints': [c.to_dict() for c in self.constraints]
        }

    def __repr__(self):
        obj = ' + '.join(f'{c}*x{i+1}' for i, c in enumerate(self.obj_coeffs))
        return (f'LinearProblem({self.mode.upper()} Z = {obj}, '
                f'{self.n_cons} constraints)')
