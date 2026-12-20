"""仅监听本机。python serve.py 启动，python serve.py bench 自测后退出。"""
import json
import math
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from http.client import HTTPConnection
from threading import Thread
from time import perf_counter
from decode import generate


def respond(ids, count, cache):
    """调用生成器，把结果和行数装进可序列化的字典。"""
    # TODO
    output, rows = generate(ids, count, cache)
    return dict(output=output, rows=rows)
    # END


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.path != "/generate" or not 0 < size <= 1024:
                raise ValueError
            body = json.loads(self.rfile.read(size))
            ids, count, cache = body["ids"], body["count"], body["cache"]
            if (type(ids) is not list or not 1 <= len(ids) <= 32 or
                    type(count) is not int or not 1 <= count <= 16 or
                    type(cache) is not bool):
                raise ValueError
            reply = json.dumps(respond(ids, count, cache)).encode()
        except (KeyError, TypeError, ValueError, RecursionError):
            self.send_error(400, "invalid input")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)


def query(port, ids, count, cache, path="/generate"):
    client = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        body = json.dumps(dict(ids=ids, count=count, cache=cache))
        client.request("POST", path, body, {"Content-Type": "application/json"})
        response = client.getresponse()
        if response.status != 200:
            raise ValueError(response.status)
        return json.loads(response.read())
    finally:
        client.close()


def summarize(ms, count):
    """串行等长请求，返回最近秩 P50、P95 和每秒输出词元。"""
    # TODO
    times = sorted(ms)
    n = len(times)
    def percentile(p):
        return times[math.ceil(n * p) - 1]
    return percentile(.50), percentile(.95), n * count * 1000 / sum(times)
    # END


def timed_query(port, ids, count, cached):
    """返回完整响应和端到端毫秒数。"""
    # TODO
    start = perf_counter()
    reply = query(port, ids, count, cached)
    return reply, (perf_counter() - start) * 1000
    # END


def bench(port, repeat=20):
    samples = {False: [], True: []}
    rows = {}
    ids, count = [1, 2, 3], 4
    expected = query(port, ids, count, False)["output"]
    query(port, ids, count, True)
    for i in range(repeat):
        for cached in (bool(i % 2), not bool(i % 2)):
            reply, elapsed = timed_query(port, ids, count, cached)
            samples[cached].append(elapsed)
            if reply["output"] != expected:
                raise AssertionError("两条路径输出不一致")
            rows[cached] = reply["rows"]
    for cached, ms in samples.items():
        print(json.dumps(dict(cache=cached, output=expected, rows=rows[cached],
                              ms=ms, p50_p95_tok_s=summarize(ms, count))))


if __name__ == "__main__":
    test = sys.argv[1:] == ["bench"]
    with HTTPServer(("127.0.0.1", 0 if test else 8268), Handler) as server:
        if test:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                bench(server.server_port)
            finally:
                server.shutdown()
                thread.join()
        else:
            print("http://127.0.0.1:8268/generate")
            server.serve_forever()
