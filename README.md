# ok-game-skills

三个通用 Skill 共用一个 Git 仓库。主线只发布通用能力，每个本地分支保留自己的任务、记忆和专属技能。推荐每个用户或独立环境一个 local/<别名>，同一环境的多个游戏任务各用一个任务包，同一流程的多个角色用实例区分。不同用户需要隐私隔离时使用独立的私有远程仓库，分支本身没有访问控制。

## 快速开始

完整私人压缩包解压后保留隐藏目录 .git，在仓库根目录执行以下命令。完整包位于 local/default 分支，草稿示例入口为 local/tasks/default/RUN.md。不要把含 .git 的整个目录分享给别人。若系统丢失执行权限，在 Git Bash 或 Unix shell 中执行 chmod +x .githooks/*。

```sh
git status -sb
git branch
git config core.hooksPath .githooks
git config push.default simple
```

把工作区交给 Agent，指明读取 AGENTS.md 和 skills/ok-game-workflow/SKILL.md。Git 管理的是仓库内副本，已安装的技能不会随 Git 自动刷新。使用支持目录加载的宿主时将工作区作为来源。否则按宿主方式导入或更新各个 SKILL.md 所在目录。不要让运行端依赖主 Agent 的旧对话。

| 入口 | 用途 |
| --- | --- |
| skills/ok-game-workflow | 初始化、独立运行与维护的统一规范 |
| skills/ok-game-daily | ok-script 操作和审批规则 |
| skills/ok-game-evolution | 本轮结束后筛选有价值的经验 |
| local/memory | 设备、游戏版本和用户经验，按范围分开 |
| local/skills | 仅本环境适用的技能及个人偏好 |
| local/tasks/<任务别名> | 独立任务包，包含入口、段卡、实例和运行记录 |

## 三种使用方式

1. 初始化。向主 Agent 说明游戏、流程和授权，要求从模板建包到 local/tasks/<任务别名>，例如 local/tasks/game-a-daily 或 local/tasks/game-a-event。确认目标设备及实例，准备单段脚本并调试。版本化保存 RUN.md、task.yaml、segments、scripts 和空白实例示例。真实实例与密钥在本机另存。模板默认 draft。
2. 运行。为每个任务配置各自的 RUN.md 绝对路径和实例名。default 只用于示范。读取 RUN.md，逐段调用并独立核验。失败先诊断，能安全接管就继续，否则跳过受影响的步骤。只写 runs，报告后退出。不要边跑边改。
3. 维护。主 Agent 按运行号读取 issues.md 和报告，必要时再看 journal.md。结束后最小修复和复测。单个任务的维护资料保存在包内 maintenance/，可跨任务复用的经验才写入 local/memory 或 local/skills。无价值的内容不提交。提交前检查 git diff --cached，按具体路径暂存，避免整库添加。

## 单向更新

所有分支都可推送到 GitHub。完整包未配置远端。建议使用空的私有仓库。local/default 包含偏好和对话摘要，推送前审查分支历史，仓库读者可以读取这些内容。首次发布先推 main，再推其余分支。

```sh
git remote add origin <你的仓库地址>
git push -u origin main
git push -u origin --all
```

更新前结束任务，确认 git status --porcelain 为空，以下每条成功后再执行下一条。下列命令适用于已配置 origin 的仓库。

```sh
git fetch origin
git switch main
git merge --ff-only origin/main
git switch local/default
git merge --ff-only origin/local/default
git merge --no-ff main -m "同步通用技能"
git push
```

没有远端时直接在 main 修改并提交通用内容，随后切回 local/default 执行 git merge --no-ff main。远端与本地主线分叉时停下核对，不强推。遇冲突用 git merge --abort 取消，再由主 Agent 检查。更新只更新通用模板，不覆盖已初始化的本地任务包。由维护者按需迁移 schema，核对实例与脚本后再运行。

长期定时运行可在 local/default 上保持工作目录不动，用 git worktree add ../ok-game-main main 建独立主线目录。在主线目录开发和拉取更新，在本地目录停机后合入 main。不要让真实任务使用主线目录。切换分支不会删除被忽略的本地文件，其他用户应使用独立目录。

## 新环境和分享

新环境从 main 派生，勿从另一用户的分支派生。创建后在 local/ 放置该环境自己的资料，第一次提交后再用于任务。使用本地 Git 身份提交，不要将凭据写入仓库。

```sh
git switch -c local/laptop main
git push -u origin local/laptop
```

给其他用户传递通用历史可用 git bundle create ../skills-main.bundle main。接收者使用 git clone -b main skills-main.bundle ok-game-skills，然后在新仓库中启用上面的 hooks，按需替换只读的 bundle 远端。共享某个日常时另行导出脱敏的任务定义和已审查脚本。不要发送私有分支、个人记忆或运行现场。

## 保护范围

pre-commit 限制本地分支普通提交只改 local/。reference-transaction 检查 main 新增历史是否触碰 local/，含快进合并。pre-push 仅保护远端 main，只允许本地 main 更新它并检查历史。其他分支可正常推送。禁止在 GitHub 上将特化分支通过 PR 合入 main。反向合并若被 Git 在最后更新引用时拒绝，先看 git status，仍在合并中用 git merge --abort，切勿直接清空工作区。遇到已被忽略的运行数据要单独备份。

钩子是本机防误操作措施，可被禁用，普通克隆不会继承 hooksPath。不要依赖它识别复制到别处的敏感信息。远端应限制 main 的写入权限并审查变更。敏感资料不要提交到任何分支。本地备份另行保存在可信位置。

如果反向快进被拦截，main 引用未移动，但 Git 可能已将 local/ 放进暂存区。此时没有 MERGE_HEAD，不能使用 merge --abort。先用 git diff --cached --name-status 和 git diff 检查，确认只涉及刚误合入的 local/ 且无其他改动后，执行 git restore --staged -- local/，把未跟踪的 local/ 移到仓库外的私人备份目录，再切回本地分支核对。不要把这些文件提交到主线。
