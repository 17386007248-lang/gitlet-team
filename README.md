# Gitlet · 从文件快照到提交图

一个只在本地工作的微型版本控制系统。用 Python 标准库实现，不调用系统 Git 来管理快照。GitHub 上的 Git 用来协作，项目里的 Gitlet 用来演示数据结构，两者互不依赖。

**先看效果**（Python 3.11+，无需安装第三方包，Windows 可把 `python` 换成 `py -3`）：

```sh
python demo.py
python -m unittest discover -v
```

演示会在独立临时目录中从同一个版本分叉，分别写入 ours 和 theirs，合并出冲突，再提交解决结果。看日志中的 `Merge:` 行，它记录了两个父提交的短 ID。退出即清理演示目录。

## 小组入口

| 角色 | 计划工作量 | 负责内容 |
| --- | ---: | --- |
| A · 组长 | 80% | 13 个核心命令、持久化、树与提交图、三方合并、回归测试、报告统稿、演示、审查合并 |
| B | 20% ÷ 3 | [graph · 可达提交图](tasks/B-graph.md) |
| C | 20% ÷ 3 | [diff · 两个快照间的文件差异](tasks/C-diff.md) |
| D | 20% ÷ 3 | [stats · 内容去重与存储统计](tasks/D-stats.md) |

这是工作量预算，不是实际贡献结论。每人交付一个独立命令、至少 6 项测试、一页讲解及一次 PR。**直接打开各自的任务书，有可复制的 AI 提示词。** [协作与提交流程](CONTRIBUTING.md) · [报告草稿](doc/report.md) · [答辩演示](doc/demo.md)

## 手动操作

请用空目录练习；切换分支、恢复文件、重置和删除都可能改写工作文件。不要在课程源码目录或有重要文件的目录试验。

```sh
mkdir practice
cd practice
python ../gitlet.py init
echo first > notes.txt
python ../gitlet.py add notes.txt
python ../gitlet.py commit "first version"
python ../gitlet.py branch backup
python ../gitlet.py status
python ../gitlet.py log
```

| 用法（省略 python ../gitlet.py） | 含义 |
| --- | --- |
| `init` | 创建 .gitlet 和初始 master |
| `add FILE` / `rm FILE` | 暂存当前字节 / 取消新增或删除跟踪文件并暂存删除 |
| `commit "MESSAGE"` | 根据暂存内容生成快照，更新当前分支 |
| `log` / `global-log` / `find "MESSAGE"` | 第一父链 / 所有已存储提交 / 精确匹配消息 |
| `status` | 分支、暂存、移除、未暂存修改、未跟踪文件 |
| `checkout -- FILE` / `checkout ID -- FILE` | 从当前或指定提交恢复单个文件，不改暂存区 |
| `branch NAME` / `rm-branch NAME` | 创建 / 删除分支指针 |
| `checkout NAME` | 切换分支、恢复快照、清空暂存区 |
| `reset ID` | 当前分支移到指定提交，恢复快照并清空暂存区 |
| `merge NAME` | 最新公共祖先、快进或三方合并；冲突标记也会提交 |

ID 支持唯一前缀。成功退出码 0，命令错误 1，底层读写等异常 2。用 `python gitlet.py help` 查看已装入的扩展；未合入的扩展不在帮助中列出。

### 范围与限制

- 只管理当前目录的普通文件，文件名区分大小写但不允许仅大小写不同的同名组合；不支持子目录、链接、权限或远程同步。使用自有格式，不兼容真实 Git 仓库。
- 无并发锁，请串行运行。写单个文件和状态文件用临时文件替换，但整批工作区操作并非事务。先备份重要文件。只使用自己创建的可信练习仓库。
- 快照用平衡二叉搜索树，提交的有序父指针构成 DAG；字节哈希只用于对象索引及损坏检测。详见 [报告草稿](doc/report.md)。
- 行为参考 [UC Berkeley CS61B Spring 2021 · Project 2: Gitlet](https://sp21.datastructur.es/materials/proj/proj2/proj2)。本项目为独立 Python 实现，未使用课程 Java 框架，不声称通过其评分器。
