# 本地任务

每个游戏流程有自己的任务包。新增任务时，将通用模板 `skills/ok-game-workflow/assets/task/` 复制到 `local/tasks/<任务别名>/`。例如，同一游戏的日常和活动分别用 `game-a-daily` 和 `game-a-event`。同一流程的不同角色通过包内的 `private/<实例>.yaml` 区分。

| 路径 | 内容 |
| --- | --- |
| [tasks/default/](tasks/default/) | 草稿示例，包含运行入口、任务定义、示例段卡及空白实例 |
| `tasks/<任务别名>/` | 单个任务的定义、实例、运行记录和维护资料 |
| [memory/](memory/) | 跨任务的共用资料，例如明确的用户偏好 |
| [skills/](skills/) | 本环境可跨任务复用的专属技能 |

运行或定时时指定目标包的 `RUN.md` 绝对路径和实例名。[`default` 示例](tasks/default/RUN.md) 供初始化时参考，保持 `draft`，没有真实设备、游戏账号或计划。真实实例和运行记录分别留在包内的 `private/` 和 `runs/`。

运行 Agent 按指定包执行、核验和汇报。任务结束后，将该任务的变更和已采纳经验记入包内 `maintenance/`。通用更新按根目录说明单向合入。
