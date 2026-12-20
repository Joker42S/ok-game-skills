# ok-game-skills

用自然语言配置多个游戏日常，将流程拆成可独立执行和核验的任务段。

- [工作流](skills/ok-game-workflow/SKILL.md)涵盖任务初始化、运行和维护。
- [日常操作](skills/ok-game-daily/SKILL.md)提供 ok-script 操作、审批和结果核验规则。
- [运行复盘](skills/ok-game-evolution/SKILL.md)帮助提炼可复用的经验。

## 开始使用

从[任务模板](skills/ok-game-workflow/assets/task/)创建 `local/tasks/<任务别名>/`。每个游戏流程使用独立任务包，同一流程可配置多个角色实例。运行时提供任务包的 `RUN.md` 路径和实例名。

[查看 default 示例](https://github.com/Joker42S/ok-game-skills/tree/local/default/local/tasks/default) · [查看 Agent 工作约定](AGENTS.md)
