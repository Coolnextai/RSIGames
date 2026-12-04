# Mario run index and scoring

[Run index](runs.csv) · [Recordings](https://github.com/Coolnextai/RSIGames-PlayBench/tree/main/benchmarks/smb1-world-1-1/recordings) · [中文结果](https://github.com/Coolnextai/RSIGames-PlayBench/blob/main/benchmarks/smb1-world-1-1/results.zh-CN.md#冻结规则后的复测) · [English results](https://github.com/Coolnextai/RSIGames-PlayBench/blob/main/benchmarks/smb1-world-1-1/results.en.md#retesting-frozen-rules)

From the repository root, run `python3 benchmarks/smb1-world-1-1/score.py`. It checks 120 records and prints mean scores and clear counts by condition, model, checkpoint and world. The release contains eight selected originals. Compare a downloaded file with its `original_mp4_sha256` using `shasum -a 256 FILE.mp4`.

| Fields | Source and interpretation |
| --- | --- |
| `tier`, `model`, `decision_model`, `rule_model` | The 15-model summary and learning experiment report identify the roles. In the learning condition, the original `model` field names the rule author. DeepSeek makes the in-game decisions. |
| `phase`, `learning_rounds`, `rule_version` | The report identifies training rounds, same-world frozen retests and cross-world tests. The five-round snapshots are v4 and Astra’s ten-round snapshot is v5. An empty rule model or version means the run used no learned rules. |
| `world`, `start_x`, `seed`, `train_seed`, `warmup_frames` | Each run starts at X=40. The evaluation protocol gives the same-world warm-ups of 11, 29 and 47 frames and the cross-world warm-ups of 13 and 37. For both models, training rounds 1–5 used 0, 6, 12, 18 and 24 frames. Training identifiers such as `warmup-6` describe timing. For Astra rounds 6–10, the supplied report records the starting world and position but omits the warm-up timing. Both training-seed and warm-up fields are therefore blank for those five runs. |
| `score`, `furthest_x`, `cleared`, `final_tick` | Scores and positions come from the run summaries and recording labels. Clear outcomes agree with the experiment report. Finish ticks for clears are from the recording HUD and report. DeepSeek cleared training rounds five and six with Astra’s rules in 1,295 ticks. Its later training clears and three v5 retest clears took 1,228. |
| `harness_version`, `mean_decision_latency_ms`, `first_input_frame` | The original harness revision and per-decision logs were unavailable. These fields are empty. Video frames at 30 fps cannot identify the exact first effective input in the 45 Hz physics timeline. |
| `published_video_url`, `original_mp4_sha256` | Eight selected runs link to release assets. All 120 have digests for comparison with the source collection. The scoring index uses each original run once and omits duplicate showcase copies. |

## What can be recalculated

An unfinished run earns 70 times its furthest valid progress fraction, capped at 69.90. Progress starts at X=40 and ends at X=3161 in the primary test or X=2920 in the cross-world test. These inputs reproduce all 111 unfinished scores. A clear earns 80 points plus a status bonus (1.5, 3.5 or 5) and a speed bonus of up to 15. The speed bonus uses reference ticks of 1,600 in the primary test and 1,800 in the cross-world test. The nine clear scores are consistent with their finish ticks and a 3.5-point status bonus. Independent verification of that bonus requires the damage and final-power receipts. The script verifies consistency and does not infer those missing observations from the score.

## 复核范围

运行上述脚本可核对 120 局的逐局得分与分组均分。111 局未通关成绩可由最远位置复算。9 局通关成绩可核对终局帧数与状态奖励的合法取值，独立核验状态奖励仍需受伤记录和终局形态。空白延迟、按键帧号、Harness 版本和未披露的训练预热帧均表示资料缺失。跨关测试沿用冻结版本，跨关条件下的无规则 DeepSeek 对照仍待补测。
