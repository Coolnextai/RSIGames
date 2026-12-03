<div align="center">

# RSIGames-Play — An open-source framework for self-improving game agents

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

**English** · [简体中文](README.zh-CN.md)

</div>

![A character in blue and gold surrounded by game scenes](docs/media/rsigames-play-hero.png)

RSIGames-Play uses episode receipts to derive rules for the gameplay harness. The report from a separate Mario experiment describes how Astra revised a rule to remove a pause on an early platform. With DeepSeek making in-game decisions, the earlier checkpoint stopped at X=1825 on three starting timings. The later frozen checkpoint reached the flag on all three. [Rule versions, retests and replays](#retesting-frozen-rules)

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

### What’s available now?

- **Runnable framework.** Try the runtime, monitor and offline learning scripts with the sandbox, Taxi or a MiniGrid door-and-key environment. [Quick start](#quick-start)
- **Mario full-level benchmark.** Compare how far 15 models advance and how they score with and without the basic harness. Retests pair frozen rules from Astra and Neon with DeepSeek as the in-game model. [Full-level leaderboard](#mario-real-time-full-level-benchmark)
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

## Mario real-time full-level benchmark

These results come from a separate Mario experiment using `gameagent / learning-layer-v2`. Its SMB1 runner reads game state through `gym-super-mario-bros` and `nes-py`. The basic harness manages actions during play, and the learning layer revises rules between episodes. This repository publishes the run index, a score checker and selected videos. The original runner, harness, rule-revision code and frame-level logs await publication. The experiment reports paired replays and frozen retests. Counterexample narrowing and maintainer review in the framework diagram are unverified for these runs.

Each model starts at X=40 with one life to reach the flag at X=3161. The game runs at 45 frames per second. Both conditions use the same three starting timings. All 45 unaided runs ended at the first Goomba at X=315, worth 6.17 points. The records lack decision latency and the physics frame of the first effective input, so they cannot isolate response speed as the cause. With the basic harness, the 15 means ranged from 10.10 to 18.66, with no clears.

Open circles show individual runs and diamonds show three-run means. Three models averaged 15.71, 15.70 and 15.67. With only three runs each, small differences in the sorted means do not establish a reliable ranking.

![Mean basic-harness scores for all 15 models, with the unaided mean of 6.17 marked by a dashed line](docs/media/smb1-world-1-1/basic-harness-en.svg)

<details>
<summary>Mean scores, distances and individual runs for all 15 models</summary>

| Model | Basic harness mean | Mean furthest X | Seed scores (s1 / s2 / s3) |
| --- | ---: | ---: | --- |
| gemini-4-hydrogen | 18.66 | 872 | 19.3 / 18.5 / 18.3 |
| gemini-4-neon | 16.95 | 796 | 19.3 / 15.8 / 15.8 |
| gemini-4-carbon | 15.71 | 741 | 15.7 / 15.7 / 15.7 |
| gpt-6.2-astra | 15.70 | 740 | 15.3 / 16.1 / 15.7 |
| gpt-6.2-sol | 15.67 | 739 | 15.3 / 15.7 / 16.0 |
| gpt-6.1-terra | 14.50 | 687 | 12.5 / 15.3 / 15.7 |
| step-5 | 14.36 | 680 | 12.4 / 15.3 / 15.3 |
| kimi-k3.1-pro | 13.97 | 663 | 15.7 / 12.4 / 13.7 |
| deepseek-v4.1-flash-1017 | 13.19 | 628 | 8.9 / 15.4 / 15.3 |
| qwen4-max | 12.33 | 590 | 12.5 / 15.3 / 9.2 |
| grok-4.7 | 12.31 | 589 | 12.4 / 9.2 / 15.3 |
| claude-sonnet-5-5 | 11.69 | 561 | 13.7 / 12.5 / 8.9 |
| claude-opus-5-5 | 10.68 | 516 | 8.9 / 10.7 / 12.4 |
| glm-5.4-or | 10.25 | 497 | 9.5 / 8.9 / 12.4 |
| minimax-m3.1-flash | 10.10 | 490 | 8.9 / 8.9 / 12.4 |

In unaided play the model reads the current state and chooses one fixed-duration action. The basic harness hands control back at the first hazard and permits defensive moves in place while waiting for a decision. Its action history resets after each episode.

The three seeds use warm-ups of 11, 29 and 47 frames. Every unaided seed score rounds to 6.2. Scores are out of 100. An unfinished run earns 70 times its furthest valid progress fraction, capped at 69.9. A clear earns 80 points plus up to 5 for damage status and 15 for speed. The evaluation summary reports an operation log and a 30 fps recording for each of the 90 runs, with all recordings passing ffprobe checks.

</details>

### Retesting frozen rules

**With the same in-game model, `deepseek-v4.1-flash-1017`, the basic harness averaged 13.19 with 0/3 clears. With Astra’s rules after ten training episodes (v5), DeepSeek averaged 98.50 with 3/3 clears.** After five training episodes Neon’s rules averaged 67.09 and Astra’s 40.04, both with 0/3 clears. All checkpoints used the same three starting timings as the basic and unaided conditions. The 85.31-point difference includes the learning condition’s additional training budget.

![DeepSeek basic-harness baseline 13.19. Three same-world retests per frozen checkpoint. Five rounds of training yielded 67.09 and 0/3 clears for Neon, and 40.04 and 0/3 for Astra. Ten rounds yielded 98.50 and 3/3 for Astra.](docs/media/smb1-world-1-1/learning-layer-en.svg)

| Learning model | Training rounds · version | Same-world scores (s1 / s2 / s3) | Same-world clears | Cross-world zero-shot mean (2 runs) |
| --- | ---: | --- | ---: | ---: |
| DeepSeek basic harness (no learned rules) | 0 | 8.86 / 15.36 / 15.34 | 0/3 | Pending |
| gemini-4-neon | 5 · v4 | 67.24 / 67.02 / 67.02 | 0/3 | 19.91 |
| gpt-6.2-astra | 5 · v4 | 40.04 / 40.04 / 40.04 | 0/3 | 19.76 |
| gpt-6.2-astra | 10 · v5 | 98.50 / 98.50 / 98.50 | 3/3 | 19.76 |

The cross-world holdout used warm-ups of 13 and 37 frames. All three checkpoints failed to clear. A basic-harness DeepSeek run on each of those starts is still needed to determine the direction of any transfer effect.

### Replays and per-run scores

The final five seconds of the ten-round Astra checkpoint on seed s1 show the flagpole clear.

![Final segment of Astra’s same-world retest clear after ten training rounds](docs/media/smb1-world-1-1/astra-v5-flag-preview.gif)

| Comparison | Replays on the same starting seed, s1 (individual scores) |
| --- | --- |
| Astra plays in the first two clips. DeepSeek plays with Astra’s rules in the third. | [Unaided 6.17](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-bare-1-1-s1.mp4) · [Basic harness 15.34](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-basic-1-1-s1.mp4) · [10 training rounds 98.50](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-10-blind-1-1-s1.mp4) |
| Retest after 5 training rounds | [Neon 67.24](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/neon-learning-5-blind-1-1-s1.mp4) · [Astra 40.04](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-5-blind-1-1-s1.mp4) |
| Highest basic-harness mean | [Hydrogen 19.27](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/hydrogen-basic-1-1-s1.mp4) |

Astra first reached the flag in training round five (98.50 points). The frozen checkpoint then stopped at X=1825 on all three retest timings. Only the ten-round checkpoint cleared all three. The fifth training episode alone overstated the earlier rules’ reliability. [Training round five](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-5-training-1-1.mp4) · [Five-round retest on s1](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-5-blind-1-1-s1.mp4) · [Cross-world test of the ten-round checkpoint](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-10-blind-1-2-s1.mp4)

<details>
<summary>Training scores and frozen-checkpoint retests</summary>

![Astra scored 98.50 in training round five, averaged 40.04 on retest, and averaged 98.50 at the ten-round checkpoint.](docs/media/smb1-world-1-1/training-en.svg)

</details>

The index covers 120 runs, including 45 unaided runs, 45 basic-harness runs, 15 training episodes and 15 evaluations with frozen rules. It lists each score, furthest X and original MP4 SHA-256, with recordings for eight selected runs. [Per-run CSV](benchmarks/smb1-world-1-1/runs.csv)

[Score audit and field provenance](benchmarks/smb1-world-1-1/README.md) · [Historical smb1-v2 short tasks](benchmarks/smb1/README.md)

## Game references

The GIFs preview successful runs. The last column links to each candidate control interface and both recordings, with their outcomes and clip lengths.

<table width="100%">
  <thead><tr>
    <th scope="col">Game</th>
    <th scope="col">Clip</th>
    <th scope="col">Control interfaces and recorded outcomes</th>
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
      <img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" width="100%" alt="Two chefs working together">
    </td>
    <td width="36%">
      <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5.mp4">Success</a> · Two chefs scored 483 (16 s).<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5-failure.mp4">Failure</a> · Kitchen fire. Score −65 (16 s).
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

1. **Make the Mario benchmark independently reproducible.** Publish the original SMB1 runner and basic harness, frozen rules and revision code, starting save-state calibration and compressed frame-level logs. A third party should be able to replay a seed and its controller inputs and recover the furthest position, clear status and score.
2. **Retest at equal total budgets.** First run the missing DeepSeek basic-harness pair for the cross-world test. Then hold the in-game model fixed and match total episodes across conditions, including training and retries, with five evaluation runs per condition and scene. Vary save states, use at least two starts in each of three test scenarios, and report no-rule baselines, latency, first effective input and regressions. Repeat with another in-game model using the same Astra rules.
3. **Test whether the learning method improves across rounds.** Use failures and counterexamples from one round to revise how the next round proposes and filters rules. Compare each revision with a fixed extraction method on fresh held-out tasks at the same budget. Track rule versions, gains and regressions. [Learning design (中文)](docs/learning.md)
4. **Test rule transfer in a commercial game.** Start with Slay the Spire 2. Implement tasks with repeatable resets and automatic scoring, then test which rules transfer. For real-time games, add interruptible actions whose adapters report progress and the actual stopping position. [Game adapter plans (中文)](docs/games.md)

## Contributing

Contribute an adapter, calibrate a benchmark scene or propose a game. [Contribution guide](CONTRIBUTING.md)

<details>
<summary>Local tests (no model key required)</summary>

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python benchmarks/smb1-world-1-1/score.py
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v  # historical short tasks
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

</details>

## License and acknowledgements

[Apache License 2.0](LICENSE). [Dependency licenses](docs/licenses/). Thanks to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04).
