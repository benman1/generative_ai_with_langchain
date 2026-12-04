"""L15: refund rules as data, checked by the z3 solver.

When an action breaks the policy, the solver's unsat core names a minimal set
of rules that conflict with it. It is one such set, not necessarily every
rule the action breaks.
"""

# listing:start
from z3 import Bool, Implies, Int, Solver, unsat

amount, hours, approved = Int("amount"), Int("hours"), Bool("approved")
FACTS = {"amount": amount, "hours": hours, "approved": approved}
RULES = {
    "max_refund": amount <= 500,
    "refund_window": hours <= 24,
    "large_needs_approval": Implies(amount > 200, approved),
}
# listing:end

# listing:start
def broken_rules(action):
    solver = Solver()
    for name, rule in RULES.items():
        solver.assert_and_track(rule, name)
    for name, value in action.items():
        solver.assert_and_track(FACTS[name] == value, "fact_" + name)
    if solver.check() != unsat:
        return []
    return [str(c) for c in solver.unsat_core() if str(c) in RULES]
# listing:end


if __name__ == "__main__":
    # listing:start
    for action in [{"amount": 90, "hours": 3, "approved": False},
                   {"amount": 900, "hours": 3, "approved": False},
                   {"amount": 300, "hours": 30, "approved": True}]:
        print(action, "->", broken_rules(action) or "allowed")
    # listing:end
