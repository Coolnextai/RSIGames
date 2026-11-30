# Reproduce the LavaGap rule revision

Follow the [offline setup](../README.md#replay-offline) to install Python 3.12 and the game dependencies. From the repository root, run:

```sh
.venv/bin/python benchmarks/learning.py --show-revision
```

Look for `first_counterexample`. In `holdout/lava24`, the first forward move onto an empty tile was safe. The second forward move entered lava and ended the episode. Across 12 training episodes on seed 24, the agent moved forward 154 times without immediately failing. The extractor uses the tile ahead to narrow the rule, then checks the result against the maintainer-reviewed frozen version. [Rule and supporting steps](../examples/minigrid/experience/lavagap-v1.json) · [Extraction and scoring code](../benchmarks/learning.py)

## Held-out results

The evaluation excludes 11 seeds that reproduce the training layout. The remaining 53 seeds cover 14 unseen layouts. Each predictor scores the same 1,806 actions, including 47 that immediately ended the episode in failure.

| Predictor | Failures detected | False alarms | Missed failures |
| --- | ---: | ---: | ---: |
| No warnings | 0 | 0 | 47 |
| Warn on any forward move | 47 | 546 | 0 |
| Frozen rule: warn on a forward move facing lava | 47 | 0 | 0 |
| Adapter’s built-in action-effect hint | 47 | 0 | 0 |

The frozen rule matches the adapter’s built-in hint on these actions. This evaluation measures one-step risk prediction. To test whether showing the rule helps a model win, play paired episodes on the same maps with the same model and budget. [Run the paired gameplay evaluation](../README.md#measure-gameplay-outcomes) · [详细评测说明（中文）](learning.md#结果)
