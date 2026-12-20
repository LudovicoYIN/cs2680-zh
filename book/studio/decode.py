"""逐位置缓存与一轮多词元投机采样。"""
from random import Random
from tiny import attend, finish, prepare, forward, greedy, VOCAB


class Cache:
    def __init__(self):
        self.keys, self.values = [], []

    def step(self, token):
        """由历史长度求位置，只追加新行，返回下一词元分布。"""
        # TODO
        x, q, k, v = prepare(token, len(self.keys))
        self.keys.append(k)
        self.values.append(v)
        return finish(x, attend(q, self.keys, self.values))
        # END


def generate(ids, count, cached=True):
    if not ids or count < 1:
        raise ValueError("需要提示和正的输出长度")
    seq = list(ids)
    rows = 0
    if cached:
        cache = Cache()
        for t in ids:
            p = cache.step(t)
        rows = len(ids)
    for i in range(count):
        if not cached:
            p = forward(seq)[-1]
            rows += len(seq)
        elif i:
            p = cache.step(seq[-1])
            rows += 1
        seq.append(greedy(p))
    return seq[len(ids):], rows


def sample(weights, rng):
    return rng.choices(range(len(weights)), weights=weights)[0]


def verify(p, q, token, rng):
    """token 已从 q 抽到。返回交付词元和是否接受原提议。"""
    # TODO
    if rng.random() < min(1, p[token] / q[token]):
        return token, True
    gap = [max(a - b, 0) for a, b in zip(p, q)]
    return sample(gap, rng), False
    # END


def speculative(ids, width, rng):
    """草稿看末项，目标看全序列。返回交付列表和接受个数。"""
    # TODO
    # 草稿模型只看最后一项，目标模型看完整历史。
    draft, proposals = list(ids), []
    for _ in range(width):
        q = forward(draft[-1:])[-1]
        t = sample(q, rng)
        draft.append(t)
        proposals.append((t, q))
    probs = forward(draft)[len(ids)-1:]
    out = []
    for (t, q), p in zip(proposals, probs):
        token, ok = verify(p, q, t, rng)
        out.append(token)
        if not ok:
            return out, len(out) - 1
    out.append(sample(probs[-1], rng))
    return out, width
    # END


if __name__ == "__main__":
    for cached in (False, True):
        print(cached, generate([1, 2, 3], 4, cached))
    rng = Random(19)
    for _ in range(5):
        print(speculative([1, 2, 3], 3, rng))
