# CS2680 现代 AI 系统中文实践教程

一次文件读取如何变成智能体的回答？为什么同一个服务换一组请求就慢下来？本书沿哈佛 CS2680 的课程顺序，从工具回执追踪到 GPU 执行，用单卡实验检验系统设计。

[课程地图与五个项目](guide/README.md) · [开始第一章](chapter-01/README.md) · [原课课表](https://cs2680.seas.harvard.edu/#schedule) · [离线阅读包](https://github.com/LudovicoYIN/cs2680-zh/releases/latest/download/CS2680-coursebook-offline.zip)

![从任务到硬件的四层观测](chapter-01/assets/fig-01-4.png)

**图 0.1　从任务到硬件的四层观测。** 框内数字指向对应章节；沿同一请求向下追踪，才能区分工具等待、推理耗时与设备瓶颈。

| 研究问题 | 实验入口 | 可复核的证据 |
| --- | --- | --- |
| 智能体重新读过文件吗？ | [第 1.2 节](chapter-01/README.md#section-2) | 工具请求、文件回执与委派编号 |
| 用户等在哪一步？ | [第 12.1 节](chapter-12/README.md#section-1) | 发出、首段可见、结束三个时刻 |
| 多开一个槽就能提速吗？ | [第 21.2 节](chapter-21/README.md#section-2) | 固定请求后改变客户端数与槽数 |

[参与共建](https://github.com/LudovicoYIN/cs2680-zh/blob/main/CONTRIBUTING.md) · [21 天组队学习](study/README.md) · [Mini AI System 综合项目](chapter-24/README.md#section-5) · [术语和论文索引](atlas/README.md)

## 如何复现实验

离线包解压后打开根目录的 `index.html`。随书回放和练习只需浏览器与 Python 3.8 以上版本。重跑模型时参见 [3090 实验环境](https://github.com/LudovicoYIN/cs2680-zh/blob/3d66c870b443b8b91248cb24e569b0eda145a294/coursework/3090-lab.md)。课件、原始记录与 Datawhale 延伸阅读列在相关小节，网页中 ↗ 表示联网链接。

在同时包含 `book/` 和 `coursework/` 的目录打开终端。独立代码段可保存为 `practice.py` 后运行。下例用第 3 章练习调用树，其他章节替换两位章号即可。Windows 可用 `py -3` 代替 `python3`。

```sh
python3 book/practice/run.py start 03
# 编辑 my-course/ch03.py，在 ch03.md 记录依据
python3 book/practice/run.py check 03
python3 book/practice/run.py report
```

重复运行 start 会保留已有解法。将 `check 03` 换为 `hint 03` 查看提示，换为 `example 03` 查看参考实现。作品集位于 `my-course/作品集.md`。完成三组实验后，可用[独立自测题](tryout/README.md)检验推理。

<a id="section-2"></a>

## 从零实现的五个实验

这条路线是本书补充的教学实验。用 Python 3.8 及以上版本，标准库即可。前两项组成编码智能体与评测器，后三项组成小型推理服务。可以从实验 1 或 3 开始。原课程的五个项目保留在后面的课程地图里。

| 入口 | 亲手实现 | 验收依据 |
| --- | --- | --- |
| [1 · 第 4 章](chapter-04/README.md#section-4) | 从工具回执决定下一步 | 修复中位数，已正确时不改写 |
| [2 · 第 8 章](chapter-08/README.md#section-4) | 编写独立评分器 | 区分回归通过和任务交付 |
| [3 · 第 12 章](chapter-12/README.md#section-4) | 实现单头因果注意力 | 修改未来输入不影响过去分布 |
| [4 · 第 19 章](chapter-19/README.md#section-4) | 追加 KV，验证草稿 | 逐步核对概率，再做万次抽样 |
| [5 · 第 24 章](chapter-24/README.md#section-4) | 接入 HTTP 服务并计算指标 | 保留原始计时，复算 P50、P95 与吞吐 |

### 从空白函数开始

在解压根目录运行第一条命令，打开 `my-course/studio/agent.py`，找到 TODO 后替换抛出异常的那一行。再运行第二条命令。想从推理开始，可以先改 tiny.py，再检查第 3 项。

```sh
python3 book/studio/lab.py start
python3 book/studio/lab.py check 1
```

重复运行 start 只会补齐缺少的文件。check 读取个人目录，省略序号会依次检查五项。遇到 NotImplementedError 时，沿报错栈找到尚未填写的函数。第二项需要第一项，第四项需要第三项，第五项需要第三、四项。

### 先看一份可工作的结果

```sh
python3 book/studio/lab.py demo
```

demo 运行随书参考实现，不读取个人答案。前四项会报告修复轨迹、评分逻辑、因果性和采样检验是否通过。第五项在本机临时端口收发 HTTP 请求，输出两行 JSON 计时数据，自动关闭服务。

### 从五个实现到十二个实验

[张量与矩阵](chapter-12/README.md#section-5)和[GPU 执行模型](chapter-13/README.md#section-5)可按需回看。执行 `python3 book/studio/mechanics.py` 可重算实验 6–12。最后用 `python3 book/studio/mini.py` 把工具、模型、HTTP 服务与评分器接起来。

### 交付一份什么样的报告？

保留一次失败、一次修复和一组只改变一个条件的对照。写下你预测哪项指标变化、测到了什么、哪些原因尚未排除。例如，缓存减少了输入投影行数，但计时仍含客户端和连接成本。把这一点写清楚，比只报一个加速比更有用。

## 第一篇　大语言模型与智能体

| 章 | 本章各节 |
| --- | --- |
| [01 · 从一次模型回答，到一个智能体系统](chapter-01/README.md) | 它怎么知道文件里的编号？；谁决定读文件，谁真正执行了读取？；回答正确以后，还要衡量什么？；动手还原一次运行 |
| [02 · 从终端读懂 Claude Code 的工作循环](chapter-02/README.md) | 模型第一眼能看到什么？；把终端输出变成一轮可恢复的对话；什么值得在下一次启动时保留？；给观察台选择扩展点 |
| [03 · 多个智能体怎样分工](chapter-03/README.md) | 先问哪些工作可以独立完成；从一条委派追到文件内容；子任务还是团队讨论？ |
| [04 · 给编码智能体设计工具和上下文](chapter-04/README.md) | 从错误现象找到读文件的位置；编辑工具怎样知道改对了位置？；上下文装不下整份日志时留什么？ |
| [05 · 分享课实践：怎样演示一个可信的观察台](chapter-05/README.md) | 从观众的问题倒排演示；把失败也放进演示；用三句话完成自己的分享 |
| [06 · 为多个智能体设计协作结构](chapter-06/README.md) | 先画任务依赖，再选架构；交接消息里要有哪几个字段？；等待、重试与任务结束 |
| [07 · 哪些信息值得记住，过期后怎么办？](chapter-07/README.md) | 给一条记忆加上适用范围；从“记住了”测到“用对了”；故障最早出现在哪一层？ |
| [08 · 给智能体打分：先定义怎样才算修好](chapter-08/README.md) | 把题面写成可检验的行为；选基准前先看评分单位；给评测器做一次反向检查 |
| [09 · 客座课实践：把企业需求变成验收案例](chapter-09/README.md) | 用户说“更新资料”，交付物是什么？；用业务风险解释评分权重；怎样从试运行走到有人接手？ |
| [10 · 用任务账本定位成本和延迟](chapter-10/README.md) | 钱花在哪些重复输入上？；哪一步真的在关键路径上？；两个更快的方案该选哪个？ |
| [11 · 把安全与改进写进运行框架](chapter-11/README.md) | 先画出数据和权限的边界；一个工具失败，整项任务怎样结束？；框架怎样学习，又怎样撤销一次坏改动？ |

## 第二篇　大语言模型与智能体系统

| 章 | 本章各节 |
| --- | --- |
| [12 · 一句提示怎样变成第一个词元？](chapter-12/README.md) | 给请求画时间线；为什么推理要留一份 KV？；权重、临时计算和请求状态分别属于谁？ |
| [13 · 读懂 GPU 的算力、带宽和显存](chapter-13/README.md) | 为什么要同时处理许多线程？；用 roofline 算一个速度上界；一张 3090 实际还有多少空间？ |
| [14 · 分享课实践：智能体在哪里白白消耗了轮数？](chapter-14/README.md) | 把无效循环从日志里挑出来；干预以后先看最近的可观察变化；给同学一张能复验的结果卡 |
| [15 · 反馈课实践：失败的分数能告诉我们多少？](chapter-15/README.md) | 先辨认报告中的分母；加了提示以后，名字该怎么写？；决定下一轮继续、回退还是停下 |
| [16 · GPU 编程与课程反馈：计时点放对了吗？](chapter-16/README.md) | 给异步操作找完成信号；为什么只量 Python 调用会低估耗时？；是算力不够，还是来回搬运太多？ |
| [17 · 批处理、分页与并行：让许多请求共享设备](chapter-17/README.md) | 分母是一个请求，还是整个批次？；画一张连续批处理的排班表；为什么 KV 要分块分配？；多张卡怎样分同一份工作？ |
| [18 · 客座课实践：基础设施怎样改变实验速度？](chapter-18/README.md) | 把“没通过”拆成几个阶段；怎样在不改变题目的情况下加快复验？；两次实验怎样证明用的是同一个系统？ |
| [19 · 推测解码：猜对多少，才值得多跑一个模型？](chapter-19/README.md) | 跟一串候选走到第一次分歧；从“猜中”走到保持采样分布；速度收益的账怎么算？ |
| [20 · KV 缓存与模型架构：为每个位置算一笔账](chapter-20/README.md) | 一条长会话要留多少键和值？；为什么查询头多，缓存仍可能小？；省容量的三种办法，各丢了什么？ |
| [21 · 分享课实践：怎样展示一台推理引擎？](chapter-21/README.md) | 先证明请求走到了哪台服务；给观众一组可以重新计算的数；留下可以被推翻的性能结论 |
| [22 · 模型量化：什么东西真的变小了？](chapter-22/README.md) | 用四个整数近似一排权重；文件大小与运行时显存差多少？；误差小，任务就一定做对了吗？；选权重、激活还是 KV 做低精度？ |
| [23 · 为智能体提供服务：请求投到哪里，状态留在哪里？](chapter-23/README.md) | 哪些输入能共用一段计算？；读懂一次缓存开关实验；先处理谁：最短队列还是最多共享？；从短请求排队，到整项任务调度；工具等待时，谁保留工作目录？ |
| [24 · 结业项目：让别人现场复验你的结论](chapter-24/README.md) | 海报标题能回答哪个问题？；做一场可以临时换输入的演示；读懂一份双轮成绩，再写自己的局限 |

对照官网最终安排，11 月 23 日为期末项目工作日；11 月 30 日、12 月 2 日、12 月 7 日分别对应本书第 22–24 章。早期离线课表保存于 12 月 1 日。客座课和加密分享课的各节明确标明原课主题及本书补充实验。

## 五个实践项目

| 项目 | 交付与验收 |
| --- | --- |
| [项目 1](guide/README.md#project-1) · [Mads-Lens](https://github.com/LudovicoYIN/cs2680-zh/blob/3d66c870b443b8b91248cb24e569b0eda145a294/coursework/assignments/01-mads-lens/README.md) | 搭建观察台，展示工具结果、真实父子调用与会话恢复。 |
| [项目 2](guide/README.md#project-2) · [Mads-Loop](https://github.com/LudovicoYIN/cs2680-zh/blob/3d66c870b443b8b91248cb24e569b0eda145a294/coursework/assignments/02-mads-loop/README.md) | 实现能修改仓库的循环，在干净的环境里检查补丁。 |
| [项目 3](guide/README.md#project-3) · [Mads-Opt](https://github.com/LudovicoYIN/cs2680-zh/blob/3d66c870b443b8b91248cb24e569b0eda145a294/coursework/assignments/03-mads-opt/README.md) · [原课作业课件](https://cs2680.seas.harvard.edu/slides/8_assignment3.pdf) | 根据工具记录改进运行框架，比较和回放各次候选。 |
| [项目 4](guide/README.md#project-4) · [Mads-Serve](https://github.com/LudovicoYIN/cs2680-zh/blob/3d66c870b443b8b91248cb24e569b0eda145a294/coursework/assignments/04-mads-serve/README.md) · [原课作业课件](https://cs2680.seas.harvard.edu/slides/assignment4.pdf) | 运行模型服务，用同一批任务同时衡量用时与通过数。 |
| [项目 5](guide/README.md#project-5) · [Mads-Stack](https://github.com/LudovicoYIN/cs2680-zh/blob/3d66c870b443b8b91248cb24e569b0eda145a294/coursework/assignments/05-mads-stack/README.md) · [原课作业课件](https://cs2680.seas.harvard.edu/slides/assignment5.pdf) | 保持同一模型进程与代码，连续完成系统题、仓库修复两轮。 |
