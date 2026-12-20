"""在解压根目录运行 python book/studio/lab.py start / check 1 / demo。"""
import argparse
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "my-course" / "studio"
MODULES = ["agent", "grade", "tiny", "decode", "serve"]


def start():
    WORK.mkdir(parents=True, exist_ok=True)
    for module in MODULES:
        dest = WORK / (module + ".py")
        source = (HERE / dest.name).read_text(encoding="utf8")
        skeleton = re.sub(r"(?ms)^( +)# TODO\n.*?^\1# END$",
                          r'\1# TODO\n\1raise NotImplementedError("请补全函数")', source)
        if not dest.exists():
            with dest.open("x", encoding="utf8") as f:
                f.write(skeleton)
        print(dest)


def expect(actual, wanted, note):
    if actual != wanted:
        raise AssertionError(f"{note}，预期 {wanted}，得到 {actual}")


def one():
    from agent import repair, FIX
    state, source, log = repair()
    expect(repair(policy=lambda _: "done")[0], "failed", "不能省略复测")
    expect(repair(policy=lambda _: "other")[0], "denied", "拒绝未知工具")
    expect((state, source), ("pass", FIX), "修复后要复测")
    expect([t for t, _ in log], ["read", "test", "patch", "test"], "核对工具顺序")
    expect(repair(FIX)[2][-1][0], "test", "已正确的版本也要验证")
    expect(len(repair(FIX)[2]), 2, "无需重复修改")
    expect(repair(limit=3)[0], "budget", "限制三次调用")
    expect(repair(policy=lambda _: "patch")[0], "denied", "禁止盲写")


def two():
    from grade import audit, evaluate
    expect(audit(2), ("budget", 2, 2, False), "修改前")
    expect(audit(3), ("budget", 3, 5, False), "未完成复测")
    expect(audit(4), ("pass", 4, 5, True), "两道门槛")
    rows, ok = evaluate(lambda x: x[99])
    expect((len(rows), rows[0], ok), (5, ("IndexError", 6, False), False), "异常也占分母")


def three():
    from tiny import forward, attend, greedy
    expect(attend([0, 0], [[1, 2], [2, 3]], [[0, 4], [4, 2]]), [2, 3], "等权平均")
    p = forward([1, 2, 3])
    expect(forward([1, 2, 5])[:2], p[:2], "未来词元泄漏")
    expect([greedy(r) for r in p], [0, 4, 4], "各位置预测")
    expect([round(x, 4) for x in p[-1]], [.2045, .1592, .1021, .1084, .2966, .1292], "注意力缩放")
    expect(all(abs(sum(r)-1) < 1e-9 for r in p), True, "概率归一化")


def four():
    from decode import Cache, generate, verify, speculative
    from tiny import forward
    for ids in ([5], [1, 2, 3], [0, 0, 4, 2]):
        cache = Cache()
        for i, tok in enumerate(ids):
            expect(cache.step(tok), forward(ids[:i+1])[-1], "检查位置与追加顺序")
        expect(generate(ids, 4, True)[0], generate(ids, 4, False)[0], "生成序列")
    expect(generate([1, 2, 3], 4), ([4, 0, 0, 0], 6), "缓存行数")
    rng = Random(23)
    counts = [0, 0, 0]
    for _ in range(10000):
        t = rng.choices(range(3), [8, 2, 0])[0]
        out, ok = verify([.5, .3, .2], [.8, .2, 0], t, rng)
        counts[out] += 1
        if not ok:
            expect(out in (1, 2), True, "仅从正缺口重抽")
    print("A B C", counts)
    expect(max(abs(a-b) for a, b in zip(counts, [5000, 3000, 2000])) < 200, True, "检查拒绝后的分布")
    expect(verify([1], [1], 0, rng), (0, True), "相同分布")
    test_rng = Random(19)
    expected = [([3,4,4,0],3), ([0,2,1,1],3), ([1,2,0,1],3), ([4,4],1), ([5],0)]
    expect([speculative([1, 2, 3], 3, test_rng) for _ in range(5)], expected, "核对验证起点与首次拒绝")
    for _ in range(20):
        output, accepted = speculative([1, 2, 3], 3, rng)
        expect(len(output), accepted + 1, "首次拒绝截断或全收后加一")


def five():
    from serve import respond
    expect(respond([1, 2, 3], 4, True), {"output": [4, 0, 0, 0], "rows": 6}, "检查响应结构")
    from serve import HTTPServer, Handler, query, Thread, summarize, bench
    expect(summarize([10, 4, 2, 4], 4), (4, 10, 800), "最近秩与吞吐")
    expect(summarize(list(range(1, 21)), 1)[:2], (10, 19), "P95 不是最大值")
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            port = server.server_port
            for ids in ([], [6], [False], [0]*33):
                try:
                    query(port, ids, 1, True)
                except ValueError as exc:
                    expect(exc.args, (400,), "无效输入")
                else:
                    raise AssertionError("错误输入应拒绝")
            expect(query(port, [1, 2, 3], 4, False)["rows"], 18, "完整重算")
            bench(port)
        finally:
            server.shutdown()
            worker.join()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["start", "check", "demo"])
    parser.add_argument("stage", type=int, choices=range(1, 6), nargs="?")
    args = parser.parse_args()
    if args.mode == "start":
        return start()
    if args.mode == "check":
        if not all((WORK / (m + ".py")).exists() for m in MODULES):
            parser.error("请先运行 start")
        sys.path.insert(0, str(WORK))
    for n, check in enumerate([one, two, three, four, five], 1):
        if args.stage in (None, n):
            check()
            print("PASS", n, MODULES[n-1])


if __name__ == "__main__":
    main()
