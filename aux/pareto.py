
import clingo
import fileinput

def pareto_frontier(encoding, criteria):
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

program = ""

for line in fileinput.input(encoding="utf-8"):
    if line.startswith("#pareto"):
        pass
    else:
        program += line

criteria_3 = [
    ("_makespan", False, "T", tuple(), ("makespan(T)",)),
    ("_soc", False, "T", tuple(), ("sum_of_costs(T)",)),
]

frontier = pareto_frontier(program, criteria_3)
