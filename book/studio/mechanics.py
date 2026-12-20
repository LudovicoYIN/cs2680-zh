"""Technical labs 6–12. python book/studio/mechanics.py [6-12]"""
from math import exp, isclose
import sys


def matmul(a, b):
    if not a or not b or not b[0] or any(len(row) != len(b) for row in a):
        raise ValueError("矩阵内维不一致")
    if any(len(row) != len(b[0]) for row in b):
        raise ValueError("矩阵应为矩形")
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def online(scores, values, width):
    """One query, scalar values. Return context and the running (m, l, u)."""
    if not scores or len(scores) != len(values) or width < 1:
        raise ValueError("需要等长非空输入和正块长")
    m, total, acc = -float("inf"), 0, 0
    history = []
    for start in range(0, len(scores), width):
        block = scores[start:start+width]
        high = max(m, max(block))
        scale = exp(m-high)
        weights = [exp(s-high) for s in block]
        total = total*scale + sum(weights)
        acc = acc*scale + sum(w*v for w, v in zip(weights, values[start:start+width]))
        m = high
        history.append((m, total, acc))
    return acc/total, history


def streams(copy, compute, count):
    end = 0
    rows = []
    for i in range(count):
        start = max((i+1)*copy, end)
        end = start + compute
        rows.append((i, start, end))
    return rows


def chunked(prompt, chunk, cost=1):
    """One running decode, one prefill. Same cost per prompt token."""
    if chunk <= 0:
        raise ValueError("chunk must be positive")
    gaps = []
    while prompt:
        take = min(chunk, prompt)
        gaps.append(1 + cost*take)
        prompt -= take
    return gaps


def fork_tail(prefix, block, branches):
    """Physical pages after every branch appends one private token."""
    if prefix < 0 or block < 1 or branches < 1:
        raise ValueError("检查前缀、块长和分支数")
    full, tail = divmod(prefix, block)
    return full + branches, tail*(branches-1)


def quant(group, bits):
    if bits < 2 or not group:
        raise ValueError("至少两位且分组非空")
    qmax = (1 << (bits-1)) - 1
    scale = max(map(abs, group)) / qmax or 1.0
    ints = [max(-qmax, min(qmax, round(x/scale))) for x in group]
    return scale, ints, [v*scale for v in ints]


def parallel(a, w, cut):
    """Split the reduction axis across two workers and sum partial outputs."""
    if not 0 < cut < len(w):
        raise ValueError("空分片")
    left = matmul([r[:cut] for r in a], w[:cut])
    right = matmul([r[cut:] for r in a], w[cut:])
    return [[x+y for x, y in zip(l, r)] for l, r in zip(left, right)]


def run(n):
    x = [[1, 0, 2], [0, 1, 1]]
    w = [[1, 2], [3, 0], [1, -1]]
    if n == 6:
        y = matmul(x, w)
        assert y == [[3, 0], [4, -1]]
        return y
    if n == 7:
        y, hist = online([0, 1, 2], [1, 0, 3], 2)
        assert isclose(y, (1+3*exp(2))/(1+exp(1)+exp(2)))
        for size in (1, 2, 3, 4):
            assert isclose(y, online([1000,1001,1002], [1,0,3], size)[0])
        return y, hist
    if n == 8:
        rows = streams(3, 5, 4)
        assert rows[-1][-1] == 23 and streams(5, 3, 4)[-1][-1] == 23
        return rows
    if n == 9:
        gaps = [chunked(12, size) for size in (12, 4, 2)]
        assert [max(g) for g in gaps] == [13, 5, 3]
        return gaps
    if n == 10:
        rows = [fork_tail(t, 4, 3) for t in (7, 8, 9)]
        assert rows == [(4, 6), (5, 0), (5, 2)]
        return rows
    if n == 11:
        values = [0, 1, 2, 28]
        rows = [quant(values, bits) for bits in (4, 8)]
        assert rows[0][1] == [0, 0, 0, 7]
        assert quant([0, 0], 4)[2] == [0, 0]
        return rows
    if n == 12:
        for cut in (1, 2):
            assert parallel(x, w, cut) == matmul(x, w)
        return parallel(x, w, 1)
    raise ValueError(n)


if __name__ == "__main__":
    for number in ([int(sys.argv[1])] if len(sys.argv) > 1 else range(6, 13)):
        print(number, run(number))
