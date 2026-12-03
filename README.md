<div align="center">

# RSIGames-Play — An open-source framework for self-improving game agents

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

**English** · [简体中文](README.zh-CN.md)

</div>

![A character in blue and gold surrounded by game scenes](docs/media/rsigames-play-hero.png)

RSIGames-Play lets an agent carry a lesson from one game into the next. The learning layer looks for actions that failed under specific conditions, checks successful runs for counterexamples and tests the rule on unfamiliar layouts. Once reviewed, the rule can guide the model through its gameplay harness. In MiniGrid LavaGap, for example, the model sees a warning that moving forward previously caused an immediate loss only when the tile ahead is lava. [Inspect the rule and its source episodes](examples/minigrid/experience/lavagap-v1.json)

**One framework can serve different games.** Each game supplies an adapter. Its `observe` function exposes the visible state and available actions. Its `act` function executes an action and reports what happened. Games share the runtime, episode logging and replay checks. The adapter developer defines the starting conditions and success criteria for each new task.

![RSIGames-Play architecture](docs/media/rsi-framework-en.svg)

- **The gameplay layer** checks the session and state revision before acting, then reads the outcome from the game and records it.
- **The learning layer** stores rules with their conditions and supporting evidence. Adapters that support experience hints can enable a particular version. Paired runs can switch those hints off to measure their effect on the same model.
- **The next step** is to use evaluation results to change how the learning layer proposes and selects rules, then test the change on fresh held-out tasks. This is the project’s recursive self-improvement (RSI) goal. [Learning design (中文)](docs/learning.md)

### How does Play work with a vision model?

A vision model can interpret frames and choose actions within Play. Training that policy and revising its gameplay harness change different parts of the system.

| Question | Training a visual policy | Cross-episode learning in Play |
| --- | --- | --- |
| What changes? | Training examples update the model weights. | Recorded outcomes inform conditional rules in the harness. |
| How is a change checked? | Compare model versions on the same tasks. | Inspect a rule and its source episodes, then test the same model with the rule on and off. |
| How is an action verified? | Feedback depends on the game interface. | The adapter checks state before acting and reads the result from the game. |
| What carries over to a new model? | The new model’s perceptions and decisions need evaluation. | Rules and tasks can be reused. Their benefit is measured again on the new model. |
| What interface is needed? | The model takes frames and produces actions the game accepts. | The model service supports streaming Chat Completions and tool calls. Visual tasks also require image input. |

