"""Mini AI System. Run with python book/studio/mini.py [--student] [--repeat 10]."""
import argparse
import json
import sys
from pathlib import Path
from time import perf_counter
from threading import Thread
from http.server import HTTPServer
from math import ceil

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__" and "--student" in sys.argv:
    personal = ROOT / "my-course" / "studio"
    for name in ("agent", "grade", "tiny", "decode", "serve"):
        if not (personal / (name + ".py")).is_file():
            raise SystemExit("请先完成五个实验，运行 lab.py check 验收。")
    sys.path.insert(0, str(personal))

from agent import BUG, FIX, repair, run_case
from grade import evaluate
from tiny import forward
from decode import Cache, speculative
from serve import Handler, query, respond
from random import Random

# A supervised readout fitted on six short demonstration histories.
EXAMPLES = [
    ([0], "read"), ([0, 1], "test"), ([0, 1, 2], "patch"),
    ([0, 1, 2, 3], "test"), ([0, 1, 2, 3, 4], "done"), ([0, 1, 4], "done")
]
BANK = [(forward(ids)[-1], action) for ids, action in EXAMPLES]


def encode(trace):
    ids = [0]
    for tool, result in trace:
        if tool == "test":
            ids.append(4 if result["actual"] == result["expected"] else 2)
        else:
            ids.append({"read": 1, "patch": 3}[tool])
    return ids


def classify(p, bank=BANK):
    distance, action = min((sum((x-y)**2 for x, y in zip(p, center)), label)
                           for center, label in bank)
    return action if distance < 1e-8 else "stop"


class Router(Handler):
    """Reuse the lab HTTP protocol for one action or normal generation."""
    def do_POST(self):
        if self.path == "/generate":
            return super().do_POST()
        try:
            size = int(self.headers.get("Content-Length", 0))
            if self.path != "/action" or not 0 < size <= 1024:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            ids, cached = data["ids"], data["cache"]
            if (type(ids) is not list or not 1 <= len(ids) <= 8 or
                    type(cached) is not bool or data["count"] != 1):
                raise ValueError
            if cached:
                cache = Cache()
                for token in ids:
                    p = cache.step(token)
            else:
                p = forward(ids)[-1]
            reply = json.dumps({"action": classify(p), "p": p}).encode()
        except (ValueError, TypeError, KeyError, RecursionError):
            self.send_error(400)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)


def task(port, source, budget, cached, fault=False):
    calls = []
    def policy(trace):
        ids = encode(trace)
        if fault and ids == [0, 1, 2]:
            ids[-1] = 4
        start = perf_counter()
        reply = query(port, ids, 1, cached, path="/action")
        calls.append(dict(ids=ids, action=reply["action"],
                          ms=(perf_counter()-start)*1000))
        return reply["action"]
    state, code, log = repair(source, budget, policy)
    rows, passed = evaluate(lambda xs: run_case(code, xs))
    return dict(state=state, delivered=state == "pass" and passed, tools=len(log),
                passed=sum(row[2] for row in rows), decisions=calls)


def batch(port, specs, slots, cached):
    """Continuous admission. A slot runs one token per tick. HTTP calls are serial."""
    specs = list(specs)
    if slots < 1 or any(n < 1 for _, _, n in specs):
        raise ValueError("需要正的槽数与输出长度")
    pending = list(specs)
    active = {}
    output = {key: [] for key, _, _ in pending}
    timeline = []
    while pending or active:
        while pending and len(active) < slots:
            key, ids, size = pending.pop(0)
            active[key] = (ids, size)
        timeline.append(list(active))
        for key, (ids, size) in list(active.items()):
            out = output[key]
            out.extend(query(port, ids + out, 1, cached)["output"])
            if len(out) == size:
                del active[key]
    for key, ids, size in specs:
        if output[key] != respond(ids, size, False)["output"]:
            raise AssertionError(key)
    return timeline, output


def experiment(port, repeats):
    cases = [(BUG, 4, False), (FIX, 4, False), (BUG, 3, False), (BUG, 4, True)]
    result = {}
    for cache in [False, True]:
        runs = [task(port, src, cap, cache, fault) for _ in range(repeats)
                for src, cap, fault in cases]
        times = sorted(c["ms"] for r in runs for c in r["decisions"])
        result["cached" if cache else "full"] = dict(
            cases=runs[:4], tasks=len(runs), calls=len(times),
            success=sum(r["delivered"] for r in runs)/len(runs),
            normal_success=sum(r["delivered"] for i,r in enumerate(runs) if i%4 < 2)/(2*repeats),
            p50_ms=times[ceil(.5*len(times))-1], p95_ms=times[ceil(.95*len(times))-1],
            actions_s=1000*len(times)/sum(times), raw_ms=times)
    jobs = [("A", [1], 2), ("B", [1, 2], 5), ("C", [3], 2)]
    result["batch"] = batch(port, jobs, 2, True)
    rng = Random(19)
    result["draft"] = [speculative([1, 2, 3], 3, rng) for _ in range(5)]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--repeat", type=int, default=3, choices=range(1, 101), metavar="N")
    args = parser.parse_args()
    with HTTPServer(("127.0.0.1", 0), Router) as server:
        t = Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            print(json.dumps(experiment(server.server_port, args.repeat), indent=2))
        finally:
            server.shutdown()
            t.join()
