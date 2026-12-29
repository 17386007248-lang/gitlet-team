# C · 两次提交的文件差异（20% ÷ 3）

**分支** `feat/diff` · **PR 标题** `[C] diff` · [先读协作说明](../CONTRIBUTING.md)

只新增：`extras/diff.py`、`tests/test_diff.py`、`doc/diff.md`。每项任务的工作量约定为一个只读 CLI、至少六个独立测试方法（覆盖下述全部情形）和一页能独立讲清的说明。无需修改注册表或等其他人合并。

### 可观察行为

- 用法 `python gitlet.py diff OLD NEW`，只接受两个提交 ID 或唯一前缀。依次用 `repo.resolve` 解析，保留其异常。先成功取得两个快照再输出，不能读工作区、暂存区或 blob 内容。
- 按 Python 文件名升序遍历键的并集。仅 NEW 有输出 `A 文件名`，仅 OLD 有输出 `D 文件名`，都有但 blob ID 不同输出 `M 文件名`；内容相同忽略。重命名按删和增两条处理，不猜测相似度。每行一个空格分隔，保留文件名内部空格。不输出表头。
- 最后一行固定 `A=新增数 M=修改数 D=删除数`，三个计数为十进制整数；完全相同仅打印 `A=0 M=0 D=0`。最后一个换行，无空行。说明集合和排序的复杂度，区分前缀解析与快照比较成本。

### 手算例

OLD 有 a.txt=old、gone.txt=g、keep.txt=k；NEW 有 a.txt=new、b.txt=b、keep.txt=k。修改工作目录中的 keep.txt 但不提交，不应改变结果。

```text
M a.txt
A b.txt
D gone.txt
A=1 M=1 D=1
```

验收：同一提交；空到非空与反向；增改删混合及排序；二进制内容和带空格文件名；工作区和暂存区干扰；合法唯一前缀；不存在、歧义前缀及错误参数数目。失败时不能打印部分结果。另检查成功及失败只读。

### 复制给你的 AI

先 Fork、克隆并打开本地工程，切到自己的分支。将下框整段复制：

```text
我是 Gitlet 四人组的 C，只负责 diff（两次提交的文件差异）。请直接在我的本地 Fork 实现，不只给方案。
1. 读 CONTRIBUTING.md、tasks/C-diff.md、core/commands.py、core/repo.py 和 tests/cli.py。
   用 git status 和 git remote -v 核对目录；只能在我自己的 Fork 的 feat/diff 分支上工作。
   若有无关未提交修改，先告诉我，不要覆盖。先跑 python -m unittest discover -v 看基线。
2. 严格按任务书实现 extras/diff.py 中的 run(repo, args)，只读、无第三方依赖。
   新增 tests/test_diff.py，继承 tests.cli.CLI，通过真实 CLI 验证输出全文、顺序、
   返回码、异常和成功/失败前后 self.image() 完全相等。覆盖全部验收情形，不得改已有测试。
3. 跑 python -m unittest tests.test_diff -v 和 python -m unittest discover -v。
   如果失败，只修本人模块或新增测试；发现核心问题请记录复现步骤并停止推送。
   将算法、复杂度、例子、演示和实测结果写入 doc/diff.md，给我一道答辩自测题。
4. 只允许这三个文件。列出 git diff 与真实测试摘要，请我核查代码和讲解。
   我确认后，仅提交这三个文件并 git push -u origin feat/diff。禁止强推、推主仓库或合并。
   依据 PR 模板向 felix1919810/gitlet-team:main 提交标题为 [C] diff 的 PR，
   写 Closes #对应编号。没有登录或不能建 PR 时给出手工操作，别索要令牌或编造链接。
   最后给我真实 PR 链接、提交 ID 和测试结果，便于发给组长审核。
```
