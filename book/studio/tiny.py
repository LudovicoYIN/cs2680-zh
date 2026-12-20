"""单层、单头、宽度 4 的自回归 Transformer。随机固定权重，仅供推理教学。"""
from math import exp, sqrt, sin
from random import Random

D, VOCAB = 4, 6
rng = Random(2680)


def matrix(rows, cols):
    return [[rng.uniform(-0.5, 0.5) for _ in range(cols)] for _ in range(rows)]


E = matrix(VOCAB, D)
WQ, WK, WV, WO = (matrix(D, D) for _ in range(4))
UP, DOWN = matrix(D, 8), matrix(8, D)
HEAD = matrix(D, VOCAB)


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def project(x, w):
    return [dot(x, col) for col in zip(*w)]


def add(x, y):
    return [a + b for a, b in zip(x, y)]


def norm(x):
    scale = sqrt(dot(x, x) / len(x) + 1e-6)
    return [v / scale for v in x]


def softmax(scores):
    top = max(scores)
    weights = [exp(s - top) for s in scores]
    total = sum(weights)
    return [w / total for w in weights]


def attend(q, keys, values):
    """只接收可见行，返回一条宽度 D 的向量。"""
    # TODO
    scores = [dot(q, k) / sqrt(len(q)) for k in keys]
    weights = softmax(scores)
    return [dot(weights, col) for col in zip(*values)]
    # END


def prepare(token, pos):
    if type(token) is not int or not 0 <= token < VOCAB:
        raise ValueError("词元编号应在 0 到 5 之间")
    x = add(E[token], [sin(pos / (10 ** i)) for i in range(D)])
    h = norm(x)
    return x, project(h, WQ), project(h, WK), project(h, WV)


def finish(x, context):
    h = add(x, project(context, WO))
    inner = [max(0, a) for a in project(norm(h), UP)]
    return softmax(project(norm(add(h, project(inner, DOWN))), HEAD))


def forward(ids):
    """按位置投影，调用只看前缀的注意力，返回每个位置的下一项分布。"""
    # TODO
    rows = [prepare(t, i) for i, t in enumerate(ids)]
    keys = [r[2] for r in rows]
    values = [r[3] for r in rows]
    return [finish(x, attend(q, keys[:i+1], values[:i+1]))
            for i, (x, q, _, _) in enumerate(rows)]
    # END


def greedy(probs):
    return max(range(len(probs)), key=probs.__getitem__)


if __name__ == "__main__":
    for i, p in enumerate(forward([1, 2, 3])):
        print(i, [round(x, 4) for x in p], greedy(p))
