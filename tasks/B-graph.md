# B · 可达提交图（20% ÷ 3）

**分支** `feat/graph` · **PR 标题** `[B] graph` · [先读协作说明](../CONTRIBUTING.md)

只新增：`extras/graph.py`、`tests/test_graph.py`、`doc/graph.md`。每项任务的工作量约定为一个只读 CLI、至少六个独立测试方法（覆盖下述全部情形）和一页能独立讲清的说明。无需修改注册表或等其他人合并。

### 可观察行为

- 用法 `python gitlet.py graph`，不接受参数。从当前 HEAD 开始，沿 **全部父边** 做迭代 BFS，按父列表顺序入队。入队时去重，不跟随其他分支独有的提交。不能用只沿第一父亲的 log，也不能按时间排序。
- 每个提交一行，以一个空格分隔：`最短距离 短ID 父ID列表 分支标签 消息`。ID 取前 7 位，父列表用半角逗号连接，根用 `-`。指向该提交的分支按原名排序、当前分支前加星号，然后逗号连接，无标签写 `-`。消息中的回车和换行分别替换为字面量 `\r` 和 `\n`。末尾一个换行，无表头、无空行。
- 标签先建立 ID → 分支列表索引。说明 V 个可达提交、E 条边、B 个分支时的时间和额外空间，解释为什么第二父边不可省。

### 手算例

初始 R 上创建 side。master 提交文件 a 得 L，side 提交文件 b 得 T，回到 master 合并 side 得 M。以下字母代指各实际短 ID；测试必须用创建时拿到的真实前 7 位替换：

```text
0 M L,T *master Merged side into master.
1 L R - left
1 T R side right
2 R - - initial commit
```

验收：初始单节点；线性历史；同头多分支标签排序；分叉后排除他支独有节点；菱形合并第二父边和公共祖先去重；多行消息转义；多余参数拒绝。另检查成功及失败只读。

### 复制给你的 AI

先 Fork、克隆并打开本地工程，切到自己的分支。将下框整段复制：

```text
我是 Gitlet 四人组的 B，只负责 graph（可达提交图）。请直接在我的本地 Fork 实现，不只给方案。
1. 读 CONTRIBUTING.md、tasks/B-graph.md、core/commands.py、core/repo.py 和 tests/cli.py。
   用 git status 和 git remote -v 核对目录；只能在我自己的 Fork 的 feat/graph 分支上工作。
   若有无关未提交修改，先告诉我，不要覆盖。先跑 python -m unittest discover -v 看基线。
2. 严格按任务书实现 extras/graph.py 中的 run(repo, args)，只读、无第三方依赖。
   新增 tests/test_graph.py，继承 tests.cli.CLI，通过真实 CLI 验证输出全文、顺序、
   返回码、异常和成功/失败前后 self.image() 完全相等。覆盖全部验收情形，不得改已有测试。
3. 跑 python -m unittest tests.test_graph -v 和 python -m unittest discover -v。
   如果失败，只修本人模块或新增测试；发现核心问题请记录复现步骤并停止推送。
   将算法、复杂度、例子、演示和实测结果写入 doc/graph.md，给我一道答辩自测题。
4. 只允许这三个文件。列出 git diff 与真实测试摘要，请我核查代码和讲解。
   我确认后，仅提交这三个文件并 git push -u origin feat/graph。禁止强推、推主仓库或合并。
   依据 PR 模板向 felix1919810/gitlet-team:main 提交标题为 [B] graph 的 PR，
   写 Closes #对应编号。没有登录或不能建 PR 时给出手工操作，别索要令牌或编造链接。
   最后给我真实 PR 链接、提交 ID 和测试结果，便于发给组长审核。
```
