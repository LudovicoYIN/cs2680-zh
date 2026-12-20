"""两次读写与融合算子对照。可选依赖 CuPy，需要 NVIDIA CUDA 环境。"""
import json
import statistics
import sys
import cupy as cp
import numpy as np

code = """
extern "C" __global__ void affine(const float* x, float* y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) y[i] = x[i] * 2.0f - 1.0f;
}
extern "C" __global__ void relu(const float* x, float* y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) y[i] = fmaxf(0.0f, x[i]);
}
extern "C" __global__ void fused(const float* x, float* y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) y[i] = fmaxf(0.0f, x[i] * 2.0f - 1.0f);
}
"""


def measure(n, block):
    mod = cp.RawModule(code=code)
    affine, relu, fused = map(mod.get_function, ("affine", "relu", "fused"))
    host = np.linspace(0, 1, n, dtype=np.float32)
    x = cp.asarray(host)
    tmp, y = cp.empty_like(x), cp.empty_like(x)
    grid = ((n + block - 1) // block,)

    def run(single):
        if single:
            fused(grid, (block,), (x, y, np.int32(n)))
        else:
            affine(grid, (block,), (x, tmp, np.int32(n)))
            relu(grid, (block,), (tmp, y, np.int32(n)))

    for single in [False, True]:
        for _ in range(10):
            run(single)
        np.testing.assert_array_equal(cp.asnumpy(y), np.maximum(host * 2 - 1, 0))
    times = [[], []]
    start, stop = cp.cuda.Event(), cp.cuda.Event()
    for i in range(31):
        for mode in [i % 2, 1 - i % 2]:
            start.record()
            for _ in range(10):
                run(mode)
            stop.record()
            stop.synchronize()
            times[mode].append(round(cp.cuda.get_elapsed_time(start, stop) / 10, 6))
    return dict(n=n, block=block, split_ms=times[0], fused_ms=times[1],
                medians=[statistics.median(t) for t in times])


if __name__ == "__main__":
    d = cp.cuda.runtime
    print(json.dumps(dict(gpu=d.getDeviceProperties(0)["name"].decode(),
                          driver=d.driverGetVersion(), runtime=d.runtimeGetVersion(),
                          cupy=cp.__version__, python=sys.version.split()[0],
                          warmup=10, inner=10, trials=31, dtype="float32",
                          rows=[measure(n, 256) for n in (1048579, 4194304, 16777216)])))
