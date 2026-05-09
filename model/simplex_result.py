from .simplex_step import SimplexStep
from .corner_point import CornerPoint
class SimplexResult:
    """
    Complete result of a Simplex solve, returned to the front-end as JSON.

    Attributes:
        steps         : list of SimplexStep
        solution      : dict  {'x1': val, 'x2': val, ...}
        z_value       : optimal objective value
        mode          : 'max' or 'min'
        messages      : list of status/info strings
        corner_points : list of CornerPoint  (empty if n_vars > 2)
        var_names     : ['x1', 'x2', ...]
        obj_coeffs    : original objective coefficients
        error         : error message string (None if no error)
    """

    def __init__(self, mode: str, var_names: list, obj_coeffs: list):
        self.mode          = mode
        self.var_names     = var_names
        self.obj_coeffs    = obj_coeffs
        self.steps         = []          # list of SimplexStep
        self.solution      = {}
        self.z_value       = 0.0
        self.messages      = []
        self.corner_points = []          # list of CornerPoint
        self.error         = None

    def add_step(self, step: SimplexStep):
        self.steps.append(step)

    def add_message(self, msg: str):
        self.messages.append(msg)

    def set_error(self, msg: str):
        self.error = msg

    def to_dict(self) -> dict:
        d = {
            'steps':         [s.to_dict() for s in self.steps],
            'solution':      self.solution,
            'z_value':       self.z_value,
            'mode':          self.mode,
            'messages':      self.messages,
            'corner_points': [cp.to_dict() for cp in self.corner_points],
            'var_names':     self.var_names,
            'obj_coeffs':    self.obj_coeffs,
        }
        if self.error:
            d['error'] = self.error
        return d

    def __repr__(self):
        return (f'SimplexResult(mode={self.mode}, Z={self.z_value}, '
                f'solution={self.solution}, steps={len(self.steps)})')
