# 第 8 章　给智能体打分：先定义怎样才算修好

原课 9 月 30 日 · [课件与阅读](../guide/README.md#lesson-08) · [项目 2](../guide/README.md#project-2)

一份补丁通过了 174 项检查，仍可能不能交付。用 Ansible 单题记录拆开修复目标与回归测试。

**练习**　`python3 book/practice/run.py start 08`

## 8.1 把题面写成可检验的行为

一份修复有两个责任：让原先错误的行为变对，并保持已经正确的行为。先运行原版建立基线，再在相同起点应用候选，重跑相同的检查。如果原版已经通过某项目标检查，就无法用它证明这一处是这次修复带来的提升。

在 [Ansible 单题记录](../../coursework/assignments/02-mads-loop/results/ansible-tests.json)中，`fail_to_pass` 记录原先失败、需要修复的测试，`pass_to_pass` 记录原先就通过、必须保留的行为。两组都要非空且全过。

![Ansible 验收的两道门槛](assets/fig-08-1.png)

**图 8.1　Ansible 验收的两道门槛。** 前两行来自实测，第三行只改动一项保留测试。即使总计 174/175 通过，仍有一项旧行为被破坏。

```python
import json
from pathlib import Path

def accepted(groups):
    for name in ("fail_to_pass", "pass_to_pass"):
        group = groups[name]
        if group["total"] == 0 or group["passed"] != group["total"]:
            return False
    return True

p = Path("coursework/assignments/02-mads-loop/results/ansible-tests.json")
conditions = json.loads(p.read_text(encoding="utf-8"))["conditions"]
for name, groups in conditions.items():
    print(name, accepted(groups))

empty = {"passed": 0, "total": 0}
assert not accepted({**conditions["agent"], "fail_to_pass": empty})
```

预期输出 `baseline False`、`agent True`。最后一行故意把目标组换成 0/0。把函数里的 `group["total"] == 0 or` 删除再试，断言会失败。两个零相等，却没有任何测试证明修复有效。恢复判断后，再把保留组改成 0/0，结果也应为 False。

> 课程出处　[原课 PDF 第 5–11 页](https://cs2680.seas.harvard.edu/slides/7_agent_design_4.pdf#page=5)

## 8.2 选基准前先看评分单位

有的基准看工具名和参数，有的检查网页或文件最终状态，有的在干净代码库里应用补丁后运行测试。一次工具调用正确，不代表整个用户任务完成；整题失败，也可能已经修复了多数目标行为。选评价单位时，应先回答读者最终要依赖什么。

打开[五题自主批次](../../coursework/assignments/03-mads-opt/results/public-five-dispatcher.json)，再看[单题三次评分](../../coursework/assignments/03-mads-opt/results/openlibrary-rollback-replay.json)。前者可回答“自主完成过几题”；后者可以解释一次尝试从 4/8 退到 0/8。把后者的部分通过写成整题通过，会改变分母。报告成绩时写清任务数、测试项数、是否有人工定位。

![评分单位改变排名](assets/fig-08-2.png)

**图 8.2　评分单位改变排名。** 每格代表一个用例，深色为通过。甲通过的用例更多，乙却是唯一完整交付一道题的方案。

**动手**　先独立判断两组，再把结论合起来。把同一判据用于 baseline 和 agent，写下为什么两行结果不同。

**延伸阅读**　[Datawhale《Hello-Agents》第 12.2.1 节](https://github.com/datawhalechina/hello-agents/blob/c52b39dc875ca67b973dfbb3ffa8b9b675654e77/docs/chapter12/第十二章%20智能体性能评估.md#1221-bfcl-基准介绍)介绍工具调用基准 BFCL。把“调用的函数和参数正确”与“补丁通过仓库测试”分别写成验收条件，看看两种成绩各能说明什么。

> 课程出处　[原课 PDF 第 12–24 页](https://cs2680.seas.harvard.edu/slides/7_agent_design_4.pdf#page=12)

## 8.3 给评测器做一次反向检查

把待测项目想象成考场。模型若能提前读取上游修复或隐藏检查，得分会混入答案泄漏。把修复前的源码提供给智能体，在另一个干净容器里挂入检查与候选，能把生成过程和评分过程分开。另外，评分器自身也可能装错环境，因此需要先复验“原版失败、参考修复通过”。

按[四道自建题验证步骤](https://github.com/LudovicoYIN/cs2680-zh/blob/5ce2f36d0ca8a06fbd43011575608a9bb1242c1d/coursework/assignments/02-mads-loop/mytest/README.md)选零容量回看。写下预期：第一次查看不能吞掉元素，随后迭代仍能读到它。再改变输入，把第一个元素换成 None。已有记录里一个通过 4/4 的候选在这个变式上出错了。这个反例告诉你测试集覆盖到哪儿，也给下一轮评测增加了一个可重复的问题。

把零容量回看的小测写成可手工执行的顺序。准备数据 [None, 7]，先看一眼，随后连续取出两个元素。期望的两次取出仍是 None、7。若实现把 None 同时用作“没有缓存”标记，第一眼可能看对，下一步却漏掉第一个元素。多查一步状态，就能发现只核对返回文本时漏过的问题。

**卡住时**　把目标组写成 0/0，保留组写成 1/1。若仍判断通过，把“有没有执行测试”和“执行的是否全通过”分两列填写。然后只让保留组错一项，观察哪列应翻转。

在根目录运行 `python3 book/practice/run.py check 08` 核对本章样本。

> 课程出处　[原课 PDF 第 25–34 页](https://cs2680.seas.harvard.edu/slides/7_agent_design_4.pdf#page=25)

<a id="section-4"></a>

## 8.4 同样是五项全过，哪个智能体完成了任务？

把第 4 章的同一项任务运行四次。评分器独立取得每次结束时的源码，用五组升序数组检查行为。为防止“直接声称成功”，交付还要求智能体在本轮亲自获得通过回执。这里把这条流程要求写进评分契约。

![独立评分与执行状态](assets/focus-08-3.png)

**图 8.3　独立评分与执行状态。** 结果来自随书 grade.py。预算 3 与预算 4 的最终代码相同，只有后者观察到修复后的行为。

把预算 2 的失败拆开。旧程序在长度为 1 和 3 时都通过，在三个偶数数组上失败。若测试集恰好全是奇数长度，旧程序也会得到满分。

![每一列都是一次独立调用](assets/focus-08-4.png)

**图 8.4　每一列都是一次独立调用。** 橙色表示与期望不符。第二列的 1.5 还能识别误用整数除法的补丁。

加入数组 [2, 2]，旧程序会从 2/5 变成 3/6。模型、工具和代码都没变，变化只来自测试集。对比两个版本时应保留同一批输入及逐项判定。

### 从零实现 2　把工具记录接到外部评分器

编辑个人目录中的 `my-course/studio/grade.py`。先完成实验 1。`audit(limit)` 会调用你写的修复循环，然后把最终版本交给评分器。这里要实现 `evaluate(fn)`，它只看到一个待测函数，无法得知智能体如何声称成功。

**设计返回值。** 对 CASES 中每组输入调用一次 fn。每一行都保存三项，依次为实际值、预期值、是否相等。全部通过时才给出整体成功。先用只有一个样本的版本验证行格式。

```python
def inspect_case(fn, xs, expected):
    try:
        actual = fn(xs.copy())
    except Exception as err:
        return type(err).__name__, expected, False
    return actual, expected, actual == expected

assert inspect_case(lambda x: x[1], [7], 7) == ("IndexError", 7, False)
```

把这个分支放进循环。异常处理要包住单次调用，才能继续评完余下样本。复制列表是为了防止一个待测函数原地改写测试数据，污染下一次运行。最后用 `all(row[2] for row in rows)` 汇总，返回 `(rows, 是否全过)`。

**把评分器接到修复循环。** 在 `audit(limit)` 中以 `repair(limit=limit)` 取得状态、源码与历史。用 `lambda xs: run_case(source, xs)` 将待测源码固定下来，传给 evaluate。把每行的布尔值求和得到通过数。最终返回四项，依次为原状态、历史长度、通过数、状态为 pass 且五项全过的布尔值。先手写预算 3 对应的四元组，再与程序对照。

**故意交一份有缺陷的答案。** 将 `lambda xs: 6` 交给评分器。它刚好通过智能体在修复时能看到的例子，却只能获得 1/5。再试 `lambda xs: xs[99]`，应留下五行 IndexError。若返回空列表，检查异常捕获位置。

**做一次交付复盘。** 运行 `python3 my-course/studio/grade.py`。预算从 2 增至 3 时，独立评分从 2 增至 5；从 3 增至 4 时，变化出现在运行状态。把这两个变化分别归因到修改和复测，保留五个逐例结果，避免只展示一个总分。

**验收**　从解压根目录运行 `python3 book/studio/lab.py check 2`。通过后可与[参考实现](../studio/grade.py)对照。

**本章小结**　独立评分与执行完成度分别判定。

**基础自查**　说出分母是任务还是用例。

### 章末练习　进阶 · 一份成绩单，两种结论

某候选把四项目标从 0/4 提到 4/4，旧功能却从 171/171 降到 170/171。给研究周报和准备合入代码的人各写一句结论。

**参考解答**　周报可写“四项目标均获修复，出现一项回归”。按目标和保留检查必须全过的门槛，合入结论是“暂缓”。两句话可以引用同一份结果，评价单位不同。

**挑战**　设计一个能过公开测试却会破坏原有行为的函数，再加一道保留测试。
