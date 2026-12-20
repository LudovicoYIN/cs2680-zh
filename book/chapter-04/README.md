# 第 4 章　给编码智能体设计工具和上下文

原课 9 月 16 日 · [课件与阅读](../guide/README.md#lesson-04) · [项目 1](../guide/README.md#project-1)

输入 2、4、16、8，延迟报告给出中位数 8。正确值为 6。用一条失败测试定位下标错误，再验证修复是否保留原有行为。

**练习**　`python3 book/practice/run.py start 04`

## 4.1 从错误现象找到读文件的位置

打开[中位数练习](../../coursework/assignments/01-mads-lens/latency-exercise/report.py)。已知函数名时，精确查找 `median_seconds` 很便宜；只知道“偶数个观测值算错了”时，测试名和失败断言更有辨识度。语义搜索能给出候选位置，但要把候选变成证据，还需要读定义和调用处。

在仓库根目录运行 `rg -n 'median_seconds' coursework/assignments/01-mads-lens/latency-exercise`。电脑上没有 rg 时，在编辑器里打开该练习目录，用全局搜索查同一个函数名。把结果分成定义、生产代码调用、测试调用，再决定先读哪两行。用输入 2、4、16、8 验算：排序后中间两项是 4 和 8。若程序返回 8，你现在有了一个小到可以手算的失败用例。

![偶数样本的两个中点](assets/fig-04-1.png)

**图 4.1　偶数样本的两个中点。** 长度除以 2 取整得到下标 2；直接取该项会漏掉左邻的 4。数据来自中位数练习。

如果你先搜 `return 8`，很可能什么都搜不到。这个错误的 8 是输入通过下标运算得到的，源码里无须出现常量 8。先从失败断言找到调用的函数名，再去看函数怎样选下标，这条查找路线即使换一组数字仍然适用。

> 课程出处　[中文课件 · 第 4 页](../../doc/slides/4_agent_design_1.html#page=4) · [原课 PDF 第 4–15 页](https://cs2680.seas.harvard.edu/slides/4_agent_design_1.pdf#page=4)

## 4.2 编辑工具怎样知道改对了位置？

整文件重写需要让模型重新生成大量未变文本；定点替换只提交旧片段和新片段，但同一旧片段可能出现两次。设计一个替换工具时，让它在匹配数为零或多于一处时返回诊断，让调用者补充上下文。这样“调用成功”的含义才清楚。

**先写一个会挑错的测试。** 以下是从中位数问题抽出的教学例子。输入故意打乱顺序，预期值由手算得到。先运行原函数，观察哪一行暴露了问题，再只修改取中点的部分。

```python
def upper_middle(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2]

for sample, expected in [([9, 1, 3], 3), ([9, 3, 1, 3], 3), ([9, 5, 1, 3], 4)]:
    actual = upper_middle(sample)
    print(expected, actual, actual == expected)
```

三行末尾依次为 True、True、False。第二组长度为偶数，中间却恰好都是 3。第三组把两个中点分开，才让“总取右边”暴露出来。再给自己的修复版加一条空列表测试，按练习接口应返回 `None`。

读[编辑轨迹](../../coursework/assignments/01-mads-lens/results/latency-excerpt.jsonl)里 Edit 的输入，指出哪段旧代码帮助工具定位。随后找对应结果。再看 Bash：文件修改成功，运行测试仍可能需要单独授权。写一个验收句时为两者分别标状态，并说明哪条新的观察才能证明修复有效。

**自己复现一次。** 复制整个 `latency-exercise` 文件夹，进入副本，运行 `python3 -m unittest -v test_report`（Windows 用 `py` 替换 `python3`）。初次应该有 3 项通过，只有 `test_even` 失败，输出显示 `8 != 6`。若提示找不到测试模块，检查终端当前目录下能否看到 `test_report.py`。

在副本的 `report.py` 里保留空输入检查，把最后一行 `return values[len(values) // 2]` 换成下面四行。先预测四项各自的结果，再运行同一条测试命令。

```text
    middle = len(values) // 2
    if len(values) % 2 == 0:
        return (values[middle - 1] + values[middle]) / 2
    return values[middle]
```

再次运行应显示四项全部通过，包括从实际缓存记录读取数据的测试；如果仍返回 8，请先确认改动和终端使用的是同一个副本。

将自己的测试输出与第一章观察台的独立证据并排：在 workshop 目录运行 `python3 observe.py --case repair --with-tests`。一边是你刚才运行的测试，一边是随书实验的原始记录。预期行为应一致，机器路径和执行耗时可以不同。

**卡住时**　若偶数样本输出 8，先将排序后的四个位置从 0 编到 3，用笔圈住中间的 1、2 两个位置。再换成三个数，检查先前规则会不会意外取到两个值；空输入要在取下标前处理。

> 课程出处　[中文课件 · 第 17 页](../../doc/slides/4_agent_design_1.html#page=17) · [原课 PDF 第 17–25 页](https://cs2680.seas.harvard.edu/slides/4_agent_design_1.pdf#page=17)

## 4.3 上下文装不下整份日志时留什么？

设想一个工具吐出两千行测试输出，真正有用的是失败测试名、断言、文件位置和最后的退出状态。把这四项连同可回读的完整日志位置留下，下一轮就能定位。若只保留“测试有问题”，模型会丢失下一步需要的线索；若原样堆入每次输出，同一噪声会在以后多轮重复付费。

![从测试日志提取交接信息](assets/fig-04-2.png)

**图 4.2　从测试日志提取交接信息。** 保留输入、预期值、函数位置和验证结果，接手人就能重放故障。

把[独立测试结果](../../coursework/assignments/01-mads-lens/results/latency-tests.json)压成三句话，分别描述原行为、修改后行为和仍未覆盖的情况。让另一位读者只凭摘要回答“哪个输入原来返回了 8”。答不出来，说明摘要裁掉了关键证据。

**动手**　给接手的人写一条精简记录，包含旧输出 8、新输出 6 和对应测试。再换成中间两数相同的输入，解释为什么只测这一组发现不了原错误。在根目录运行 `python3 book/practice/run.py check 04` 核对本章样本。

**延伸阅读**　在[Datawhale《Hello-Agents》第 9.2.3 节](https://github.com/datawhalechina/hello-agents/blob/c52b39dc875ca67b973dfbb3ffa8b9b675654e77/docs/chapter9/第九章%20上下文工程.md#923-面向长时程任务的上下文工程)中可以读到长任务的上下文压缩方法。用本章的三句话摘要试一遍：压缩前后，读者都能找出原来返回 8 的输入吗？

> 课程出处　[中文课件 · 第 41 页](../../doc/slides/4_agent_design_1.html#page=41) · [原课 PDF 第 41–51 页](https://cs2680.seas.harvard.edu/slides/4_agent_design_1.pdf#page=41)

<a id="section-4"></a>

## 4.4 把一次中位数修复写成决策循环

固定输入契约为非空、已升序的数列。长度为 2k + 1 时，中点下标为 k。长度为 2k 时，左右各取 k 项，边界两项正好是 k − 1 和 k。即使代码只错一行，智能体仍要先弄清输入有没有排序。

![什么输入能暴露错误](assets/focus-04-3.png)

**图 4.3　中位数的判别用例。** 两项相等时，旧实现也能通过。试用两项不同的 [1, 2]，旧实现给 2，正确值为 1.5。

把决策交给一个只读历史记录的函数。第一步拿到源码，第二步取得失败用例，第三步申请替换，第四步重跑测试。若修改后仍失败，保留两次测试结果并停下，避免重复提交同一个补丁。

![四次工具调用构成一次修复](assets/focus-04-4.png)

**图 4.4　四次工具调用构成一次修复。** 状态由回执决定。输入已是正确版本时，读完并测试即可结束。

把预算从四次减到三次。此时源码已经变了，但智能体还没看到复测结果。将这个状态保留下来，第 8 章会用独立评分器重新检查它。

### 从零实现 1　用回执驱动一个编码智能体

编辑个人目录中的 `my-course/studio/agent.py`。第一次练习先在解压根目录运行 `python3 book/studio/lab.py start`。脚手架会创建五个文件，保留已存在的个人解法。Windows 可用 `py -3` 代替 `python3`。

**先画状态，再写策略。** 输入 trace 是按时间排列的二元组列表。空列表时返回字符串 `read`。读取后返回 `test`，执行器会把实际值和预期值放进字典。两者相等则返回 `done`。若不同，只有读过已知错误版本 BUG 且还没改过时才返回 `patch`。改过以后再测，第二次仍失败则返回 `stop`。

```python
def next_action(history):
    if not history:
        return "read"
    tool, result = history[-1]
    if tool in ("read", "patch"):
        return "test"
    if result["actual"] == result["expected"]:
        return "done"
    return "stop"  # 在这里补上允许修改的分支
```

**接着实现执行器 repair。** 从空列表 trace 开始。循环里用 `policy(trace.copy())` 获取动作。返回值始终为三元组 `(状态, 当前源码, trace)`。按下表从上到下匹配，每一轮只处理第一条符合的规则。

| 条件 | 动作与回执 |
| --- | --- |
| done 或 stop | 仅当 done 且最后一项是通过的 test 才返回 pass，否则返回 failed |
| 历史长度达到 limit | 返回 budget，保留已经修改的源码 |
| read | 结果就是当前 source 字符串 |
| test | 用 run_case 执行 [2, 4, 8, 9]，返回含 actual 和 expected 的字典，期望为 6 |
| patch | 仅当读过 BUG 且当前仍是 BUG 时，将 source 替换为 FIX，回执为 updated |
| 未授权或未知动作 | 返回 denied，不执行动作 |

成功调用工具后追加 `(动作名, 回执)`。为理解检查顺序，设刚好用尽四次机会，最后一条是通过回执。终止动作不消耗工具预算；若先检查长度，会把合法交付误判成超支。

把示例 next_action 的逻辑写进 `decide(trace)`，将 history 换成 trace。写好 repair 后，先保留策略最后的 stop，运行 `python3 my-course/studio/agent.py`。你会看到 read 和 test 两项，结束原因为 failed。插入补丁分支后，输出应多出 patch 和 test，结束原因为 pass。检查是否读过旧版本时，可用 `("read", BUG) in trace`。

**拆开策略与工具。** 这个小智能体用规则代替语言模型，修复候选限于两个固定版本。执行器只对随书源码运行用例，策略不能传入任意程序。即使策略开局就说 done，执行器也会检查最后一次测试回执，拒绝空口交付。

**换个输入。** 用 `repair(FIX)` 从正确版本开始。合理的轨迹只有读和测。若又触发修改，检查策略是否在收到实际结果前就认定存在错误。

**验收**　从解压根目录运行 `python3 book/studio/lab.py check 1`。通过后可与[参考实现](../studio/agent.py)对照。

**本章小结**　修复要经过复现、定位、修改和回归。

**基础自查**　说出偶数长度的两个中点。

### 章末练习　进阶 · 换输入验收修复

把偶数样本改成 [9, 1, 3, 3]。原来那条“取排序后右中间元素”的错误实现能否碰巧通过？再选一组四个数，让旧实现必然失败。

**参考解答**　排序后是 [1, 3, 3, 9]，旧实现也会返回正确的 3。换成 [1, 3, 5, 9]，中间两项不同，正确答案为 4，旧实现返回 5。测试要能把两种行为区分开。

**挑战**　让工具读取后源码被其他人改动，验证旧补丁被拒绝。
