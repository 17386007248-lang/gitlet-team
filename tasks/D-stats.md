# D · 存储去重统计（20% ÷ 3）

**分支** `feat/stats` · **PR 标题** `[D] stats` · [先读协作说明](../CONTRIBUTING.md)

只新增：`extras/stats.py`、`tests/test_stats.py`、`doc/stats.md`。每项任务的工作量约定为一个只读 CLI、至少六个独立测试方法（覆盖下述全部情形）和一页能独立讲清的说明。无需修改注册表或等其他人合并。

### 可观察行为

- 用法 `python gitlet.py stats`，不接受参数。以所有现存分支头为起点迭代遍历所有父边。按提交 ID 去重，每个可达提交的快照统计一次。不要统计已失去分支可达性的孤立提交、暂存区或工作区。
- 输出固定五行，每行 `键=十进制非负整数`，顺序见样例。不打印表头和空行，末尾一个换行。commits 为可达提交数（含初始提交）；entries 为这些快照的文件项总数；blobs 为不同内容 ID 个数；logical_bytes 为每个文件项长度之和；unique_bytes 为每种内容只算一次的长度之和。不要把 trees、提交元数据或系统文件大小算进去。
- 使用 ID → 字节长度缓存，同一内容仅调用一次 `repo.blob`，用 bytes 长度，不能解码后算字符。先完成统计再打印，损坏对象沿用原错误。说明 V 个提交、E 条边、F 个文件项、U 个去重内容和去重字节数对复杂度的影响。

### 手算例

初始提交为空；第一次提交 a，内容为三个字节 abc；第二次增加 b，内容仍为 abc，保留 a。再创建别名分支指向第二次提交，结果不变：

```text
commits=3
entries=3
blobs=1
logical_bytes=9
unique_bytes=3
```

验收：空仓库；跨文件及跨提交重复；空文件与二进制；多个分支指向同一节点；合并后删除侧分支仍通过第二父边计数；reset 后排除不可达提交；暂存区不影响结果；参数错误。另检查成功及失败只读。

### 复制给你的 AI

先 Fork、克隆并打开本地工程，切到自己的分支。将下框整段复制：

```text
我是 Gitlet 四人组的 D，只负责 stats（存储去重统计）。请直接在我的本地 Fork 实现，不只给方案。
1. 读 CONTRIBUTING.md、tasks/D-stats.md、core/commands.py、core/repo.py 和 tests/cli.py。
   用 git status 和 git remote -v 核对目录；只能在我自己的 Fork 的 feat/stats 分支上工作。
   若有无关未提交修改，先告诉我，不要覆盖。先跑 python -m unittest discover -v 看基线。
2. 严格按任务书实现 extras/stats.py 中的 run(repo, args)，只读、无第三方依赖。
   新增 tests/test_stats.py，继承 tests.cli.CLI，通过真实 CLI 验证输出全文、顺序、
   返回码、异常和成功/失败前后 self.image() 完全相等。覆盖全部验收情形，不得改已有测试。
3. 跑 python -m unittest tests.test_stats -v 和 python -m unittest discover -v。
   如果失败，只修本人模块或新增测试；发现核心问题请记录复现步骤并停止推送。
   将算法、复杂度、例子、演示和实测结果写入 doc/stats.md，给我一道答辩自测题。
4. 只允许这三个文件。列出 git diff 与真实测试摘要，请我核查代码和讲解。
   我确认后，仅提交这三个文件并 git push -u origin feat/stats。禁止强推、推主仓库或合并。
   依据 PR 模板向 felix1919810/gitlet-team:main 提交标题为 [D] stats 的 PR，
   写 Closes #对应编号。没有登录或不能建 PR 时给出手工操作，别索要令牌或编造链接。
   最后给我真实 PR 链接、提交 ID 和测试结果，便于发给组长审核。
```
