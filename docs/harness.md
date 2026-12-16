# Harness 接入与恢复

本仓库的当前任务和验证状态统一记录在 [PROGRESS.md](../PROGRESS.md)。[状态页](status.md)和[任务页](tasks/active.md)保留为入口。独立工作树使用根目录的 `HANDOFF.md`。详见[跨会话工作流](multi-session-workflow.md)。

## 项目规则

[托管模板](../skills/bootstrap-harness/templates/AGENTS.managed.md)是项目通用规则的唯一来源。[引擎](../skills/bootstrap-harness/scripts/harness.py)按版本和内容哈希识别已发布的基线。更新模板时同时升级版本，登记上一个版本的哈希并更新本机引擎。不要手改项目托管块。

在目标仓库根目录依次检查状态和预览差异。获得授权后运行带 `--write` 的命令。已有非空指令且从未接入时使用 `adopt`，已接入时使用 `sync`。

```powershell
$engine = "$HOME/.agents/harness/harness.py"
python $engine status --root .
python $engine sync --root .
python $engine sync --root . --write
python $engine check --root .
```

检查 `AGENTS.md` 和 `.github/copilot-instructions.md` 的托管块与模板一致，确认 `CLAUDE.md` 仍引入 `@AGENTS.md`。若标记损坏、内容偏离或目标版本更高，先保留现状，核查版本库与可靠备份。缺失的辅助文件可由引擎补建，项目专属记录仍需从备份恢复。引擎不可用时按[分层说明](../skills/bootstrap-harness/references/harness-layout.md)手动核对并报告未运行的检查。

## 个人规则

在 ai-skills 根目录运行[同步工具](../scripts/sync_global_input_policy.py)。只选择需要的宿主路径。工具从同一个模板提取 `Untrusted input`，只更新自己的标记区间。发现区间被手改时停止。

```powershell
$targets = @(
    "$HOME/.codex/AGENTS.md", "$HOME/.claude/CLAUDE.md", "$HOME/.dsh/AGENTS.md",
    "$HOME/.copilot/copilot-instructions.md", "$HOME/.codebuddy/rules/ai-skills-input.md"
)
python -B scripts/sync_global_input_policy.py @targets
python -B scripts/sync_global_input_policy.py @targets --write
```

再预览一次应显示零项变化。个人规则覆盖仓库之外的任务，项目规则随版本库分发。两层都加载时同一段内容可能出现两次。
