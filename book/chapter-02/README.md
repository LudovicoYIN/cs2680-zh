# 第 2 章　从终端读懂 Claude Code 的工作循环

原课 9 月 9 日 · [课件与阅读](../guide/README.md#lesson-02) · [项目 1](../guide/README.md#project-1)

同一终端可以交错处理多个会话。用会话标识恢复轮次，用调用编号配对请求与结果。随书记录可离线回放，接入模型见[实验环境](../../coursework/assignments/01-mads-lens/README.md)。

**练习**　`python3 book/practice/run.py start 02`

## 2.1 模型第一眼能看到什么？

打开一个有百个文件的目录，问“项目里如何计算中位数”。模型收到任务说明、已有上下文和工具定义；文件内容要经过读取才能进入这次推理。先把你期望看到的第一条动作写下来。知道文件名时可直接读取；只知道函数名时，搜索能先把候选路径缩小。

**写一个能从失败中继续的循环。** 下面用一个字典模拟练习目录。决策函数只看历史回执，执行函数才接触文件。这里用写好的规则代替模型选择动作，便于把每一步单独停下来检查。

![失败如何改变下一步](assets/fig-02-1.png)

**图 2.1　失败如何改变下一步。** 教学代码把两次读取计入同一个预算；当上限为 1 时，循环在第二个请求执行前停止。

```python
def choose(history):
    if not history:
        return "Read", "report.py"
    last = history[-1]
    if last["ok"]:
        return "Answer", last["text"]
    return "Read", "lab/report.py"

def run(files, budget=2):
    history = []
    while True:
        action, value = choose(history)
        if action == "Answer":
            return value, history
        if len(history) >= budget:
            return "读取预算已用完", history
        history.append({"path": value, "ok": value in files, "text": files.get(value)})

answer, log = run({"lab/report.py": "中位数在第 8 行"})
print(answer, [row["ok"] for row in log])
assert run({})[0] == "读取预算已用完"
```

输出为 `中位数在第 8 行 [False, True]`。第一次错误改变了第二次动作。把文件移到 `report.py`，日志应只剩一次成功；把预算改为 1，仍用原目录，循环会在第二次读取前停下。最后试一个空文件。判断成功用的是路径是否存在，空字符串也能成为合法回执。

看[真实修复记录](../../coursework/assignments/01-mads-lens/results/latency-excerpt.jsonl)的开头。前两次读取用了错误目录，工具返回权限错误。后来对练习目录下源码和测试的读取成功了。试着只保留模型发出的请求：你知道它打算读什么，却失去了判断“它实际上读到了什么”的依据。画观察台时，一条请求要预留一格给稍后返回的结果。

**延伸阅读**　[Datawhale《Hello-Agents》第 9.2.2 节](https://github.com/datawhalechina/hello-agents/blob/c52b39dc875ca67b973dfbb3ffa8b9b675654e77/docs/chapter9/第九章%20上下文工程.md#922-上下文检索与智能体式搜索)讨论智能体怎样在运行中查找资料。对照首轮记录，指出文件路径和文件内容分别在什么时候进入上下文。

> 课程出处　[中文课件 · 第 6 页](../../doc/slides/2_agent_use_1.html#page=6) · [原课 PDF 第 6–10 页](https://cs2680.seas.harvard.edu/slides/2_agent_use_1.pdf#page=6)

## 2.2 把终端输出变成一轮可恢复的对话

JSONL 是一种逐行保存事件的文本格式，一行就是一个完整的 JSON 对象。先分清三类事件：模型请求工具、工具返回结果、整轮结束。若手边只有阅读包，可以直接从本节的两份 JSONL 开始。想亲自录一轮，在练习目录新建 README.md，写入任意新编号。有课程登录环境时运行下面的命令，将输出写入文件。无账号时用[首轮](../../coursework/assignments/01-mads-lens/results/nested-live-turn1.jsonl)与[追问记录](../../coursework/assignments/01-mads-lens/results/nested-live-turn2.jsonl)代替现场生成，先看最后一行。

**在两轮之间插入另一个用户的请求。** 用三条教学记录模拟两个终端交替工作。甲的追问没有调用工具，这一轮也得留在时间线上。

![三个轮次按会话分组](assets/fig-02-2.png)

**图 2.2　三个轮次按会话分组。** 计数为零的追问仍占一轮；删去它会漏掉甲的第二次交互。

```python
turns = [("甲", 2), ("乙", 1), ("甲", 0)]
sessions = {}
for session, count in turns:
    sessions.setdefault(session, []).append(count)
print(sessions)
```

```bash
claude -p '读取 README.md，只回答其中的编号。' --output-format stream-json --verbose > first.jsonl
```

逐行观察：工具请求到达时界面进入“执行中”；匹配的结果到达时更新该工具；最终 result 到达时结束整轮。保留 result 中的 session_id，在同一练习目录用 `claude -p --resume 会话ID '刚才的编号是什么？'` 追问。首轮如果失败，先检查错误字段再继续。验收方法是把两次回答与文件对照，再检查第二轮是否重新读取。第二轮要记录工具事件时，同样加上前述输出参数。

**没有模型服务时，也能先写一个事件消费者。** 打开两份本地记录，先观察它们各有几个 result，再看工具请求数。以下 Python 片段从仓库根目录执行。

```python
import json
from pathlib import Path

folder = Path("coursework/assignments/01-mads-lens/results")
for file in sorted(folder.glob("nested-live-turn*.jsonl")):
    events = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
    calls = [block["name"] for e in events
             for block in e.get("message", {}).get("content", [])
             if block["type"] == "tool_use"]
    print(file.name, calls, events[-1]["session_id"])
```

第一轮的工具列表应为 Agent、Read，第二轮为空，两行的会话标识相同。试删掉对工具类型的判断：文本块没有 name 字段，读取时会报错。这个小故障解释了为什么网页需要按事件类型渲染。

继续使用第一章的观察台时，把新录制的首轮、追问各存为一个 JSONL，然后在 workshop 目录运行 `python3 observe.py --log "首轮文件的路径" "追问文件的路径"`。页面应按传入顺序展示两轮。若只有普通文本回复，请核对 CLI 输出格式是否保留了事件。

**卡住时**　若结果只剩最后一轮，依次写下处理甲第一轮、乙第一轮、甲第二轮后的字典。比较第一步和第三步，找到原列表被新值覆盖的位置。工具数为 0 的那一轮也需要保留。

> 课程出处　[中文课件 · 第 9 页](../../doc/slides/2_agent_use_1.html#page=9) · [原课 PDF 第 9–13 页](https://cs2680.seas.harvard.edu/slides/2_agent_use_1.pdf#page=9)

## 2.3 什么值得在下一次启动时保留？

想象你明天又要回到仓库。“项目测试命令是 python3 -m unittest”可能值得写进项目说明；“第 3 次尝试失败在第 17 行”最好与那份候选版本一起保存。前者随项目生效，后者离开相应提交很快会误导读者。恢复同一会话和向新会话注入项目规则，是两条不同的信息路径。

动手把三条信息分类：团队约定、上次 Read 的整段输出、这个任务尚未验证的猜想。给每条写下保存位置与何时清理。可行答案是项目规则、会话记录、任务笔记；最后一条要标记为猜想。随后读课件的压缩示意，指出哪项证据需要保留原文，哪项可以摘要。

试着把“编号是 A”写进项目说明，然后设想第二天磁盘上已换成 B。下次会话一开始就读到 A，错误比丢掉这条记忆更难察觉。项目说明更适合留“编号从哪份文件读取”，让值随任务重新取得。

> 课程出处　[中文课件 · 第 15 页](../../doc/slides/2_agent_use_1.html#page=15) · [原课 PDF 第 15–26 页](https://cs2680.seas.harvard.edu/slides/2_agent_use_1.pdf#page=15)

## 2.4 给观察台选择扩展点

读一次文件已有内置工具可用。若要让每次执行后的耗时都落入日志，应该由框架在相应生命周期事件上记录；若要让模型按一套固定方法写验收报告，可以把步骤整理成可复用技能；若数据在另一个服务里，需要一层能查询它的工具接口。课件用 hooks、skills 和 MCP 展示了这几种位置。

在纸上为“新会话里回放上一轮记录”设计数据流。最小方案是先存事件流，再让浏览器逐行读取；无需为了展示旧数据重新请求模型。最后用作业 1 的同一份记录刷新页面两次，两次都应能把同一个工具结果挂回同一次请求。

给三个需求选入口：读当前文件要有能访问文件的工具；每次调用结束都计时要注册运行框架的事件回调，也叫 hook；按照团队约定写复盘可把步骤整理成可调用的技能。若把计时只写进提示，模型忘了照办就会漏一笔，这正是回调值得单独实现的理由。

**动手**　将分组表当作观察台的会话选择器数据源。选择甲时要看到甲的两轮，选择乙时只看到乙；在学习笔记里写明这里保存了哪些信息。在根目录运行 `python3 book/practice/run.py check 02` 核对本章样本。

> 课程出处　[中文课件 · 第 28 页](../../doc/slides/2_agent_use_1.html#page=28) · [原课 PDF 第 28–40 页](https://cs2680.seas.harvard.edu/slides/2_agent_use_1.pdf#page=28)

## 2.5 终端断线后，哪一步可以重放？

设一轮任务先读源码，再写入修改。终端只收到了写入请求，随即断线。日志中缺失回执可以对应两个世界：工具从未收到请求，或者已经改完文件，回执在返程丢失。即使最后一行完全一样，恢复动作也可能不同。

![确认消息与实际提交分离](assets/focus-02-3.png)

**图 2.3　确认消息与实际提交分离。** 虚线表示丢失。恢复时先查 w7 对应的结果，避免把同一段代码追加两次。

可以把待执行操作先写到日志。恢复时用「会话号、调用号」查找持久化结果；若查不到，还要核对工作区版本。只有操作记录和修改能一起提交时，空记录才足以证明没有执行。

![恢复决策需要两类证据](assets/focus-02-4.png)

**图 2.4　恢复决策需要两类证据。** 表中假定版本只能递增，第二行另有执行器的未提交证明。

把一次写入换成“只读查询”，重试通常不会产生重复修改，却可能读到更新的内容。若目标是复现实验，还要固定读取的版本。

**本章小结**　断线恢复需要区分未执行和确认丢失。

**基础自查**　指出最后一次已确认的副作用。

### 章末练习　进阶 · 断线后还缺哪条消息？

一份日志只保留了工具请求和最后的模型回复，中间断线了。写下观察台现在可以恢复的两种信息，以及要补取的那种信息。

**参考解答**　可以恢复“模型打算调用什么”和“最终回复说了什么”。要证明工具执行成功，还需要同一次调用的结果事件及状态。仅靠重新打开旧会话无法推断中间发生了什么。

**挑战**　构造一份相同的本地日志，对应两种不同的远端状态。
