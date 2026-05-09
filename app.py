from flask import Flask, render_template, request, jsonify
from model import LinearProblem
from solvers import SimplexSolver


class SimplexApp:

    def __init__(self):
        self.app = Flask(__name__)
        self._register_routes()

    def _register_routes(self):
        self.app.add_url_rule('/', 'index', self._index)
        self.app.add_url_rule('/solve', 'solve', self._solve, methods=['POST'])

    def _index(self):
        return render_template('index.html')

    def _solve(self):
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        problem = LinearProblem.from_dict(data)
        solver = SimplexSolver(problem)
        result = solver.solve()

        return jsonify(result.to_dict())

    def run(self, debug=True):
        self.app.run(debug=debug)


if __name__ == '__main__':
    SimplexApp().run()