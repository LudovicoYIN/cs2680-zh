"""把复现、回归与运行状态分开。"""
from agent import repair, run_case, BUG, FIX

CASES = [([2, 4, 8, 9], 6), ([1, 2], 1.5), ([7], 7),
         ([-3, 0, 9], 0), ([-4, -4, 8, 10], 2)]


def evaluate(fn):
    """返回每例的实际结果、异常类型和整体判定。"""
    # TODO
    rows = []
    for xs, expected in CASES:
        try:
            got = fn(xs.copy())
            rows.append((got, expected, got == expected))
        except Exception as error:
            rows.append((type(error).__name__, expected, False))
    return rows, all(row[2] for row in rows)
    # END


def audit(limit):
    """返回结束状态、调用次数、通过例数和能否交付。"""
    # TODO
    state, source, trace = repair(limit=limit)
    rows, ok = evaluate(lambda xs: run_case(source, xs))
    return state, len(trace), sum(r[2] for r in rows), state == "pass" and ok
    # END


if __name__ == "__main__":
    for source in (BUG, FIX):
        print(evaluate(lambda xs: run_case(source, xs)))
    for budget in range(2, 6):
        print(budget, audit(budget))
