from model import (
    LinearProblem, SimplexResult, SimplexStep
    )

from .graph_helper import GraphHelper

class SimplexSolver:
    """
    Solves a LinearProblem using the Simplex method.

    - Maximization : solved directly with the standard simplex tableau.
    - Minimization : solved via Duality (MIN primal -> MAX dual -> recover
                     primal solution), as described in the duality PDF.

    Usage:
        solver = SimplexSolver(problem)
        result = solver.solve()          # returns SimplexResult
    """

    def __init__(self, problem: LinearProblem):
        self.problem = problem
        self.result  = SimplexResult(
            mode       = problem.mode,
            var_names  = [f'x{i+1}' for i in range(problem.n_vars)],
            obj_coeffs = problem.obj_coeffs
        )

    def solve(self) -> SimplexResult:
        """Solve the problem and return a SimplexResult."""
        try:
            if self.problem.mode == 'min':
                self._solve_min()
            else:
                self._solve_max()

            # Corner points for 2-variable graph
            if self.problem.n_vars == 2 and self.problem.mode == 'max':
                helper = GraphHelper(self.problem)
                self.result.corner_points = helper.compute_corner_points()

        except Exception as e:
            self.result.set_error(str(e))

        return self.result

    def _solve_max(self):
        """Standard simplex for MAX problems."""
        p      = self.problem
        n_vars = p.n_vars
        n_cons = p.n_cons

        working_A, working_b = self._build_max_matrices(p.constraints)
        working_c = p.obj_coeffs[:]

        var_names = ([f'x{i+1}' for i in range(n_vars)] +
                     [f's{i+1}' for i in range(n_cons)])

        tableau, basis = self._build_tableau(working_c, working_A, working_b, n_cons)

        self.result.add_step(SimplexStep(
            title='Initial Tableau',
            explanation=('Set up the initial simplex tableau with slack variables '
                         'added to convert inequalities to equalities.'),
            tableau=self._tableau_to_dict(tableau, basis, var_names, n_cons)
        ))

        self._run_simplex(tableau, basis, var_names, n_cons, n_vars, mode='max')

        total_vars = n_vars + n_cons
        solution   = [0.0] * total_vars
        for i, b_idx in enumerate(basis):
            solution[b_idx] = round(tableau[i][-1], 4)

        self.result.z_value  = round(tableau[n_cons][-1], 4)
        self.result.solution = {f'x{i+1}': solution[i] for i in range(n_vars)}

    def _solve_min(self):
        """
        Minimization via Duality:
          Primal (MIN):  min  c^T x    s.t.  Ax >= b,  x >= 0
          Dual   (MAX):  max  b^T y    s.t.  A^T y <= c,  y >= 0
        """
        p      = self.problem
        n_vars = p.n_vars
        n_cons = p.n_cons

        primal_c = p.obj_coeffs[:]
        primal_b = [con.rhs for con in p.constraints]
        primal_A = [con.coeffs[:] for con in p.constraints]

        # Step 0: duality explanation
        self.result.add_step(self._build_duality_explanation_step(
            n_vars, n_cons, primal_c, primal_b, primal_A
        ))

        # Build dual
        dual_n_vars = n_cons
        dual_n_cons = n_vars
        dual_c      = primal_b[:]
        dual_A      = [[primal_A[i][j] for i in range(n_cons)] for j in range(n_vars)]
        dual_b      = primal_c[:]

        var_names = ([f'y{i+1}' for i in range(dual_n_vars)] +
                     [f's{j+1}' for j in range(dual_n_cons)])

        tableau, basis = self._build_tableau(dual_c, dual_A, dual_b, dual_n_cons)

        self.result.add_step(SimplexStep(
            title='Step 1 — Initial Dual Tableau',
            explanation=('Set up the initial simplex tableau for the DUAL (MAX) problem '
                         'with slack variables.'),
            tableau=self._tableau_to_dict(tableau, basis, var_names, dual_n_cons)
        ))

        self._run_simplex(tableau, basis, var_names, dual_n_cons, dual_n_vars, mode='min')

        # Recover primal solution
        dual_z   = round(tableau[dual_n_cons][-1], 4)
        sol_dict = {}
        for j in range(n_vars):
            slack_col          = dual_n_vars + j
            sol_dict[f'x{j+1}'] = round(tableau[dual_n_cons][slack_col], 4)

        self.result.z_value  = dual_z
        self.result.solution = sol_dict

        recovery_text = (
            f'By the <b>Strong Duality Theorem</b>: '
            f'optimal MIN primal = optimal MAX dual.<br>'
            f'Dual optimal Z = {dual_z} -> Primal minimum Z = {dual_z}.<br><br>'
            f'Primal variables recovered from the objective row of the dual tableau '
            f'(slack columns = shadow prices):<br>'
            + ', '.join(
                f'x{j+1} = s{j+1} = {sol_dict[f"x{j+1}"]}'
                for j in range(n_vars)
            )
        )
        self.result.add_step(SimplexStep(
            title='Final Step — Recover Primal Solution from Dual',
            explanation=recovery_text,
            tableau=None
        ))
        self.result.add_message(
            f'Minimization solved via Duality. Primal minimum Z = {dual_z}'
        )

    def _run_simplex(self, tableau, basis, var_names, n_cons, n_vars, mode):
        """Run pivot iterations in-place; append a SimplexStep per iteration."""
        total_vars = len(tableau[0]) - 1
        max_iter   = 50

        for iteration in range(1, max_iter + 1):
            obj_row   = tableau[n_cons]
            pivot_col = -1
            min_val   = -1e-9
            for j in range(total_vars):
                if obj_row[j] < min_val:
                    min_val   = obj_row[j]
                    pivot_col = j

            if pivot_col == -1:
                self.result.add_message(
                    'Optimal solution reached — no more negative coefficients in objective row.'
                )
                break

            pivot_row = -1
            min_ratio = float('inf')
            for i in range(n_cons):
                if tableau[i][pivot_col] > 1e-9:
                    ratio = tableau[i][-1] / tableau[i][pivot_col]
                    if ratio < min_ratio:
                        min_ratio = ratio
                        pivot_row = i

            if pivot_row == -1:
                self.result.add_message('Problem is unbounded.')
                self.result.set_error('Unbounded problem')
                return

            entering  = var_names[pivot_col]
            leaving   = var_names[basis[pivot_row]]
            pivot_val = tableau[pivot_row][pivot_col]

            self._pivot(tableau, basis, pivot_row, pivot_col, pivot_val, n_cons)

            prefix     = 'Dual ' if mode == 'min' else ''
            iter_label = (f'Step {iteration + 1} — {prefix}Simplex Iteration {iteration}'
                          if mode == 'min' else f'Iteration {iteration}')

            self.result.add_step(SimplexStep(
                title=iter_label,
                explanation=(
                    f'{prefix}Iteration {iteration}: '
                    f'Entering variable = {entering} '
                    f'(most negative obj coefficient = {round(min_val, 4)}), '
                    f'Leaving variable = {leaving} '
                    f'(min ratio = {round(min_ratio, 4)}), '
                    f'Pivot element = {round(pivot_val, 4)} '
                    f'at row {pivot_row + 1}, col {pivot_col + 1}.'
                ),
                tableau=self._tableau_to_dict(tableau, basis, var_names, n_cons),
                pivot={
                    'row': pivot_row, 'col': pivot_col,
                    'entering': entering, 'leaving': leaving
                }
            ))

    @staticmethod
    def _build_max_matrices(constraints):
        A, b = [], []
        for con in constraints:
            row = con.coeffs[:]
            rhs = con.rhs
            if con.sign == '>=':
                row = [-v for v in row]
                rhs = -rhs
            A.append(row)
            b.append(rhs)
        return A, b

    @staticmethod
    def _build_tableau(c, A, b, n_cons):
        n_vars  = len(c)
        n_slack = n_cons
        tableau = []
        for i in range(n_cons):
            slack_row    = [0.0] * n_slack
            slack_row[i] = 1.0
            tableau.append(A[i] + slack_row + [b[i]])
        obj_row = [-v for v in c] + [0.0] * n_slack + [0.0]
        tableau.append(obj_row)
        basis = list(range(n_vars, n_vars + n_slack))
        return tableau, basis

    @staticmethod
    def _pivot(tableau, basis, pivot_row, pivot_col, pivot_val, n_cons):
        n_rows = n_cons + 1
        tableau[pivot_row] = [v / pivot_val for v in tableau[pivot_row]]
        for i in range(n_rows):
            if i != pivot_row:
                factor     = tableau[i][pivot_col]
                tableau[i] = [
                    tableau[i][j] - factor * tableau[pivot_row][j]
                    for j in range(len(tableau[i]))
                ]
        basis[pivot_row] = pivot_col

    @staticmethod
    def _tableau_to_dict(tableau, basis, var_names, n_cons):
        headers = var_names + ['RHS']
        rows = [
            {'basis': var_names[basis[i]],
             'values': [round(v, 4) for v in tableau[i]]}
            for i in range(n_cons)
        ]
        obj = {'basis': 'Z', 'values': [round(v, 4) for v in tableau[n_cons]]}
        return {'headers': headers, 'rows': rows, 'obj': obj}

    @staticmethod
    def _build_duality_explanation_step(n_vars, n_cons, primal_c, primal_b, primal_A):
        primal_obj    = ' + '.join(f'{primal_c[j]}*x{j+1}' for j in range(n_vars))
        dual_obj      = ' + '.join(f'{primal_b[i]}*y{i+1}' for i in range(n_cons))
        dual_con_strs = []
        for j in range(n_vars):
            lhs = ' + '.join(f'{primal_A[i][j]}*y{i+1}' for i in range(n_cons))
            dual_con_strs.append(f'{lhs} <= {primal_c[j]}')

        explanation = (
            f'The primal is a MINIMIZATION problem. According to duality theory, '
            f'we convert it to its dual MAXIMIZATION problem.<br><br>'
            f'<b>Primal (MIN):</b> min {primal_obj} '
            f'subject to {n_cons} constraints (>=), x >= 0<br><br>'
            f'<b>Dual (MAX):</b> max {dual_obj}<br>'
            f'subject to: {" ; ".join(dual_con_strs)} ; y >= 0<br><br>'
            f'Rule: Primal has {n_vars} variables and {n_cons} constraints -> '
            f'Dual has {n_cons} variables (y1...y{n_cons}) and {n_vars} constraints. '
            f'The objective coefficients of the primal (c) become the RHS of the dual constraints, '
            f'and the RHS of the primal (b) become the objective coefficients of the dual. '
            f'Matrix A is transposed (A^T).'
        )
        return SimplexStep(
            title='Step 0 — Duality Conversion (MIN -> MAX Dual)',
            explanation=explanation,
            tableau=None
        )