The Mario experiment shows why the harness needs its own evaluation. With up to three attempts per task, gpt-6.2-astra passed 13 tasks with independent retries and 18 with a hand-designed visual harness. Under the same conditions, gpt-6.2-sol went from 16 to 12. [See all five comparisons](#harness-and-independent-retries)

### What’s available now?

- **Runnable framework.** Try the runtime, monitor and offline learning scripts with the sandbox, Taxi or a MiniGrid door-and-key environment. [Quick start](#quick-start)
- **Mario benchmarks.** The real-time World 1-1 leaderboard measures how far 15 models get in one life and includes learning-layer blind tests for two models. The 20 short tasks test skills such as jumping, hazard avoidance and planning, with 531 attempts available for offline rescoring. [Full-level leaderboard](#mario-1-1-real-time-full-level-benchmark) · [Short tasks and scoring](benchmarks/smb1/README.md)
- **Game references.** Six commercial games have inline previews, success and failure recordings, and candidate control interfaces. Slay the Spire 2 is the first planned commercial adapter. [Explore the games](#game-references)

## Quick start

With Git and Python 3.12, verify the archived games offline.

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

The last line of a successful replay reads `Verified 62 episodes, 1050 native steps.`

<details>
<summary>Windows PowerShell</summary>

```powershell
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe benchmarks/replay.py
```

</details>

### Play a live episode

On macOS or Linux, you need Node.js 24+ and a DeepSeek API key. The default model is `deepseek-flash`.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='your-api-key'
.venv/bin/python run.py --adapter sandbox --fresh
```

Run `.venv/bin/python monitor.py` in another terminal to inspect observations, actions and receipts. For another streaming Chat Completions provider with tool calls, set `GAMEAGENT_API_KEY`, `GAMEAGENT_MODEL_URL` and `GAMEAGENT_MODEL`.

## Build an adapter

Create `adapters/<name>.py` and implement two functions. The sandbox shows the complete path from a starting position of 0 to a goal of 3. [Sandbox source](adapters/sandbox.py) · [Adapter protocol (中文)](docs/adapters.md)

| Function | Responsibility |
| --- | --- |
| `observe(root)` | Return the goal, visible state and available actions, together with session identity, state version and snapshot expiry. |
| `act(root, intent)` | Recheck that the intent is current, deduplicate its ID, submit the action and read back the actual game outcome. |

Formal evaluation also needs reproducible starts, verifiable success criteria and independent held-out tasks. [Define tasks for a new game](docs/adapters.md#为新游戏定义训练任务)

## Mario 1-1 real-time full-level benchmark

Each model starts at X=40 with one life to reach the flagpole at X=3161. The game runs continuously at 45 frames per second. Each model plays the same three starting seeds both unaided and with the basic single-episode harness, for 90 runs. Unaided, all 15 models averaged 6.17 points and a furthest position of X=315. Every model advanced farther with the basic harness. **gemini-4-hydrogen** led at **18.66 points and an average furthest X of 872**. No run in either setting cleared the level.

![Mean basic-harness scores for all 15 models, with the unaided mean of 6.17 marked by a dashed line](docs/media/smb1-world-1-1/basic-harness-en.svg)

<details>
<summary>All 15 ranks, distances and scores by seed</summary>

| Rank | Model | Basic harness mean | Gain over unaided | Mean furthest X | Seed scores (s1 / s2 / s3) |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | gemini-4-hydrogen | 18.66 | +12.49 | 872 | 19.3 / 18.5 / 18.3 |
| 2 | gemini-4-neon | 16.95 | +10.78 | 796 | 19.3 / 15.8 / 15.8 |
| 3 | gemini-4-carbon | 15.71 | +9.54 | 741 | 15.7 / 15.7 / 15.7 |
| 4 | gpt-6.2-astra | 15.70 | +9.53 | 740 | 15.3 / 16.1 / 15.7 |
| 5 | gpt-6.2-sol | 15.67 | +9.50 | 739 | 15.3 / 15.7 / 16.0 |
| 6 | gpt-6.1-terra | 14.50 | +8.33 | 687 | 12.5 / 15.3 / 15.7 |
| 7 | step-5 | 14.36 | +8.19 | 680 | 12.4 / 15.3 / 15.3 |
| 8 | kimi-k3.1-pro | 13.97 | +7.80 | 663 | 15.7 / 12.4 / 13.7 |
| 9 | deepseek-v4.1-flash-1017 | 13.19 | +7.02 | 628 | 8.9 / 15.4 / 15.3 |
| 10 | qwen4-max | 12.33 | +6.16 | 590 | 12.5 / 15.3 / 9.2 |
| 11 | grok-4.7 | 12.31 | +6.14 | 589 | 12.4 / 9.2 / 15.3 |
| 12 | claude-sonnet-5-5 | 11.69 | +5.52 | 561 | 13.7 / 12.5 / 8.9 |
| 13 | claude-opus-5-5 | 10.68 | +4.51 | 516 | 8.9 / 10.7 / 12.4 |
| 14 | glm-5.4-or | 10.25 | +4.08 | 497 | 9.5 / 8.9 / 12.4 |
| 15 | minimax-m3.1-flash | 10.10 | +3.93 | 490 | 8.9 / 8.9 / 12.4 |

The three seeds use warm-ups of 11, 29 and 47 frames. Every unaided seed score rounds to 6.2. Scores are out of 100. An unfinished run earns 70 times its furthest valid progress fraction, capped at 69.9. A clear earns 80 points plus up to 5 for damage status and 15 for speed. The evaluation summary reports an operation log and a 30 fps recording for each of the 90 runs, with all recordings passing ffprobe checks.

</details>

### Learning-layer blind tests

Two models have reported blind-test scores with the learning layer enabled. They ran different numbers of rounds. Gains below use each model’s unaided mean of 6.17 as the baseline.

| Model | Rounds | Learning-layer mean | Clear rate | Gain over unaided |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 10 | 98.50 | 100% | +92.33 |
| gemini-4-neon | 5 | 67.09 | 0% | +60.92 |

## Mario benchmark smb1-v2

Across 20 public tasks, the best single-attempt result among 15 models was **13 passes**. With the same budget of up to three attempts per task, gpt-6.2-astra passed **13 with independent retries** and **18 with the harness**.

### PlayBench tasks and protocol

PlayBench is the project’s game evaluation suite. Its 2026-12-02 `smb1-v2` release tests five skills in Super Mario Bros., with four tasks per skill. Each task starts from a specified position. Controller inputs and game events are recorded frame by frame.

| Skill and task IDs | What counts as a pass |
| --- | --- |
| Jumping · J01–J04 | Land in the target zone and stay grounded for four consecutive frames. |
| Hazard avoidance · H01–H04 | Pass the enemies and cross the line unharmed. |
| Instruction following · G01–G04 | Avoid the marked coin on G01/G03. Collect it before crossing on G02/G04. |
| Planning · P01–P04 | Hit the marked block, collect its mushroom, then cross the line powered up. |
| Recovery · R01–R04 | Cross the line in one life from either a normal approach or a recoverable mistake. |

<details>
<summary>Observations, actions and scoring</summary>

**What can the model do?** It sees the last four annotated frames, the Chinese instruction and its previous input. It selects a button combination to hold for 4, 8, 12, 16, 20 or 24 frames. Bare retries and the harness share the same observations, controls and three-attempt limit. The harness adds visual subgoals, stall checks and reflection on failure frames.

**How is a run scored?** A pass requires the full objective. Mean progress gives each of the 20 tasks equal weight and credits intermediate steps. On G02, collecting the coin earns 0.5. Crossing the line afterwards brings the total to 1.

</details>

Run `python3 benchmarks/smb1/score.py` to rescore 531 attempts offline from frame events (300 single runs, 65 additional independent retries and 166 harness runs). Scoring needs no ROM or model key. Running the models again requires the original runner, emulator version, calibrated save states and model settings.

[Reproduction limits](benchmarks/smb1/README.md#复现资料的范围) · [20-task manifest](benchmarks/smb1/cases.json) · [Per-attempt records](benchmarks/smb1/results/2026-12-02/attempts.jsonl.gz)

### Single-attempt results

![Tasks passed and mean progress for all 15 models on a single attempt](docs/media/smb1-v2/single-attempt-en.svg)

<details>
<summary>All 15 single-attempt results</summary>

| Model | Tasks passed | Mean progress |
| --- | ---: | ---: |
| gpt-6.2-astra | 13/20 | 69.2% |
| gemini-4-neon | 13/20 | 66.7% |
| gpt-6.2-sol | 12/20 | 66.7% |
| gemini-4-carbon | 12/20 | 65.8% |
| gpt-6.1-terra | 12/20 | 63.3% |
| gemini-4-hydrogen | 9/20 | 50.0% |
| kimi-k3.1-pro | 7/20 | 35.0% |
| claude-opus-5-5 | 6/20 | 30.0% |
| glm-5.4-or | 6/20 | 30.0% |
| grok-4.7 | 5/20 | 25.0% |
| minimax-m3.1-flash | 5/20 | 25.0% |
| qwen4-max | 4/20 | 22.5% |
| claude-sonnet-5-5 | 4/20 | 20.0% |
| deepseek-v4.1-flash-1017 | 1/20 | 5.0% |
| step-5 | 1/20 | 5.0% |

</details>

### Harness and independent retries

The top five single-attempt models took part in the same-budget comparison. With the harness, two passed more tasks than with independent retries, one tied and two passed fewer. Four of Astra’s five additional passes were planning tasks. Sol passed four fewer tasks.

This experiment used a hand-designed visual harness separate from the Play runtime. For learning-layer blind tests on World 1-1, see the [full-level leaderboard](#mario-1-1-real-time-full-level-benchmark).

![Tasks passed by all five models on a single attempt, independent retries and the harness](docs/media/smb1-v2/top5-en.svg)

<details>
<summary>Same-budget results for all five models</summary>

| Model | Bare@1 | Bare best-of-3 | Harness (up to 3) | Harness minus bare best-of-3 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13/20 | 13/20 | 18/20 | +5 |
| gemini-4-carbon | 12/20 | 16/20 | 17/20 | +1 |
| gpt-6.1-terra | 12/20 | 14/20 | 14/20 | 0 |
| gemini-4-neon | 13/20 | 18/20 | 16/20 | −2 |
| gpt-6.2-sol | 12/20 | 16/20 | 12/20 | −4 |

</details>

**P01 planning** · gpt-6.2-astra must hit the marked block, collect the mushroom and cross the line powered up. All three bare runs failed at frame 16. The replay shows the first attempt on both sides. The bare run freezes when it ends (left), while the harness crosses the line at frame 372 (right).

![Astra on P01, attempt one. The bare run fails on the left and the harness completes all three steps on the right.](docs/media/smb1-v2/gpt-6.2-astra-P01-comparison-a1.gif)

[Tasks, scoring, raw records and replays](benchmarks/smb1/README.md)

## Game references

The GIFs preview successful runs. The last column links to each candidate control interface and both recordings, with their outcomes and clip lengths.

<table width="100%">
  <thead><tr>
    <th scope="col">Game</th>
    <th scope="col">Clip</th>
    <th scope="col">Control reference and recorded outcomes</th>
  </tr></thead>
  <tbody>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/slay-the-spire-2.jpg" width="144" alt="Slay the Spire 2 cover"><br>
      <strong>Slay the Spire 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/slay-the-spire-2-floor-33-preview.gif" width="100%" alt="Defeating the floor 33 boss">
    </td>
    <td width="36%">
      <a href="https://github.com/LightEnding/autoSpire">autoSpire</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33.mp4">Success</a> · Floor 33 boss defeated. Card reward shown (26 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33-failure.mp4">Failure</a> · Defeated on floor 48 (28 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/overcooked-2.jpg" width="144" alt="Overcooked! 2 cover"><br>
      <strong>Overcooked! 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" width="100%" alt="Two chefs completing level 2-5">
    </td>
    <td width="36%">
      <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5.mp4">Success</a> · Two chefs scored 483 on level 2-5 (16 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5-failure.mp4">Failure</a> · Kitchen fire on 2-5. Score −65 (16 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/dave-the-diver.jpg" width="144" alt="Dave the Diver cover"><br>
      <strong>Dave the Diver</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/dave-the-diver-fishing-preview.gif" width="100%" alt="Catching a large fish underwater">
    </td>
    <td width="36%">
      <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing.mp4">Success</a> · Caught a large fish (12 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing-failure.mp4">Failure</a> · Ran out of oxygen during the dive (24 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/gta-v.jpg" width="144" alt="GTA V cover"><br>
      <strong>GTA V</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/gta-v-crystal-maze-preview.gif" width="100%" alt="Completing Crystal Maze">
    </td>
    <td width="36%">
      <a href="https://github.com/scripthookvdotnet/scripthookvdotnet">Script&#8203;HookV&#8203;DotNet</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze.mp4">Success</a> · Crystal Maze mission passed (43 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze-failure.mp4">Failure</a> · Character died on the same mission (39 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/rdr2.jpg" width="144" alt="Red Dead Redemption 2 cover"><br>
      <strong>Red Dead Redemption 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/rdr2-train-jump-preview.gif" width="100%" alt="Jumping onto a moving train">
    </td>
    <td width="36%">
      <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump.mp4">Success</a> · Jumped from the ridge onto the moving train (30 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump-failure.mp4">Failure</a> · Missed the train from the same ridge (28 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/cyberpunk-2077.jpg" width="144" alt="Cyberpunk 2077 cover"><br>
      <strong>Cyberpunk 2077</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif" width="100%" alt="Walking to Lizzie’s Bar">
    </td>
    <td width="36%">
      <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar.mp4">Success</a> · Reached Lizzie’s Bar on foot after leaving the car (43 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar-failure.mp4">Failure</a> · Crashed and died en route by car (30 s).
    </td>
  </tr>
  </tbody>
</table>

These six commercial games are showcases. Slay the Spire 2 is the first planned adapter. Ranked tasks require programmable resets, automatic success checks, pinned versions and independent reproduction. [Full game reference](docs/games.md)

## Roadmap

- **Framework** · Compare the same model on fresh layouts before and after the learning layer revises the harness, tracking both gains and regressions.
- **Learning** · Use evaluation results to revise how rules are proposed and selected, and test whether they transfer across games.
- **Evaluation** · Publish the SMB1 runner and save-state calibration first, then add fresh held-out scenes, baseline anchors, five runs per task, clustered intervals and controller replay verification for v3.
- **Games** · Start with Slay the Spire 2, then add sustained actions and progress receipts for real-time games.

## Contributing

Contribute an adapter, calibrate a benchmark scene or propose a game. [Contribution guide](CONTRIBUTING.md)

<details>
<summary>Local tests (no model key required)</summary>

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

</details>

## License and acknowledgements

[Apache License 2.0](LICENSE). [Dependency licenses](docs/licenses/). Thanks to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04).
