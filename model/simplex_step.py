class SimplexStep:
    """
    Represents one step (iteration) in the Simplex method.

    Attributes:
        title       : display title  e.g. 'Iteration 2'
        explanation : human-readable explanation of what happened
        tableau     : dict with 'headers', 'rows', 'obj'  (or None)
        pivot       : dict {'row', 'col', 'entering', 'leaving'}  (or None)
    """

    def __init__(self, title: str, explanation: str,
                 tableau: dict = None, pivot: dict = None):
        self.title       = title
        self.explanation = explanation
        self.tableau     = tableau   # None for text-only steps
        self.pivot       = pivot     # None if no pivot happened

    def to_dict(self) -> dict:
        return {
            'title':       self.title,
            'explanation': self.explanation,
            'tableau':     self.tableau,
            'pivot':       self.pivot
        }

    def __repr__(self):
        return f'SimplexStep("{self.title}")'
