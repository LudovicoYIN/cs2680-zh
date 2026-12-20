"""一个只操作内存中单份源码的编码智能体。"""
import ast

BUG = "def middle(xs):\n    return xs[len(xs) // 2]\n"
FIX = """def middle(xs):
    i = len(xs) // 2
    return xs[i] if len(xs) % 2 else (xs[i-1] + xs[i]) / 2
"""


def run_case(source, xs):
    # 只运行随书的两个固定实现。学生输入、网络输入均不作为程序执行。
    if source not in (BUG, FIX):
        raise ValueError("未知版本")
    if not xs or xs != sorted(xs):
        raise ValueError("请传入非空升序列表")
    scope = {"__builtins__": {"len": len}}
    exec(compile(ast.parse(source), "<middle>", "exec"), scope)
    return scope["middle"](xs)


def decide(trace):
    """读源码，复现错误，按观察修改，再用测试结果决定是否交付。"""
    # TODO
    if not trace:
        return "read"
    tool, result = trace[-1]
    if tool == "read" or tool == "patch":
        return "test"
    if result["actual"] == result["expected"]:
        return "done"
    if ("read", BUG) in trace and not any(t == "patch" for t, _ in trace):
        return "patch"
    return "stop"
    # END


def repair(source=BUG, limit=4, policy=decide):
    """先决定下一步，再校验终止、预算和工具权限，最后追加回执。"""
    # TODO
    trace = []
    while True:
        tool = policy(trace.copy())
        if tool in ("stop", "done"):
            ok = bool(trace and trace[-1][0] == "test" and
                      trace[-1][1]["actual"] == trace[-1][1]["expected"])
            return ("pass" if tool == "done" and ok else "failed"), source, trace
        if len(trace) >= limit:
            return "budget", source, trace
        if tool == "read":
            result = source
        elif tool == "test":
            result = {"actual": run_case(source, [2, 4, 8, 9]), "expected": 6}
        elif tool == "patch" and source == BUG and ("read", BUG) in trace:
            source, result = FIX, "updated"
        else:
            return "denied", source, trace
        trace.append((tool, result))
    # END


if __name__ == "__main__":
    status, _, events = repair()
    for index, event in enumerate(events, 1):
        print(index, event)
    print(status)
