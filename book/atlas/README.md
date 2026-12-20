# 术语、公式与论文索引

先用中文问题找到关键词，再回到正文里的算例。数学表达采用列出的统一约定，脚本变量名以具体函数签名为准。

## 中英文术语对照

| 中文与英文 | 阅读时要问的问题 | 章节 |
| --- | --- | --- |
| 工具回执 · tool result | 返回数据与哪个请求对应？ | 1–3 |
| 运行框架 · harness | 谁负责授权、重试和终止？ | 4–6 |
| 回归 · regression | 哪项原有行为被破坏？ | 7–9 |
| 关键路径 · critical path | 缩短哪条依赖链才改变完工时刻？ | 10 |
| 张量 · tensor | 每条轴和步长分别代表什么？ | 12 |
| 嵌入 · embedding | 词元编号对应哪一行表示？ | 12 |
| 未归一化分数 · logits | 是按词表还是按历史位置归一化？ | 12 |
| 因果遮罩 · causal mask | 哪些键对当前查询不可见？ | 12 |
| 残差连接 · residual connection | 相加前两端的维度是否一致？ | 12 |
| 运算强度 · arithmetic intensity | 每搬一字节做多少浮点运算？ | 13 |
| 线程束 · warp | 多少线程在同一条路径上活跃？ | 13 |
| 核函数 · kernel | 计时覆盖了提交还是完成？ | 16 |
| 预填充 · prefill | 整段提示什么时候处理完？ | 17 |
| 解码 · decode | 当前步要读取多少历史？ | 17 |
| 归约 · reduction | 分片对应不同列还是同一项的部分和？ | 17 |
| 投机解码 · speculative decoding | 拒绝后如何恢复目标分布？ | 19 |
| 键值缓存 · KV cache | 是独占、只读共享还是可写尾块？ | 20 |
| 写时复制 · copy-on-write | 谁能修改最后一个共享块？ | 20 |
| 缩放系数 · scale | 每个分组由哪个数决定量化步长？ | 22 |
| 首词元延迟 · TTFT | 起点是入队、开始执行还是发出请求？ | 23–24 |
| 词元间延迟 · ITL | 是逐词元记录还是整段流式回执？ | 24 |

## 常用量与边界条件

| 量 | 算式 | 使用条件 |
| --- | --- | --- |
| 权重存储 | 参数量 × 每参数字节 | 另计缩放参数、填充与工作区 |
| 缓存字节 | 2 × 层数 × 已存位置 × KV 头数 × 头宽 × 元素字节 | 同构层；共享页按物理份数计 |
| 分配块数 | 位置数 ÷ 块长后向上取整 | 单条独占、无预分配 |
| 串行加速比 | 基线总耗时 ÷ 候选总耗时 | 同工作量与质量要求 |
| 最近秩分位数 | 升序第 ⌈样本数 × p⌉ 项 | 从 1 开始，0 < p ≤ 1 |
| 单次交付成本 | 全部尝试成本 ÷ 成功交付数 | 分母为零时单列无法交付 |

**单位约定**　GB 表示 10⁹ 字节，GiB 表示 2³⁰ 字节。每秒词元数要标明输入还是输出。聚合并发吞吐量的分母用整段墙钟时间，不把重叠请求的延迟相加。

## 从算例读回论文

| 论文与文档 | 先带着一个问题读 | 对照位置 |
| --- | --- | --- |
| [Vaswani 等，Attention Is All You Need](https://arxiv.org/abs/1706.03762) | 点积为什么需要缩放？ | 12.4–12.6 |
| [NVIDIA，CUDA Programming Guide](https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html) | 块与 SM 如何对应？ | 13、16 |
| [Agrawal 等，Sarathi-Serve](https://arxiv.org/abs/2403.02310) | 如何把长提示与解码放到一起？ | 17.6 |
| [Shoeybi 等，Megatron-LM](https://arxiv.org/abs/1909.08053) | 哪一次矩阵乘法后需要通信？ | 17.7 |
| [Leviathan 等，Speculative Decoding](https://arxiv.org/abs/2211.17192) | 拒绝后为什么只从缺口抽样？ | 19.2 |
| [Milakov 与 Gimelshein，Online Normalizer](https://arxiv.org/abs/1805.02867) | 新最大值到达后旧分母怎么办？ | 19.5 |
| [Dao 等，FlashAttention](https://arxiv.org/abs/2205.14135) | 哪些中间结果可以不写回显存？ | 19.5 |
| [Kwon 等，PagedAttention](https://arxiv.org/abs/2309.06180) | 哪些物理块能让多个分支共享？ | 20.4 |
| [Frantar 等，GPTQ](https://arxiv.org/abs/2210.17323) | 为什么用输入样本衡量量化误差？ | 22.5 |

本教程按哈佛 CS2680 课序组织，欢迎你[参与共建](https://github.com/LudovicoYIN/cs2680-zh/blob/main/CONTRIBUTING.md)，一起完善实验、图解与学习计划。原课要求以[哈佛课程主页](https://cs2680.seas.harvard.edu/)为准，Datawhale 延伸阅读在涉及相应概念的段落单独注明。
