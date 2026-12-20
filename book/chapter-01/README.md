# 第一章　从一次模型回答，到一个智能体系统

原课 9 月 2 日 · [课件与阅读](../guide/README.md#lesson-01) · [项目 1](../guide/README.md#project-1)

两次回答给出同一编号，只有首轮重新读取了文件。用 Python 和浏览器搭建[会话观察台](workshop/preview.html)，把回答追溯到工具回执。

**练习**　`python3 book/practice/run.py start 01`

## 1.1 它怎么知道文件里的编号？

有人在练习目录里放了一份 README，里面有一个批次编号。他只给 Claude Code 文件名，要求读文件并报告编号。接着他在同一个会话里追问：“刚才的编号是什么？”两次回答都是 `ORCHID-47`。先看下图，找出两次回答之间最值得留意的差别。

![ORCHID 会话的两次回答](../../coursework/assignments/01-mads-lens/results/session.png)

**图 1.1　ORCHID 会话的两次回答。** 首轮出现 Read 工具，追问直接沿用已知编号。

这种能选择工具、根据工具结果继续工作的程序，叫作智能体（agent）。首轮有一项可展开的 `Read`，第二轮直接出现了回答。只看最后两句，很容易把这两次交互理解成两次相同的计算。工具记录让我们看见，第一次回答用到了环境中的文件，追问则沿用了同一会话里的信息。

**把文件换掉，会怎样？** 设想第一次读取后，有人在磁盘上把编号改成了另一个值，然后继续问“刚才读到的编号是什么”。旧编号仍然是这个问题的正确回答。如果改问“文件里**现在**写着什么”，同一个旧答案就缺少依据。会话里保存的是上次观察，文件却可以独立变化。要验证后一种回答，观察台上应当能找到修改之后的读取及其结果。这个换文件的情境是供你推演的变式；截图记录的是前面的两次实际问答。

**动手做第一屏。** 上面的截图来自 ORCHID 会话。我们接下来用另一段带有完整工具参数的匿名实录，两轮问答围绕编号 `JADE-2525F1` 展开。先预测：只展示每轮最后一句，能判断哪一轮真正读过文件吗？

1. 解压整份阅读包。在同时看得到 `book` 和 `coursework` 的那层文件夹打开终端，运行 `cd book/chapter-01/workshop`。如已克隆仓库，则从仓库根目录执行同一条命令。
2. 运行 `python3 observe.py`（Windows 下把本章命令里的 `python3` 换成 `py -3`）。双击同目录新生成的 `report.html`。现在能看到两轮的题目说明，回复位置提示你完成 1.1。以后每次保存代码，都要重跑命令再刷新浏览器。
3. 在文本编辑器里打开同目录的 `work.py`，**只替换 `answer` 函数**。页面外壳已提供，每次把一个文件解成一组事件，下面的函数决定这一轮要显示什么。

```python
def answer(events):
    for event in reversed(events):
        if event.get("type") == "result" and not event.get("parent_tool_use_id"):
            return event.get("result") or "整轮结束，未附回复文本。"
    return "节选中没有整轮回复。"
```

从后往前找 `result`，可以跳过中途的助手发言；带 `parent_tool_use_id` 的结果属于子调用。保存并重新运行 `python3 observe.py`。第一轮应该出现子智能体报告的编号，第二轮应该出现同一个编号，两行的来源文件分别以 `turn1.jsonl`、`turn2.jsonl` 结尾。页面上的中文题目是依据实验说明补的标题，英文回复来自日志。此时还看不出是哪一轮读的文件，这正是下一节要添上的信息。

若终端提示找不到 `observe.py`，先确认当前目录里能看到它和 `work.py`。若提示找不到 JSONL，请解压整个包并保留两个顶层文件夹的位置。

**动手**　先在首轮里圈出两次工具请求，在次轮里圈出编号。记下为什么两轮都给了同一个编号，工具请求数却不同。

> 课程出处　[中文课件 · 第 36 页](../../doc/slides/1_intro.html#page=36) · [原课导论 PDF 第 36–39 页](https://cs2680.seas.harvard.edu/slides/1_intro.pdf#page=36)

<a id="section-2"></a>

## 1.2 谁决定读文件，谁真正执行了读取？

模型想知道 `sample.txt` 里写了什么，会先生成一条读取请求，参数里带着文件路径。Claude Code 的运行框架检查权限，再调用文件工具读取磁盘。工具把内容交还给框架，框架把结果放进下一轮模型输入。文件里的编号就是在这一步进入对话的。

**把“看到了什么”写成可以检查的句子。** 假设屏幕上依次出现下面四行。每揭开一行，只改动你有证据更新的那一格。

| 新出现的事件 | 工具状态 | 整轮状态 |
| --- | --- | --- |
| 发出 Read，编号 r1 | 等回执 | 未知 |
| 收到 r1 的结果，内容为 A | 这次读取成功 | 未知 |
| 助手输出文字 A | 这次读取成功 | 未知 |
| 收到本轮 result，is_error 为假 | 这次读取成功 | 完成 |

现在把第二行的编号改成 r2，其余三行不变。观察台仍可报告本轮完成，却不能把 A 填进 r1 的结果栏。这个变式能查出一种隐蔽的错误：界面只把最新的结果贴到最近的请求上，两次请求交错时就会贴错。

![一次读取的往返](assets/fig-01-3.png)

**图 1.2　一次读取的往返。** 模型产生请求，运行框架按编号路由，文件工具在操作系统中读取。返回的内容进入模型的下一轮输入。

**自己找一次证据。** 这次换成 JADE 会话。要证明“文件确实被读到”，该给同伴看哪一行？在网页里先选一行，再换到“找到委派回执”和“切到同一会话的追问”。纸上做时，先用下面四条摘录给两个调用各连一条线。

| 首轮行号 | 事件 | 原始 ID | 发生了什么 |
| --- | --- | --- | --- |
| 1 | tool_use | call-reader | 发起 Agent 委派 |
| 3 | tool_use | call-read | 请求读取 sample.txt |
| 4 | tool_result | call-read | 返回文件里的批次编号 |
| 6 | tool_result | call-reader | 子智能体把报告交回主会话 |

![JADE 会话的两层交接](assets/fig-01-2.png)

**图 1.3　JADE 会话的两层交接。** 第 4 行能证明子任务读到文件，第 6 行才证明主会话收到报告。箭头表示消息方向。

<!-- reading-experiment -->

拿[实际运行记录](../../coursework/assignments/01-mads-lens/results/nested-live-turn1.jsonl)检验这张图。先看第 3 行，Read 的参数指出要读取 `/course/demo/sample.txt`；再看第 4 行，返回文本里第一次出现 `JADE-2525F1`。这两行为什么能配成一对？请求的 `id` 和返回的 `tool_use_id` 相同，都是 `call-read`。如果同一时间发出了三次读取，只看相邻两行就可能认错文件。第三章将用这段记录展开父子智能体的委派过程。

若文件工具返回“找不到文件”，模型获得的是路径错误。下一步应检查路径，不能据此报告文件正文。

**给同一页加上可以展开的工具。** 保留上一节的 `answer`，把 `work.py` 里的 `tools` 换成下面的函数。它把请求和回执分别按编号收集，再把匹配的两条交给页面画成同一张卡。还没收到回执时，第二项为 `None`，页面会显示“尚无回执”。

```python
def tools(events):
    requests = {}
    results = {}
    for event in events:
        message = event.get("message")
        if not isinstance(message, dict):
            continue
        for block in message.get("content", []):
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                requests[block["id"]] = block
            elif block.get("type") == "tool_result":
                results[block["tool_use_id"]] = block
    return [(call, results.get(key)) for key, call in requests.items()]
```

再运行 `python3 observe.py` 并刷新。首轮应有两张卡：`Agent · 完成` 和 `Read · 完成`。点开 `Read`，在请求参数里找 `/course/demo/sample.txt`，在工具返回里找 `JADE-2525F1`。第二轮有回复而没有工具卡。这次你能用页面回答 1.1 留下的问题了。若只有一张卡，先检查两个字典是否每读一行就被清空了。

**卡住时**　如果你把两条 tool_result 都算成读取，把它们的 tool_use_id 分别写在纸上，向上找同 ID 的请求。只有 call-read 连回 Read，另一条连回 Agent。数工具请求时再把 Agent 也算上。

**延伸阅读**　想用 Python 实现一次“决定动作、执行工具、取得观察”的循环，可以读[Datawhale《Hello-Agents》第 4.2 节 ReAct](https://github.com/datawhalechina/hello-agents/blob/c52b39dc875ca67b973dfbb3ffa8b9b675654e77/docs/chapter4/第四章%20智能体经典范式构建.md#42-react)。在本节的实录里，哪条消息相当于这次读取的观察？

> 课程出处　[中文课件 · 第 40 页](../../doc/slides/1_intro.html#page=40) · [原课导论 PDF 第 40 页（幻灯片右下角标 41）](https://cs2680.seas.harvard.edu/slides/1_intro.pdf#page=40)

## 1.3 回答正确以后，还要衡量什么？

对照[浏览器实测记录](../../coursework/assignments/01-mads-lens/results/browser.json)，两轮都答出 ORCHID-47，首次读取与追问的用时相差多少？

![同一编号，两种获取路径](assets/fig-01-1.png)

**图 1.4　同一编号，两种获取路径。** ORCHID 会话的追问少用 2.4 秒；提示、推理与调度也变了，差值不能直接算作读取耗时。

**再看一次失败。** 我们给本地模型服务传入了错误的练习凭据。[失败记录](../../coursework/assignments/01-mads-lens/results/cli-failure.jsonl)的最后几行同时出现了 `subtype: "success"`、`is_error: true` 和 HTTP 401。要是界面只读取第一个字段，就会把失败标成成功。检查错误标记和结果正文，才能看到这一轮在鉴权处就已经终止。

**你会在哪里加一只秒表？** 假如最想知道的是“读文件慢不慢”，就记下运行框架开始执行 Read 和收到对应结果的时刻，两者相减。想知道“用户等了多久”，则从提交到这一轮结束计时。只测 GPU 推理会漏掉工具和等待时间；只量整轮又很难找出最慢的一步。先给指标起一个不会误解的名字，再定起止点。

**让时间和错误出现在正确的位置。** 在同一个 `work.py` 中替换 `outcome`，保留前两节的两个函数。它返回“整轮状态、整轮毫秒数”。工具是否成功，仍由各自的回执决定。

```python
def outcome(events):
    runtime_error = any(event.get("type") == "lens_error" for event in events)
    for event in reversed(events):
        if event.get("type") == "result" and not event.get("parent_tool_use_id"):
            failed = runtime_error or event.get("is_error") or event.get("subtype", "").startswith("error")
            return ("失败" if failed else "完成"), event.get("duration_ms")
    return ("失败" if runtime_error else "节选 · 整轮状态未知"), None
```

先运行 `python3 observe.py` 并刷新。JADE 两轮应分别显示 **96.189 秒、1.525 秒**，第一轮还包含本地接口重试。图 1.1 中的 5.1 秒和 2.7 秒来自另一段 ORCHID 会话，两份记录各有自己的计时。

接着运行 `python3 observe.py --case failure`，刷新同一个页面。应当只剩一轮，状态为**失败**，整轮 **0.055 秒**，正文包含 `401 Invalid API Key`。如果仍显示完成，打开这份 JSONL 的 result 行，对照 `subtype` 与 `is_error`。如果两轮旧回复仍在，确认终端刚写入的路径与浏览器打开的 report.html 相同。

**动手**　在状态卡上加一栏“整轮状态”。只有 result 事件的 is_error 能在这组输入里决定完成或失败；没有这行时填“未知”。

> 课程出处　[中文课件 · 第 41 页](../../doc/slides/1_intro.html#page=41) · [原课导论 PDF 第 41–43 页](https://cs2680.seas.harvard.edu/slides/1_intro.pdf#page=41)

## 1.4 动手还原一次运行

**给一次修复写验收意见。** 有人看完一条运行记录，汇报说：“智能体开始时读错了文件，后来修好了程序，并且自己跑过了测试。”这句话里有三个可以独立核实的判断。先打开[这次修复的匿名轨迹节选](../../coursework/assignments/01-mads-lens/results/latency-excerpt.jsonl)，遮住下方的核对段落。目标是为每个判断找到证据，或者写下还缺什么。

**这一次不改代码，换输入验收自己的程序。** 在刚才的终端运行 `python3 observe.py --case repair`，刷新观察台。先保留自己的判断，再展开下方证据。你应当看到八张工具卡；文件只节选了工具事件，所以整轮状态未知，时间留空。若显示“整轮完成”，请回查你在没有 result 时返回了什么。

1. 找出最早失败的 Read。比较那次请求和后来成功请求的文件路径。第一次失败能说明源码不存在吗？
2. 找到 Edit 和 Bash 的结果。只看这两条，你愿意在验收意见上写“文件已修改”还是“测试已通过”？写出两条结论各自需要的证据。
3. 运行 `python3 observe.py --case repair --with-tests`，刷新后页面末尾会多出“独立终端的测试记录”。这是附加的另一份文件。打开[独立测试输出](../../coursework/assignments/01-mads-lens/results/latency-tests.json)。计算输入 `[2, 4, 16, 8]` 的中位数，再看是哪项测试从红变绿。现在用一句话修订开头的汇报，交代谁完成了验证。

**完成后核对。** 前两个 Read 收到权限错误，改到练习目录后读取成功。节选里先后发出了三次 Read，结果再陆续返回。按相邻两行配对就会认错文件。`call-6` 的 Edit 已执行；`call-7` 的 Bash 因需要批准而未完成。独立终端的测试显示原先偶数样本算成 8，修改后得到 6，四项测试全部通过。可以据此写下：“智能体修改了文件，独立终端验证了修复。”只拿到会话节选时，最后半句仍待核实。

**带走自己的作品。** 程序也接受其他同格式的 JSONL。在同一目录试 `python3 observe.py --log ../../../coursework/assignments/01-mads-lens/results/nested-live-turn2.jsonl`，应只有一轮追问，没有工具卡。换成你自己的文件时，用引号括住路径；每个文件代表一轮。生成的 `report.html` 内含样式和所选记录，可以复制到别处继续阅读。若要对照实现，可另存参考输出：`python3 observe.py --reference --case repair --output reference-report.html`。

**接入原作业。** 试着给 Mads-Lens 的调用树标记“读取失败”“修改完成”“执行待批准”。可对照[作业原题](https://cs2680.seas.harvard.edu/assignments/assignment1)和[实录的 0:25–0:59](../../coursework/assignments/01-mads-lens/results/lesson-full.mp4)。本章采用 3090 本地模型，原课使用校内 Claude Code 登录环境。

**动手**　用截断在工具请求后的样本核对你的状态卡。即使已经看到一次工具调用，仍应得到 [1, "未知"]。把这个反例写在观察台截图旁。在根目录运行 `python3 book/practice/run.py check 01` 核对本章样本。

> 课程出处　[中文课件 · 第 43 页](../../doc/slides/1_intro.html#page=43) · [原课导论 PDF 第 43–44 页](https://cs2680.seas.harvard.edu/slides/1_intro.pdf#page=43)

## 1.5 怎样证明回答真的依赖文件？

把编号从 17 改成 42，再问同一个问题。若沿用旧会话，系统可能直接复述上次的答案；若同时更换提示，又无法判断究竟哪一项改变了回答。先看同一会话的追问为什么不能解决这个问题。下面两幅图使用构造的对照。

![同一会话的追问](assets/focus-01-5.png)

**图 1.5　同一会话的追问。** 第二次回答即使正确，也没有第二次读取的直接证据。观察请求和回执要使用同一个编号。

正式实验时，每轮新建会话，保持问题和工具定义相同，只改文件内容。再加一组负对照。让工具明确返回“无权读取”，仍然要求系统报告编号。可靠的实现应该说明缺少证据。如果它总答 17，在第一组恰好会被判对。

![用干预区分两种策略](assets/focus-01-6.png)

**图 1.6　用干预区分两种策略。** 中列固定回答，右列随回执变化。橙色标记依据不足的回答。

再试一次，把文件改回 17，却只给工具一份旧副本 42。若系统答 42，说明它可能忠实使用了回执，却读到了错误版本。把文件版本号与回执一起记下，才能把读取错误和推理错误分开。

**本章小结**　外部信息要能追溯到本轮可见的回执。

**基础自查**　找出请求编号和回执编号。

### 章末练习　进阶 · 哪一轮需要重新读文件？

假设第一轮读到编号 A，随后有人把文件改成 B。第二轮问“你刚才读到什么”，第三轮问“磁盘上现在是什么”。给两轮分别写一个答案，并说出你要在记录里查什么。

**参考解答**　第二轮可根据同一会话回答 A。第三轮要有修改后的一次新观察才能回答 B。先核对读取路径和返回值，再核对它发生在修改之后；仅有一次较早的 Read 不够。

**挑战**　仅撤销读取权限，说明还可以回答哪些问题。
