class Constraint:
    """
    Represents a single linear constraint of the form:
        a1*x1 + a2*x2 + ... + an*xn  [<=, >=, =]  rhs
    """

    def __init__(self, coeffs: list, sign: str, rhs: float):
        self.coeffs = [float(c) for c in coeffs]   # list of coefficients
        self.sign   = sign                           # '<=', '>=' or '='
        self.rhs    = float(rhs)                     # right-hand side value

    @classmethod
    def from_dict(cls, d: dict) -> 'Constraint':
        """Build a Constraint from a JSON-decoded dict (from the front-end)."""
        return cls(
            coeffs=d.get('coeffs', []),
            sign=d.get('sign', '<='),
            rhs=d.get('rhs', 0)
        )

    def to_dict(self) -> dict:
        return {'coeffs': self.coeffs, 'sign': self.sign, 'rhs': self.rhs}

    def __repr__(self):
        terms = ' + '.join(f'{c}*x{i+1}' for i, c in enumerate(self.coeffs))
        return f'{terms} {self.sign} {self.rhs}'
