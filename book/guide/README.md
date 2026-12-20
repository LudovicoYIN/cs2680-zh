# 课程地图

第一次来，从[第一章](../chapter-01/README.md)追踪一次文件读取。想先试一试，打开[三道自测题](../tryout/README.md)。已在跟课的读者可以按日期查资料，或从五个项目里选一份记录复核。想动手搭系统，进入[从零实现的五个实验](../README.md#section-2)。读到不易理解的地方，欢迎[提出问题](https://github.com/LudovicoYIN/cs2680-zh/issues/new/choose)或[参与共建](https://github.com/LudovicoYIN/cs2680-zh/blob/main/CONTRIBUTING.md)。带 ↗ 的链接需要联网。

[21 天学习计划](../study/README.md) · [综合项目](../chapter-24/README.md#section-5) · [张量与概率](../chapter-12/README.md#section-5) · [GPU 与 CUDA](../chapter-13/README.md#section-5) · [术语索引](../atlas/README.md)

## 智能体的设计与评估

| 日期 | 教材与练习 | 课件与阅读 |
| --- | --- | --- |
| <a id="lesson-01"></a>09-02 | [01 · 从一次模型回答，到一个智能体系统](../chapter-01/README.md) · 从工具回执看出哪一轮真正读了文件 · [项目 1](#project-1) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/1_intro.pdf) |
| <a id="lesson-02"></a>09-09 | [02 · 从终端读懂 Claude Code 的工作循环](../chapter-02/README.md) · 把同一会话的两次请求连起来 · [项目 1](#project-1) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/2_agent_use_1.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/sep-09) |
| <a id="lesson-03"></a>09-14 | [03 · 多个智能体怎样分工](../chapter-03/README.md) · 沿父子调用树追到一次真实读取 · [项目 1](#project-1) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/3_agent_use_2.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/sep-14) |
| <a id="lesson-04"></a>09-16 | [04 · 给编码智能体设计工具和上下文](../chapter-04/README.md) · 给长日志做摘要，保留定位错误所需的输入 · [项目 1](#project-1) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/4_agent_design_1.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/sep-16) |
| <a id="lesson-05"></a>09-21 | [05 · 分享课实践：怎样演示一个可信的观察台](../chapter-05/README.md) · 在演示中同时展示成功、失败和仍在运行的任务 · [项目 1](#project-1) | [原课安排](https://cs2680.seas.harvard.edu/#schedule) |
| <a id="lesson-06"></a>09-23 | [06 · 为多个智能体设计协作结构](../chapter-06/README.md) · 为补丁和评分回执设计可重试的交接 · [项目 3](#project-3) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/5_agent_design_2.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/sep-23) |
| <a id="lesson-07"></a>09-28 | [07 · 哪些信息值得记住，过期后怎么办？](../chapter-07/README.md) · 用两个项目检查一条记忆是否串用 · [项目 1](#project-1) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/6_agent_design_3.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/sep-28) |
| <a id="lesson-08"></a>09-30 | [08 · 给智能体打分：先定义怎样才算修好](../chapter-08/README.md) · 区分测试通过、题目要求和最终得分 · [项目 2](#project-2) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/7_agent_design_4.pdf) · [专题笔记](https://cs2680.seas.harvard.edu/notes/agent-evaluation) |
| <a id="lesson-09"></a>10-05 | [09 · 客座课实践：把企业需求变成验收案例](../chapter-09/README.md) · 把一句“更新资料”写成可核对的变更预览 | [原课安排](https://cs2680.seas.harvard.edu/#schedule) |
| <a id="lesson-10"></a>10-07 | [10 · 用任务账本定位成本和延迟](../chapter-10/README.md) · 算出每个请求的平均输入量和每道成功题的用时 · [项目 4](#project-4) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/8_agent_design_5.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/oct-07) · [专题笔记](https://cs2680.seas.harvard.edu/notes/cost-effective-agents) |
| <a id="lesson-11"></a>10-14 | [11 · 把安全与改进写进运行框架](../chapter-11/README.md) · 区分工具的权限、执行回执与整轮状态 | [阅读](https://cs2680.seas.harvard.edu/readings/oct-14) |

## 模型推理与系统集成

| 日期 | 教材与练习 | 课件与阅读 |
| --- | --- | --- |
| <a id="lesson-12"></a>10-19 | [12 · 一句提示怎样变成第一个词元？](../chapter-12/README.md) · 在请求时间线上区分首词元等待和后续生成 · [项目 4](#project-4) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/9_llm_serving_basics_1.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/oct-19) · [专题笔记](https://cs2680.seas.harvard.edu/notes/transformers) |
| <a id="lesson-13"></a>10-21 | [13 · 读懂 GPU 的算力、带宽和显存](../chapter-13/README.md) · 用带宽和算力算出性能上界 · [项目 4](#project-4) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/10_llm_serving_basics_2a.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/oct-21) |
| <a id="lesson-14"></a>10-26 | [14 · 分享课实践：智能体在哪里白白消耗了轮数？](../chapter-14/README.md) · 从几十轮读取里找出第一次成功编辑 · [项目 3](#project-3) | [加密课件](https://cs2680.seas.harvard.edu/slides/assignment3_sharing_protected.pdf) |
| <a id="lesson-15"></a>10-28 | [15 · 反馈课实践：失败的分数能告诉我们多少？](../chapter-15/README.md) · 用补丁指纹和分数一起验证回退 · [项目 3](#project-3) | [加密课件](https://cs2680.seas.harvard.edu/slides/assignment3_feedback_protected.pdf) |
| <a id="lesson-16"></a>11-02 | [16 · GPU 编程与课程反馈：计时点放对了吗？](../chapter-16/README.md) · 找准异步计算的结束时刻再停止计时 | [作业反馈](https://cs2680.seas.harvard.edu/slides/feedback_assignment.pdf) · [GPU 编程](https://cs2680.seas.harvard.edu/slides/10_llm_serving_basics_2b.pdf) |
| <a id="lesson-17"></a>11-04 | [17 · 批处理、分页与并行：让许多请求共享设备](../chapter-17/README.md) · 手排一张批处理表，判断新请求何时能补位 · [项目 4](#project-4) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/11_llm_serving_basics_3.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/nov-04) |
| <a id="lesson-18"></a>11-09 | [18 · 客座课实践：基础设施怎样改变实验速度？](../chapter-18/README.md) · 用同一份候选区分环境故障和断言失败 · [项目 5](#project-5) | [原课安排](https://cs2680.seas.harvard.edu/#schedule) |
| <a id="lesson-19"></a>11-11 | [19 · 推测解码：猜对多少，才值得多跑一个模型？](../chapter-19/README.md) · 把草稿验证的开销摊到每个有效输出词元 · [项目 4](#project-4) | [原课 PDF](https://cs2680.seas.harvard.edu/slides/12_llm_serving_spec_decoding.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/nov-11) |
| <a id="lesson-20"></a>11-16 | [20 · KV 缓存与模型架构：为每个位置算一笔账](../chapter-20/README.md) · 估算一条长会话的 KV 缓存要占多少显存 · [项目 4](#project-4) | [阅读](https://cs2680.seas.harvard.edu/readings/nov-16) |
| <a id="lesson-21"></a>11-18 | [21 · 分享课实践：怎样展示一台推理引擎？](../chapter-21/README.md) · 用同批四个请求重算单槽、双槽的吞吐 · [项目 4](#project-4) | [加密课件](https://cs2680.seas.harvard.edu/slides/assignment4_sharing_protected.pdf) |
| <a id="lesson-22"></a>11-30 | [22 · 模型量化：什么东西真的变小了？](../chapter-22/README.md) · 比较量化误差、权重文件大小和运行显存 | [量化 PDF](https://cs2680.seas.harvard.edu/slides/13_llm_serving_quantization.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/nov-30) |
| <a id="lesson-23"></a>12-02 | [23 · 为智能体提供服务：请求投到哪里，状态留在哪里？](../chapter-23/README.md) · 看前缀缓存和工具等待怎样改变任务调度 · [项目 4](#project-4) | [服务 PDF](https://cs2680.seas.harvard.edu/slides/14_agent_serving.pdf) · [阅读](https://cs2680.seas.harvard.edu/readings/dec-02) |
| <a id="lesson-24"></a>12-07 | [24 · 结业项目：让别人现场复验你的结论](../chapter-24/README.md) · 让同伴换一组输入，现场复验海报上的结论 · [项目 5](#project-5) | [展示要求](https://cs2680.seas.harvard.edu/project) |

## 五个项目如何串起来

先观察一次工具调用，再让智能体修改代码、评估改动，最后把推理服务接进完整任务。下列记录随书提供。完整工程和英文原题需联网打开。

<a id="project-1"></a>

### 项目 1 · Mads-Lens　观察一次委派

打开[随书记录](../../coursework/assignments/01-mads-lens/results/nested-live-turn1.jsonl)，配合[第 1 章](../chapter-01/README.md)复核。沿着第一轮的工具请求找到子智能体的读取回执。哪一行证明它真的打开了文件？用第 3 章的调用树标出主、子调用的编号。

[完整工程](https://github.com/LudovicoYIN/cs2680-zh/blob/5ce2f36d0ca8a06fbd43011575608a9bb1242c1d/coursework/assignments/01-mads-lens/README.md) · [英文原题](https://cs2680.seas.harvard.edu/assignments/assignment1)

<a id="project-2"></a>

### 项目 2 · Mads-Loop　判断补丁能否交付

打开[随书记录](../../coursework/assignments/02-mads-loop/results/ansible-tests.json)，配合[第 8 章](../chapter-08/README.md)复核。对比原版与候选的两组检查。即使目标全部通过，保留检查少过一项会怎样？把“修好问题”和“没有回归”分别写成一个条件。

[完整工程](https://github.com/LudovicoYIN/cs2680-zh/blob/5ce2f36d0ca8a06fbd43011575608a9bb1242c1d/coursework/assignments/02-mads-loop/README.md) · [英文原题](https://cs2680.seas.harvard.edu/assignments/assignment2)

<a id="project-3"></a>

### 项目 3 · Mads-Opt　决定何时回退

打开[随书记录](../../coursework/assignments/03-mads-opt/results/openlibrary-rollback-replay.json)，配合[第 15 章](../chapter-15/README.md)复核。比较每轮补丁和得分。回退后怎样证明程序确实恢复到了先前的版本？把分数和补丁指纹并排写进记录。

[完整工程](https://github.com/LudovicoYIN/cs2680-zh/blob/5ce2f36d0ca8a06fbd43011575608a9bb1242c1d/coursework/assignments/03-mads-opt/README.md) · [英文原题](https://cs2680.seas.harvard.edu/assignments/assignment3) · [原课作业课件](https://cs2680.seas.harvard.edu/slides/8_assignment3.pdf)

<a id="project-4"></a>

### 项目 4 · Mads-Serve　核算加速的代价

打开[随书记录](../../coursework/assignments/04-mads-serve/results/public-20-draft-comparison.json)，配合[第 19 章](../chapter-19/README.md)复核。同批二十题用时缩短，成功数却从 7 变成 5。找出哪些题新增通过、哪些题丢分。把整批用时与成功题数分别报告，再解释是否应当切换配置。

[完整工程](https://github.com/LudovicoYIN/cs2680-zh/blob/5ce2f36d0ca8a06fbd43011575608a9bb1242c1d/coursework/assignments/04-mads-serve/README.md) · [英文原题](https://cs2680.seas.harvard.edu/assignments/assignment4) · [原课作业课件](https://cs2680.seas.harvard.edu/slides/assignment4.pdf)

<a id="project-5"></a>

### 项目 5 · Mads-Stack　复验完整系统

打开[随书记录](../../coursework/assignments/05-mads-stack/results/paired-rounds-3090.json)，配合[第 24 章](../chapter-24/README.md)复核。检查两轮是否复用了模型进程。系统题与仓库题各自的分母是多少？写下复验所需的环境、输入和评分方式，交给同伴重算。

[完整工程](https://github.com/LudovicoYIN/cs2680-zh/blob/5ce2f36d0ca8a06fbd43011575608a9bb1242c1d/coursework/assignments/05-mads-stack/README.md) · [英文原题](https://cs2680.seas.harvard.edu/assignments/assignment5) · [原课作业课件](https://cs2680.seas.harvard.edu/slides/assignment5.pdf)
