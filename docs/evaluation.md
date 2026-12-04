# 评测与评分标准

评测先固定可重置的起点、成功判据和预算。游戏提供可核验的事实，评分器按统一口径汇总。可以先选一款游戏，覆盖日常任务与同类任务的新起点或预设扰动。

## 对照方式

| 想回答的问题 | 两组的唯一差异 |
| --- | --- |
| 哪个模型完成得更好？ | 更换模型。固定运行时、经验版本、任务列表、提示词和候选动作接口。 |
| 运行时带来多少收益？ | 比较直接调用模型的最小控制循环和完整运行时。固定模型、可见信息与候选动作，两组均关闭跨局经验。 |
| 跨局经验带来多少收益？ | 在完整运行时上切换冻结经验的开关。固定模型、运行时和其他配置。 |

赛前固定游戏和适配器版本、模型 ID 与采样设置、初始存档或种子、任务目标、原生动作定义、动作与时间预算。每次从独立会话开始，同一对使用相同的起点和重复编号。按计划交替两组运行顺序。规则开发只使用开发场景，固定版本后再评估留出场景。为任务设置足够的重复次数，发布时注明实际局数。

## 报告指标

按题集公布成功条件、允许的重试次数、部分完成的计分方法和汇总分母。报告每题各次尝试及缺失原因，区分游戏失败、预算耗尽、模型输出无效和基础设施故障。把模型重试与故障补跑分别登记。

当前的[马力欧整关评测](https://github.com/Coolnextai/RSIGames-PlayBench/blob/main/benchmarks/smb1-world-1-1/results.zh-CN.md)报告同关复测和跨关测试，[逐局索引与计分核验](../benchmarks/smb1-world-1-1/README.md)注明模型角色、预算和缺失字段。

[历史短任务题集 smb1-v2](../benchmarks/smb1/README.md) 在 20 道公开短任务上报告通过题数与平均过程分。独立重试和 Harness 使用相同的尝试上限。历史通用场景评分器保留其原始口径，用于复算已有清单。

经验收益发布为同一评测集上的完成率和泛化分数变化，同时公布从失败转为成功、从成功转为失败的对数。规则预警的命中、误报和漏报可以作为独立诊断。任务时间、模型请求次数与 Token 成本可随逐局数据附报，便于比较相近得分的运行配置。

## 截图动作选择

对要求输出单个选项字母的截图实验，分别报告严格正确数、格式合规数和以正确选项字母开头的答复数，保留原始答复与冻结答案。首字母指标用于诊断输出格式。相同画面采用多种选项顺序时，同时报告不同画面数和每种顺序的结果。[截图试验与离线复算](../benchmarks/screenshot-choice-pilot.md)

## 既有通用场景的逐局格式

评测清单包含 `suite_id` 和 `cases`。同一个 `id` 对应一组固定的起点、扰动和重复编号。每个起点的复现信息随清单归档。下面是两个虚构场景的最小清单。

```json
{
  "suite_id": "dispatch-demo-v1",
  "cases": [
    {"id": "s1", "game": "demo", "task": "dispatch", "split": "standard", "reference_actions": 4, "action_budget": 12, "time_budget_ms": 6000},
    {"id": "h1", "game": "demo", "task": "dispatch", "split": "holdout", "reference_actions": 6, "action_budget": 12, "time_budget_ms": 6000}
  ]
}
```

每份结果包含同一 `suite_id`、可区分模型和运行方式的 `configuration`，以及 `episodes`。每局用 `case_id` 对应清单。

| `outcome` | 另外需要记录 |
| --- | --- |
| `success`、`failure`、`action_budget`、`time_budget` | `native_actions`、`elapsed_ms`，以及指向游戏回执或回放终局的 `evidence`。 |
| `runtime_timeout`、`runtime_error`、`invalid_receipt`、`interrupted` | `reason`，以及能采集到的原生动作数和耗时。 |

评分器读取已经按游戏语义判定的结果，并检查记录、预算和匹配关系。回执内容由游戏适配器或回放验证器核验。缺失局保留在预定局数中，报告列出缺失项并将总分标为 `null`。单份结果可独立评分，也可以额外提供同一清单的基线结果进行配对。

```sh
python3 benchmarks/score.py suite.json results.json
python3 benchmarks/score.py suite.json results.json --baseline baseline.json
```

`matched_cases` counts cases recorded on both sides. `verified_pairs` counts those
with a verified game outcome on both sides, and is the denominator for
`gained_successes` and `lost_successes`. Runtime errors, timeouts and interruptions
remain visible in each arm's outcomes and reliability, not as paired gameplay wins
or losses.
