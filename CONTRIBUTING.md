# 每人一个分支，一个 PR

三项可同时开始；不用等待其他组员。请在 **2027-01-02 20:00 前**提出首版 PR，1 月 3 日留给修改，1 月 4 日集成并整理报告。这是组内建议时间，不是课程截止时间。

## 第一步：在本人的 GitHub 账号下操作

1. 登录自己的 GitHub，打开 [Fork 页面](https://github.com/felix1919810/gitlet-team/fork)，创建个人副本。不要把登录令牌交给 AI。
2. 从自己 Fork 的绿色 Code 按钮复制 HTTPS 地址，使用 Git 客户端克隆并打开这个文件夹。也可以用下面的 PowerShell；输入你自己的用户名，不是组长名。
3. 对照任务书选分支，B = feat/graph、C = feat/diff、D = feat/stats。下方示例为 B，另两人只改第一行的 graph。

```powershell
$cmd = 'graph'
$account = Read-Host 'Your GitHub username'
if ($account -notmatch '^[A-Za-z0-9-]+$' -or $account -eq 'felix1919810') { throw 'Check fork owner' }
git clone "https://github.com/$account/gitlet-team.git"
if ($LASTEXITCODE) { throw 'Clone failed' }
cd gitlet-team
git remote add upstream https://github.com/felix1919810/gitlet-team.git
git fetch upstream main
if ($LASTEXITCODE) { throw 'Fetch failed' }
git switch -c "feat/$cmd" upstream/main --no-track
if ($LASTEXITCODE) { throw 'Check branch' }
git remote -v
python -m unittest discover -v
```

确认 origin 指向自己的仓库，upstream 指向组长仓库，基线测试通过。已克隆的同学不必重复克隆。分支存在时切回原分支，不要强推。建议检查 GitHub 邮箱隐私设置。

## 第二步：把任务书末尾的提示词发给能读本地工程的 AI

- 只允许新增 `extras/命令名.py`、`tests/test_命令名.py`、`doc/命令名.md`。不改主入口、核心代码、已有测试、工作流或其他人的文件。接口有问题就在 Issue 说明。
- 扩展入口 `def run(repo: Repo, args: list[str]) -> None`，通过 `from core.repo import Repo, Error, require` 导入。命令行已自动接入。参数不符时 `raise Error("Incorrect operands.")`，不吞错、不改文件、不联网、不执行外部程序。只用 Python 3.11 标准库。
- `repo.head` 为当前完整 ID；`repo.state["branches"]` 是分支名到 ID 的映射，`repo.state["current"]` 为当前分支名。只读，别直接修改。特殊字符按任务书处理。
- `repo.commit(oid)` 返回含 parents（有序 ID 列表）、message、time（纳秒）、tree 的字典；`repo.snapshot(oid)` 返回文件名到 blob ID 的映射；`repo.blob(blob_id)` 返回 bytes；`repo.resolve(prefix)` 处理唯一前缀，歧义和不存在会抛 Error。不要直接解析 .gitlet。
- 测试继承 `from tests.cli import CLI` 的 CLI，自动初始化独立临时目录。用 `self.save("a", "abc", "first")` 创建提交并拿到 ID；`self.git("命令", ..., code=0)` 运行真实命令并返回标准输出，失败传 code=1。用 `self.image()` 比较前后所有文件路径和字节，覆盖成功、失败两种只读场景。不要 mock 入口或复制生产算法来生成期望值。
- 一页讲解写清用途、手算样例、核心算法、复杂度、失败边界、演示命令、真实测试结果及 AI 帮助与本人核查内容。禁止伪造运行结果；公开文件和 PR 不写学号、真实姓名、班级、私密课程链接或密钥。每个人都要能解释自己的代码。

## 第三步：先检查，再推送到本人 Fork

保持上面的 PowerShell 会话（若重开，先重新设置 $cmd 并进入仓库）。AI 已经完成某一步则不要重复执行。

```powershell
python -m unittest "tests.test_$cmd" -v
if ($LASTEXITCODE) { throw 'Feature tests failed' }
python -m unittest discover -v
if ($LASTEXITCODE) { throw 'Regression failed' }
git status --short
git add -- "extras/$cmd.py" "tests/test_$cmd.py" "doc/$cmd.md"
git diff --cached --check
git diff --cached --stat
git diff --cached
```

确认只包含本人的三份文件，无密钥、无个人资料。然后：

```powershell
git commit -m "feat: add read-only $cmd command with CLI tests"
if ($LASTEXITCODE) { throw 'Commit failed' }
git push -u origin "feat/$cmd"
```

## 第四步：发 PR，交给组长审核

打开本人 Fork，点 **Compare & pull request**。目标是 **felix1919810/gitlet-team:main**，来源是本人 Fork 的 feat 分支。标题写 `[B] graph`、`[C] diff` 或 `[D] stats`。正文填模板、关联对应 Issue，提交后把 **PR 链接** 发组长。不能只推送不建 PR。不要自行合并。收到修改意见就在同一分支修复、重测并 push，原 PR 会自动更新。

## 审核标准

组长核对作者和任务 → 检查变更范围及副作用 → 在隔离环境复跑专项、全量测试和独立样例 → 检查讲解、输出顺序、异常及只读性 → 对最新提交复核后 squash 合并 → 再跑整套测试。合并后出问题以新 PR 执行 git revert 回退对应 squash 提交，不重写 main 历史。
