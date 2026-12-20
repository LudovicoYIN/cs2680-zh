# 维护教材与导出讲义

课程地图写在 `book/guide/README.md`，是仓库、合订本与两种阅读包共用的入口。表格每行依次写日期、章节与任务、讲义与阅读。保留 lesson-NN 和 project-N 锚点，第三列同时生成每章的「本讲资料」。调整课序时核对中文课表日期和资料页返回的章节。教材目录写在 `book/README.md`。每章的 `chapter-NN/README.md` 是正文，用一个一级标题命名章节，用二级标题分节。用一个读者能观察的问题引入概念，选一份随书记录、一段能运行的代码或一个可以手算的输入，把推理过程和预期结果写进正文。读者关掉课件后也应能完成练习。原课出处放在小节末尾，页码用 PDF 阅读器页序；幻灯片上印的页码有偏移时注明。教材自绘图或假设数据写清来源，真实结果链接到对应的本地记录。每章最后用三级标题「章末练习」安排一道换条件的题，下一段用粗体「参考解答」后接全角空格写核对思路。网页版将它渲染为可展开的答案，打印时显示全文。遇到 Datawhale 教材已讲过的概念，在相关小节用「延伸阅读」注明教材名、具体节号或小标题，直接链接原站对应的标题锚点，再用一句话把读者带回本节要解释的现象。外部原文、图和示例代码留在原站，本书用自己的案例讲解。

在仓库根目录执行 `node book/build.cjs`，会从 Markdown 重新生成根入口、课程地图、目录页和每章的 `index.html`。渲染器复用仓库已有的 markdown-it，样式在 `book/reader/reader.css`。一起提交修改后的 MD 和生成的 HTML。新增章节时，同时更新教材目录和对应的逐讲材料入口。

用浏览器打开 `book/index.html`，选「整本打印 / 存为 PDF」即可打开 `book/print.html`。这份合订本由同一条构建命令生成，包含目录、24 章和独立试读单。打开后选择「整本打印 / 存为 PDF」即可导出。只需一章时进入章节，再选「本页打印 / 存为 PDF」。选择 A4、100% 缩放，关闭浏览器附加的页眉页脚；页码来自教材的打印样式。发布前逐页看图、中文、表格与代码的分页，并从解压后的阅读包再运行一遍章末练习。

第一章观察台的 `work.py` 是读者起点，`reference.py` 保存按正文完成后的函数。在仓库根目录运行 `python3 book/chapter-01/workshop/observe.py --reference --output book/chapter-01/workshop/preview.html` 可更新成品预览。改动教材代码后，用新解压的包依次完成 1.1–1.4，再用第 12、17、23 章的代码扩展同一份 work.py。

24 章离线阅读包从仓库根目录用 `python3 book/package.py /路径/CS2680-coursebook-offline.zip` 生成。打包时会在临时目录用 Node.js 从该版本的 Markdown 重建网页。包内保留 Markdown、HTML、配图、正文引用的运行证据和中位数练习。读者解压后从根目录的 `index.html` 开始。从完整仓库构建时，包内随附中文幻灯片、阅读、笔记、题面与起始代码说明。公开版快照按下文规则改用原站链接。英文 PDF 通过哈佛官网链接查阅。中文 HTML 的 #page=N 按 PDF 物理页序定位。新增原课 PDF、Datawhale 延伸阅读和完整作业工程也可通过正文的线上链接查看。

新增的实现实验位于 `book/studio/`。用 `python3 book/studio/lab.py demo` 检查参考实现。保留 TODO 与 END 注释，初始化时两者之间的答案会被替换成留空的函数体。修改样本时同步更新第 24 章的图和数字。

逐章练习在 `book/practice/`。修改某章时，同步核对 `chapters.py` 的输入输出说明、`cases.py` 的记录来源和变式、`examples.py` 的参考解法，以及正文各小节的动手步骤。真实样本应读取包内原始记录。发布前用空目录解压阅读包，运行各章 start、check，再运行 report，核对变式和作品集；读者的解法、笔记与回执都保存在个人目录 `my-course/`。

