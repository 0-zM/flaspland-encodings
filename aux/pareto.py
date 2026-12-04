import clingo
import clingo.ast
import fileinput
import re

class ParetoTransformer(clingo.ast.Transformer):
    def __init__(self):
        super().__init__()
        self.opt_constraints = dict()

    def visit_Minimize(self, node):
        priority = node.priority.symbol.number
        if not priority in self.opt_constraints:
            self.opt_constraints[priority] = []
        self.opt_constraints[priority].append(node) 
        return node

    def make_aggregate_constraints(self):
        constraint_keys = sorted(self.opt_constraints, reverse=True)
        aggregate_constraints = []
        key_strs = tuple(f"_pareto_{key}" for key in constraint_keys)

        for key in constraint_keys:
            key_str = f"_pareto_{key}"
            spoof_position = clingo.ast.Position(key_str, 0, 0)
            spoof_location = clingo.ast.Location(spoof_position, spoof_position)
            body_elements = []

            for i in self.opt_constraints[key]:
                body_elements.append(
                    clingo.ast.BodyAggregateElement(
                        [i.weight] + list(i.terms), i.body
                    )
                )

            ag = clingo.ast.BodyAggregate(
                spoof_location,
                clingo.ast.Guard(
                    clingo.ast.ComparisonOperator.LessEqual,
                    clingo.ast.Variable(spoof_location, key_str)
                ), 
                clingo.ast.AggregateFunction.Sum,
                body_elements,
                None
            )
            aggregate_constraints.append(ag)

        return key_strs, clingo.ast.Rule(
            spoof_location,
            clingo.ast.BooleanConstant(0),
            aggregate_constraints
        )

def do_pareto(encoding):
    p = ParetoTransformer()
    clingo.ast.parse_string(encoding, p, logger = lambda *i: None)
    key_strs, constraints = p.make_aggregate_constraints()
    
    ctl = clingo.control.Control()
    ctl.add(encoding)
    ctl.ground()

    ctl.add("aggregates", key_strs, str(constraints))

    while True:
        satisfiable = False

        for model in ctl.solve(yield_=True):
            satisfiable = True
        if not satisfiable:
            break

        yield model
        ctl.ground([("aggregates", [clingo.Number(cost) for cost in model.cost])])

def pareto_frontier_old(encoding, criteria):
    assert len(criteria) != 0
    ctl = clingo.control.Control()
    ctl.add(encoding)
    for i, criterion in enumerate(criteria):
        name, maximize, weight, terms, literals = criterion
        criterion_str = (
            f"#{"maximize" if maximize else "minimize"} " +
            f"{{{weight}@{-i}{", " if terms else ""}{", ".join(terms)} : {", ".join(literals)}}}."
        )
        ctl.add(criterion_str)

    ctl.ground()

    exclusions = []
    exclusion_names = []
    for i, criterion in enumerate(criteria):
        name, maximize, weight, terms, literals = criterion
        condition_str = (
            f"#sum {{{weight}{", " if terms else ""}{", ".join(terms)} : {", ".join(literals)}}} " +
            f"{"<=" if maximize else ">="} {name}"
        )
        exclusions.append(condition_str)
        exclusion_names.append(name)
    exclusion_str = f":- {", ".join(exclusions)}."
    ctl.add("exclusion", exclusion_names, exclusion_str)

    while True:
        satisfiable = False

        for model in ctl.solve(yield_=True):
            satisfiable = True
        if not satisfiable:
            break

        print("%", model.cost, model)
        ctl.ground([("exclusion", [clingo.Number(abs(cost)) for cost in model.cost])])

if __name__ == "__main__":
    program = ""

    for line in fileinput.input(encoding="utf-8"):
        program += line

    for model in do_pareto(program):
        print("%", model.cost, model)
