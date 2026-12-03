<div align="center">

# RSIGames-Play

**An open-source framework for research on recursive self-improvement (RSI) in game-playing agents.**

Agents learn from completed episodes, test lessons on unfamiliar layouts and try new strategies when earlier ones fail.

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

**English** · [简体中文](README.zh-CN.md) · [Quick start](#quick-start) · [Mario benchmark smb1-v2](#mario-benchmark-smb1-v2) · [Game references](#game-references) · [Build an adapter](#build-an-adapter)

</div>

![RSIGames-Play architecture](docs/media/rsi-framework-blue.svg)

- **Within an episode**, the model selects an available action. The runtime checks the session and state revision before dispatch and reads the game’s receipt.
- **Across episodes**, the learning agent extracts rules from replays, revises them against counterexamples and tests them on unseen layouts. Reviewed rules can guide future decisions when their conditions match.

## Quick start

With Git and Python 3.12, verify the archived games offline.

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

`Verified 62 episodes, 1050 native steps.`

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

On macOS or Linux, install Node.js 24+ and set `DEEPSEEK_API_KEY` in your shell. The default model is `deepseek-flash`.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python run.py --adapter sandbox --fresh
```

Run `.venv/bin/python monitor.py` in another terminal to inspect observations, actions and receipts. For another streaming Chat Completions provider with tool calls, set `GAMEAGENT_API_KEY`, `GAMEAGENT_MODEL_URL` and `GAMEAGENT_MODEL`.

## Build an adapter

Create `adapters/<name>.py` and implement two functions. The sandbox shows the complete path from a starting position of 0 to a goal of 3. [Sandbox source](adapters/sandbox.py) · [Adapter protocol (中文)](docs/adapters.md)

| Function | Responsibility |
| --- | --- |
| `observe(root)` | Return the goal, visible state and available actions, together with session identity, state version and snapshot expiry. |
| `act(root, intent)` | Recheck that the intent is current, deduplicate its ID, submit the action and read back the actual game outcome. |

For evaluation, define reproducible starts, a verifiable success criterion, and holdout tasks. Each new game needs rules tied to its own observations and outcomes.

## Mario benchmark smb1-v2

### Single-attempt results

Each of the 15 models tried every public task once. gpt-6.2-astra and gemini-4-neon both passed 13 of 20 tasks, with mean progress of 69.2% and 66.7%, respectively. Progress includes partial credit.

![Tasks passed and mean progress for all 15 models on a single attempt](docs/media/smb1-v2/single-attempt.svg)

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

### Where the harness matched or improved on bare retries

The top five single-attempt models ran the retry comparison. With up to three attempts per task, two passed more tasks with the harness than with bare best-of-three, and one tied. Four of gpt-6.2-astra’s five additional passes were planning tasks. [Results for all five models](benchmarks/smb1/README.md#结果)

![At the same retry limit, Astra gained five tasks, Carbon gained one, and Terra tied](docs/media/smb1-v2/harness-matches-or-beats-bare.svg)

<details>
<summary>Scores for the three selected models</summary>

| Model | Bare@1 | Bare Best-of-3 | Harness (up to 3) | Harness vs. Best-of-3 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13/20 | 13/20 | 18/20 | +5 |
| gemini-4-carbon | 12/20 | 16/20 | 17/20 | +1 |
| gpt-6.1-terra | 12/20 | 14/20 | 14/20 | 0 |

</details>

**H02 hazard avoidance** · gpt-6.1-terra must pass the enemy unhurt from the same start. The bare run fails on the left. The harness succeeds on the right.

![H02 · gpt-6.1-terra](docs/media/smb1-v2/gpt-6.1-terra-H02-comparison-a1.gif)

[Tasks, scoring, raw records and replays](benchmarks/smb1/README.md)

## Game references

The GIFs show successful runs. The last column links to a candidate control interface and reports what happened in the success and failure recordings. Times are clip lengths.

<table width="100%">
  <thead><tr>
    <th scope="col">Game</th>
    <th scope="col">Clip</th>
    <th scope="col">Control reference and recorded outcomes</th>
  </tr></thead>
  <tbody>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/slay-the-spire-2.jpg" width="144" alt=""><br>
      <strong>Slay the Spire 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/slay-the-spire-2-floor-33-preview.gif" width="100%" alt="Defeating the floor 33 boss">
    </td>
    <td width="36%">
      <a href="https://github.com/LightEnding/autoSpire">autoSpire</a><br>
      Success · Floor 33 boss defeated. Card reward shown (26 s).<br>
      Failure · Defeated on floor 48 (28 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/overcooked-2.jpg" width="144" alt=""><br>
      <strong>Overcooked! 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" width="100%" alt="Two chefs completing level 2-5">
    </td>
    <td width="36%">
      <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef</a><br>
      Success · Two chefs scored 483 on level 2-5 (16 s).<br>
      Failure · Kitchen fire on 2-5. Score −65 (16 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/dave-the-diver.jpg" width="144" alt=""><br>
      <strong>Dave the Diver</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/dave-the-diver-fishing-preview.gif" width="100%" alt="Catching a large fish underwater">
    </td>
    <td width="36%">
      <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a><br>
      Success · Caught a large fish (12 s).<br>
      Failure · Ran out of oxygen during the dive (24 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/gta-v.jpg" width="144" alt=""><br>
      <strong>GTA V</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/gta-v-crystal-maze-preview.gif" width="100%" alt="Completing Crystal Maze">
    </td>
    <td width="36%">
      <a href="https://github.com/scripthookvdotnet/scripthookvdotnet">Script&#8203;HookV&#8203;DotNet</a><br>
      Success · Crystal Maze mission passed (43 s).<br>
      Failure · Character died on the same mission (39 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/rdr2.jpg" width="144" alt=""><br>
      <strong>Red Dead Redemption 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/rdr2-train-jump-preview.gif" width="100%" alt="Jumping onto a moving train">
    </td>
    <td width="36%">
      <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a><br>
      Success · Jumped from the ridge onto the moving train (30 s).<br>
      Failure · Missed the train from the same ridge (28 s).
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/cyberpunk-2077.jpg" width="144" alt=""><br>
      <strong>Cyberpunk 2077</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif" width="100%" alt="Walking to Lizzie’s Bar">
    </td>
    <td width="36%">
      <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a><br>
      Success · Reached Lizzie’s Bar on foot after leaving the car (43 s).<br>
      Failure · Crashed and died en route by car (30 s).
    </td>
  </tr>
  </tbody>
</table>

Slay the Spire 2 is the first adapter planned among these six commercial games. For the 20 Super Mario Bros. tasks and frame-level records, see the [smb1-v2 benchmark](benchmarks/smb1/README.md).

Ranked tasks need a programmable reset, machine-readable success, a pinned version and independent reproduction. Commercial demonstrations have their own track. [Full game reference](docs/games.md)

## Roadmap

- **Framework** · Measure the effect of reviewed experience on fresh layouts, including regressions.
- **Evaluation** · Build fresh held-out scenes, baseline anchors, five runs per task, clustered intervals and controller replay verification for v3. Full levels and a real-time track follow.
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
