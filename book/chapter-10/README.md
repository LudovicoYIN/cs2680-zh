# 第 10 章　用任务账本定位成本和延迟

原课 10 月 7 日 · [课件与阅读](../guide/README.md#lesson-10) · [项目 4](../guide/README.md#project-4)

同批 20 题，两套配置分别用时 112 和 78 分钟。比较总耗时、每道成功题的成本和实际交付数，三个指标回答不同问题。

**练习**　`python3 book/practice/run.py start 10`

## 10.1 钱花在哪些重复输入上？

假设三次请求各增加 100 个新输入词元，框架每次都带上之前的输入。忽略输出、系统指令与缓存，服务看到的输入合计是 100＋200＋300＝600 个词元。看最后一条请求的长度只能得到 300。历史越长，每一步重送的内容越值得检查。

用[同批任务对照](../../coursework/assignments/04-mads-serve/results/public-20-draft-comparison.json)里的基线数据动手算：5,607,086 个输入词元分布在 865 次请求中，平均约 6,482 个。平均值不能区分固定前缀和新题面；若要估算实际账单，还要知道缓存命中、不同词元的价格和计费方式。本地 3090 的用电成本则需要功率和持续时间。

```python
import json
from pathlib import Path

def costs(run):
    mean_input = round(run["input_tokens"] / run["requests"])
    solved = run["solved"]
    per_success = round(run["wall_seconds"] / solved, 1) if solved else None
    return [mean_input, per_success]

p = Path("coursework/assignments/04-mads-serve/results/public-20-draft-comparison.json")
report = json.loads(p.read_text(encoding="utf-8"))
for name in ("baseline", "candidate"):
    print(name, costs(report[name]))
assert costs(dict(requests=3, input_tokens=12, wall_seconds=6, solved=0)) == [4, None]
```

输出为 `baseline [6482, 961.7]` 和 `candidate [6432, 930.1]`。两列分别是每请求平均输入词元、每份成功修复分摊的墙钟秒数。不要再把二者相除去推断模型生成速度：其中一个分母是请求，另一个是成功任务。

**延伸阅读**　[Datawhale《DIY-LLM》第 10 章第 3.4 节](https://github.com/datawhalechina/diy-llm/blob/f329bf96ab359eec3445a03909a826baeab301da/docs/zh/chapter10/chapter10_推理.md#34-提示词压缩)讲解提示词压缩。如果要减少本节反复发送的历史，先圈出必须保留的工具返回，再算三次请求各少传多少词元。

> 课程出处　[中文课件 · 第 6 页](../../doc/slides/8_agent_design_5.html#page=6) · [原课 PDF 第 6–25 页](https://cs2680.seas.harvard.edu/slides/8_agent_design_5.pdf#page=6)

## 10.2 哪一步真的在关键路径上？

定位文件耗时 2 秒，两组只读检查并行用时 5 秒和 8 秒，汇总再用 1 秒。最快完成时间为 `2 + max(5, 8) + 1 = 11` 秒。

![关键路径经过检查 B](assets/fig-10-1.png)

**图 10.1　关键路径经过检查 B。** 两项检查同时开始，A 提前 3 秒结束；单独加速 A，汇总仍要等 B 到第 10 秒。

**卡住时**　如果两列单位说不清，用笔将 input_tokens 连到 requests，将整批 wall_seconds 连到 solved。第二列表示整批开销分摊到成功题上，不能据此推断某道成功题实际运行了多少秒。

> 课程出处　[中文课件 · 第 28 页](../../doc/slides/8_agent_design_5.html#page=28) · [原课 PDF 第 28–34 页](https://cs2680.seas.harvard.edu/slides/8_agent_design_5.pdf#page=28)

## 10.3 两个更快的方案该选哪个？

实测基线用 6,731.678 秒修好 7 题，候选用 4,650.556 秒修好 5 题。按整批墙钟时间，后者快了约 1.45 倍；按每份成功修复分摊整批时间，约为 962 秒与 930 秒。两种口径都忽略了具体漏掉了哪两题，业务价值不同会改变选择。[逐题配对记录](../../coursework/assignments/04-mads-serve/results/public-20-draft-comparison.json)

![同一批 20 道仓库题](assets/fig-10-2.png)

**图 10.2　同一批 20 道仓库题。** 候选在 80 分钟内完成整批，最终少通过两题。要比较截止时的成绩，还需基线逐题完成时刻。

若目标是两小时内尽量多修好同一批题，先从两个已观测结果中选择，再列出可能改变选择的证据。例如允许把节余时间用于重试时，需要测重试的成功率和成本。单批结果不能替未来重试预先记分。给下一次实验固定输入、起点和预算，只改一个运行条件。

**动手**　比较基线与候选两行，再加一行“跑完但零题通过”。最后一行仍能报告每次请求的输入量，每成功题用时填 None，不能填 0 秒。在根目录运行 `python3 book/practice/run.py check 10` 核对本章样本。

> 课程出处　[中文课件 · 第 25 页](../../doc/slides/8_agent_design_5.html#page=25) · [原课 PDF 第 25–38 页](https://cs2680.seas.harvard.edu/slides/8_agent_design_5.pdf#page=25)

## 10.4 为什么一次调用便宜了，完成一道题却更贵？

给两个方案各发 100 道相同的题。甲每次调用 0.02 元，平均每题 5 次，完成 80 题。乙每次只要 0.01 元，平均需要 9 次，完成 60 题。失败任务的调用也计费。以下使用假设价格。

![从请求账单还原任务成本](assets/focus-10-3.png)

**图 10.3　从请求账单还原任务成本。** 甲总计 10 元，每次成功 0.125 元。乙虽然少花 1 元，每次成功却要 0.15 元。

固定乙的支出 9 元，如果成功数为 s，追平甲的条件是 9/s ≤ 0.125，即至少完成 72 题。这个阈值依赖总支出固定；若多做对题目需要增加重试次数，分子也会变化。

![成功率决定省钱的界线](assets/focus-10-4.png)

**图 10.4　成功率决定省钱的界线。** 交点对应 72 题。点之间的线仅用于连接展示的几组情景。

若给乙追加 1 元预算，至少要完成 80 题才能保持每题 0.125 元。再核对那 80 题是否涵盖关键业务，平均成本无法表达遗漏特定任务的后果。

**本章小结**　关键路径决定完工时间，失败尝试也计入成本。

**基础自查**　把每次调用归到任务。

### 章末练习　进阶 · 最低延迟与最多成功数

某批任务方案甲用 100 秒通过 4 题，乙用 80 秒通过 3 题。分别计算整批用时和每个成功任务分摊的秒数。若要求至少交付 4 题，该选哪个？

**参考解答**　乙整批少用 20 秒。甲每份成功分摊 25 秒，乙约 26.67 秒；在给定的成功数门槛下甲达标。若要加入重试，还要另测它的时间和效果。

**挑战**　令最短分支多重试两次，求关键路径发生变化的条件。