运行 `python3 book/tests/test_practice.py` 可从临时离线包检查 24 章的参考解法、重复开始、过期结果和作品集。

每章的「卡住时」保留在最贴近问题的小节，给出一个能区分两种解释的具体动作。`hint NN` 和函数结果不符时的提示从这段 Markdown 读取。第 1、12、21 章的 `<!-- reading-experiment -->` 在 HTML 构建时嵌入归档实测数据，浏览器可直接打开。修改互动题时同步核对旁边的纸笔题，并在全新解压包检查正确、错误、换条件和打印四种情形。

已有 Playwright 和 Chromium 的维护环境可运行 `node book/tests/test_reading.cjs 解压目录` 断网走完三处互动练习及独立试读单；系统 Chrome 可用 `CHROME_BIN` 指定。学习者只需要浏览器。

第 3 章的函数会通过 `--tree` 接入观察台；第 5 章从同一份实录用 `--through` 定格证据。更新调用树预览时，将 `python3 book/practice/run.py example 03` 的输出保存到临时 Python 文件，再运行 `observe.py --reference --tree 临时文件.py --output book/chapter-01/workshop/tree.html`（从仓库根目录使用观察台脚本的完整路径）。

## 验收阅读包

在仓库根目录运行以下命令。使用同一次构建的 PDF，确保包内「全书 PDF」与单独提供的文件一致。不附 PDF 时省略 --pdf 和它后面的文件名，页面仍可打印。

~~~sh
node book/build.cjs
# 从 book/print.html 导出 CS2680-coursebook-zh.pdf
python3 book/package.py --pdf CS2680-coursebook-zh.pdf CS2680-coursebook-offline.zip
python3 -m zipfile -e CS2680-coursebook-offline.zip check-course
python3 book/tests/test_routes.py check-course
node book/tests/test_reading.cjs check-course
~~~

使用空目录解压。链接检查覆盖 HTML、图片、脚本、课件物理页码与合订本锚点。浏览器检查从根入口进入第 19 章、返回课程地图、打开项目和自测。在完整阅读包中还会经中文阅读和幻灯片返回章节。两种包都应通过检查。

## 公式、检索与实验

公式使用 Markdown 的 math 代码块。改动后用安装了 latex2mathml 3.81.1 的 Python 执行 `python3 book/equations.py` 并提交 reader/equations.json。浏览器原生排版 MathML，读者无需安装依赖。检索索引由 build.cjs 从章节、学习计划和术语页生成。矢量图用带 viewBox 的 SVG，图号按章连续。编写例子时注明假设、可变输入与失败条件。

## 从同一版本生成发行文件

在已提交的主线运行 `python3 book/distribute.py ../cs2680-dist`。输出目录应当不存在。构建机需 Python 3.9+、Node.js 20+、Playwright 与 Chromium，以及中文字体。若 Playwright 安装在源码目录之外，将 NODE_PATH 指到相应 node_modules。用系统 Chrome 时将 CHROME_BIN 设为其可执行文件路径。读者无需安装这些构建工具。

构建脚本从主线生成公开源码树 source，MAIN_REVISION 记录完整工程的提交。随后在该树导出整书，再以同一 PDF 生成离线包和站点，复核链接、目录、练习、Notebook、综合项目与包内文件。公开版保留中文教程和本项目的实验，原课资料用原站链接，完整工程固定到主线版本。从发行标签重建也使用同一命令，直接复用标签源码。若测试失败，修复后在新目录重建。

核对 PDF 封面、目录、公式、分页和移动端。发行标签指向 source 下的独立源码树。发布前将两份 CS2680 文件与 SHA256SUMS.txt 上传至草稿并核验；静态分支 gh-pages 仅发布 site 的内容。工作流用于独立复核和保留构建产物，不再覆盖已验证的 Release。不同平台的字体和 PDF 元数据可能导致重建哈希不同，以本次发行的校验文件为准。
