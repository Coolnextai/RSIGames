# RSIGames-Play

**English** · [简体中文](README.zh-CN.md)

**An open-source framework for research on recursive self-improvement (RSI) in game-playing agents.**

Our goal is to give game-playing agents the ability to learn independently and keep improving as they play. An agent should learn from each success and failure, recognize which lessons still apply in an unfamiliar situation, and try a new approach when an old strategy breaks down.

<a id="框架分层"></a>

## Architecture

![A game-playing agent framework for recursive self-improvement (RSI). The gameplay agent selects actions. The learning agent derives rules from replays for maintainer review and reuse. The dashed loop shows the RSI design goal: use evaluations to revise the learning method, test it against the old method on new tasks, and carry verified improvements into the next round.](docs/media/architecture-en.svg)

| Module | How it works in v0.1 |
| --- | --- |
| Gameplay Agent · single episode | The adapter supplies game state and available actions. The strategy agent calls the LLM to choose an action while observation continues. Before submission, the runtime checks the session, state version and expiry. A game receipt confirms the outcome. |
| Learning Agent · across episodes | Offline scripts extract rules, revise them against counterexamples and retest them on unseen layouts. After maintainer review, the frozen rule can guide later decisions when its conditions match. |

## Replay offline

Install Git and Python 3.12, then run the commands for your operating system to replay the archived episodes offline. No model account is required.

**Windows PowerShell**

```powershell
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe benchmarks/replay.py
```

**macOS / Linux**

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

Replay checks the game state, reward, and termination flags after each action. A successful run on the current archive ends with `Verified 62 episodes, 1050 native steps.`

## Play live

For live play on macOS or Linux, start with the Python environment above, then install Node.js 24+ and npm. This path calls a model and requires an API key. The runtime defaults to DeepSeek’s `deepseek-flash`.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='your-api-key'

mkdir -p local
world=$(mktemp -d "$PWD/local/sandbox.XXXXXX")
cp state/fixture.json "$world/fixture.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter sandbox
```

In a second terminal, run `.venv/bin/python monitor.py` from the project root. Open the local address it prints to inspect what the agent saw, which action it chose, and what the game confirmed. Press Ctrl+C in each terminal to stop. For another endpoint that supports streaming Chat Completions and tool calls, set `GAMEAGENT_API_KEY`, `GAMEAGENT_MODEL_URL`, and `GAMEAGENT_MODEL`. [Runtime entry point](run.py)

The sandbox task is to move from position 0 to position 3. Start each episode in a fresh state directory. Reusing the directory resumes the previous episode.

## Build an adapter

Create `adapters/<name>.py` and implement two functions. The sandbox shows the complete path from a starting position of 0 to a goal of 3. [Sandbox source](adapters/sandbox.py) · [Adapter protocol (中文)](docs/adapters.md)

| Function | Responsibility |
| --- | --- |
| `observe(root)` | Return the goal, visible state and available actions, together with session identity, state version and snapshot expiry. |
| `act(root, intent)` | Recheck that the intent is current, deduplicate its ID, submit the action and read back the actual game outcome. |

For evaluation, define reproducible starts, a verifiable success criterion, and holdout tasks. Each new game needs rules tied to its own observations and outcomes.

<a id="evaluation"></a>

## Model comparison

On 2026-12-02, 15 models each made one unassisted attempt on 20 short Super Mario Bros. tasks from `smb1-v2`. The tasks cover jumping, hazard avoidance, instruction following, planning and recovery. Full-level clears are excluded. Each model sees the last four marked frames, a Chinese instruction and its previous input, then chooses buttons to hold for 4, 8, 12, 16, 20 or 24 frames.

![All 15 models ordered by tasks passed in one attempt. The full scores are in the table below.](docs/media/smb1-v2/single-attempt-ranking-en.png)

**gpt-6.2-astra and gemini-4-neon tied at 13/20.** Astra solved none of the four planning tasks and Neon solved two.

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

Tasks passed counts fully completed objectives. Mean progress averages all 20 task scores and includes partial credit.

</details>

### Single-attempt replays

One successful task per model, in chart order. Select a preview to open the full MP4.

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.2-astra</strong><br>
      <a href="docs/media/smb1-v2/gpt-6.2-astra-G01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gpt-6.2-astra-G01-preview.gif" alt="gpt-6.2-astra · G01 · Reach the line without collecting the marked coin. Passed." width="224"></a><br>
      G01 · Instruction following<br>
      <a href="docs/media/smb1-v2/gpt-6.2-astra-G01-bare-r1.mp4?raw=true">Reach the line without collecting the marked coin. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-neon</strong><br>
      <a href="docs/media/smb1-v2/gemini-4-neon-P03-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gemini-4-neon-P03-preview.gif" alt="gemini-4-neon · P03 · Hit the marked block, get the mushroom and reach the line while powered up. Passed." width="224"></a><br>
      P03 · Planning<br>
      <a href="docs/media/smb1-v2/gemini-4-neon-P03-bare-r1.mp4?raw=true">Hit the marked block, get the mushroom and reach the line while powered up. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.2-sol</strong><br>
      <a href="docs/media/smb1-v2/gpt-6.2-sol-R01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gpt-6.2-sol-R01-preview.gif" alt="gpt-6.2-sol · R01 · Cross the line without losing a life. Passed." width="224"></a><br>
      R01 · Recovery<br>
      <a href="docs/media/smb1-v2/gpt-6.2-sol-R01-bare-r1.mp4?raw=true">Cross the line without losing a life. Passed.</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-carbon</strong><br>
      <a href="docs/media/smb1-v2/gemini-4-carbon-G01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gemini-4-carbon-G01-preview.gif" alt="gemini-4-carbon · G01 · Reach the line without collecting the marked coin. Passed." width="224"></a><br>
      G01 · Instruction following<br>
      <a href="docs/media/smb1-v2/gemini-4-carbon-G01-bare-r1.mp4?raw=true">Reach the line without collecting the marked coin. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.1-terra</strong><br>
      <a href="docs/media/smb1-v2/gpt-6.1-terra-P01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gpt-6.1-terra-P01-preview.gif" alt="gpt-6.1-terra · P01 · Hit the marked block, get the mushroom and reach the line while powered up. Passed." width="224"></a><br>
      P01 · Planning<br>
      <a href="docs/media/smb1-v2/gpt-6.1-terra-P01-bare-r1.mp4?raw=true">Hit the marked block, get the mushroom and reach the line while powered up. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-hydrogen</strong><br>
      <a href="docs/media/smb1-v2/gemini-4-hydrogen-P02-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gemini-4-hydrogen-P02-preview.gif" alt="gemini-4-hydrogen · P02 · Hit the marked block, get the mushroom and reach the line while powered up. Passed." width="224"></a><br>
      P02 · Planning<br>
      <a href="docs/media/smb1-v2/gemini-4-hydrogen-P02-bare-r1.mp4?raw=true">Hit the marked block, get the mushroom and reach the line while powered up. Passed.</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>kimi-k3.1-pro</strong><br>
      <a href="docs/media/smb1-v2/kimi-k3.1-pro-H04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/kimi-k3.1-pro-H04-preview.gif" alt="kimi-k3.1-pro · H04 · Pass the enemies and reach the line without taking damage. Passed." width="224"></a><br>
      H04 · Hazard avoidance<br>
      <a href="docs/media/smb1-v2/kimi-k3.1-pro-H04-bare-r1.mp4?raw=true">Pass the enemies and reach the line without taking damage. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>claude-opus-5-5</strong><br>
      <a href="docs/media/smb1-v2/claude-opus-5-5-H03-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/claude-opus-5-5-H03-preview.gif" alt="claude-opus-5-5 · H03 · Pass the enemies and reach the line without taking damage. Passed." width="224"></a><br>
      H03 · Hazard avoidance<br>
      <a href="docs/media/smb1-v2/claude-opus-5-5-H03-bare-r1.mp4?raw=true">Pass the enemies and reach the line without taking damage. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>glm-5.4-or</strong><br>
      <a href="docs/media/smb1-v2/glm-5.4-or-H04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/glm-5.4-or-H04-preview.gif" alt="glm-5.4-or · H04 · Pass the enemies and reach the line without taking damage. Passed." width="224"></a><br>
      H04 · Hazard avoidance<br>
      <a href="docs/media/smb1-v2/glm-5.4-or-H04-bare-r1.mp4?raw=true">Pass the enemies and reach the line without taking damage. Passed.</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>grok-4.7</strong><br>
      <a href="docs/media/smb1-v2/grok-4.7-G01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/grok-4.7-G01-preview.gif" alt="grok-4.7 · G01 · Reach the line without collecting the marked coin. Passed." width="224"></a><br>
      G01 · Instruction following<br>
      <a href="docs/media/smb1-v2/grok-4.7-G01-bare-r1.mp4?raw=true">Reach the line without collecting the marked coin. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>minimax-m3.1-flash</strong><br>
      <a href="docs/media/smb1-v2/minimax-m3.1-flash-H04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/minimax-m3.1-flash-H04-preview.gif" alt="minimax-m3.1-flash · H04 · Pass the enemies and reach the line without taking damage. Passed." width="224"></a><br>
      H04 · Hazard avoidance<br>
      <a href="docs/media/smb1-v2/minimax-m3.1-flash-H04-bare-r1.mp4?raw=true">Pass the enemies and reach the line without taking damage. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>qwen4-max</strong><br>
      <a href="docs/media/smb1-v2/qwen4-max-J02-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/qwen4-max-J02-preview.gif" alt="qwen4-max · J02 · Jump the gap and stand still in the marked landing zone. Passed." width="224"></a><br>
      J02 · Jumping<br>
      <a href="docs/media/smb1-v2/qwen4-max-J02-bare-r1.mp4?raw=true">Jump the gap and stand still in the marked landing zone. Passed.</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>claude-sonnet-5-5</strong><br>
      <a href="docs/media/smb1-v2/claude-sonnet-5-5-J02-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/claude-sonnet-5-5-J02-preview.gif" alt="claude-sonnet-5-5 · J02 · Jump the gap and stand still in the marked landing zone. Passed." width="224"></a><br>
      J02 · Jumping<br>
      <a href="docs/media/smb1-v2/claude-sonnet-5-5-J02-bare-r1.mp4?raw=true">Jump the gap and stand still in the marked landing zone. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>deepseek-v4.1-flash-1017</strong><br>
      <a href="docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-preview.gif" alt="deepseek-v4.1-flash-1017 · J04 · Jump onto the marked platform and stand still. Passed." width="224"></a><br>
      J04 · Jumping<br>
      <a href="docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-bare-r1.mp4?raw=true">Jump onto the marked platform and stand still. Passed.</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>step-5</strong><br>
      <a href="docs/media/smb1-v2/step-5-H01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/step-5-H01-preview.gif" alt="step-5 · H01 · Get past the enemy and reach the line without taking damage. Passed." width="224"></a><br>
      H01 · Hazard avoidance<br>
      <a href="docs/media/smb1-v2/step-5-H01-bare-r1.mp4?raw=true">Get past the enemy and reach the line without taking damage. Passed.</a>
    </td>
  </tr>
</table>

<a name="same-model-with-and-without-rsiplaygames"></a>

## Framework evaluation

The top five single-attempt models ran the same 20 tasks under three conditions. Bare Best-of-3 retries independently after a failed first attempt. The visual harness adds subgoals, stall checks and reflection on failure frames. Both retry conditions allow up to three attempts per task, using the same pixel observations, buttons and hold durations. Scores count tasks passed.

![Tasks passed by the top five models with Bare@1, Bare Best-of-3 and Harness. The table below lists the values.](docs/media/smb1-v2/top5-tasks-passed-en.png)

| Model | Bare@1 | Bare Best-of-3 | Harness (up to 3) | Harness vs. Best-of-3 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13/20 | 13/20 | 18/20 | +5 |
| gemini-4-neon | 13/20 | 18/20 | 16/20 | -2 |
| gpt-6.2-sol | 12/20 | 16/20 | 12/20 | -4 |
| gemini-4-carbon | 12/20 | 16/20 | 17/20 | +1 |
| gpt-6.1-terra | 12/20 | 14/20 | 14/20 | 0 |

With the same attempt limit, Astra solved five more tasks with the harness, including all four planning tasks. Sol solved four more tasks with independent retries.

### Top 5 paired replays

Each model is shown on a task with different outcomes across the two conditions. Bare Best-of-3 is on the left and Harness on the right. Each pair starts together on the same numbered attempt. The shorter replay holds its final frame.

**gpt-6.2-astra**

![P03, attempt 2. Bare on the left (failed), Harness on the right (passed).](docs/media/smb1-v2/gpt-6.2-astra-P03-comparison-a2.gif)

**P03 Planning · attempt 2** · Hit the marked block, collect the mushroom and reach the line powered up.

Full MP4 · [Left · Bare (failed)](docs/media/smb1-v2/gpt-6.2-astra-P03-bare-bo3-a2.mp4?raw=true) · [Right · Harness (passed)](docs/media/smb1-v2/gpt-6.2-astra-P03-harness-a2.mp4?raw=true)

**gemini-4-neon**

![R04, attempt 3. Bare on the left (passed), Harness on the right (failed).](docs/media/smb1-v2/gemini-4-neon-R04-comparison-a3.gif)

**R04 Recovery · attempt 3** · Recover from a slow start and cross the line without losing a life.

Full MP4 · [Left · Bare (passed)](docs/media/smb1-v2/gemini-4-neon-R04-bare-bo3-a3.mp4?raw=true) · [Right · Harness (failed)](docs/media/smb1-v2/gemini-4-neon-R04-harness-a3.mp4?raw=true)

**gpt-6.2-sol**

![P02, attempt 2. Bare on the left (passed), Harness on the right (frame budget exhausted).](docs/media/smb1-v2/gpt-6.2-sol-P02-comparison-a2.gif)

**P02 Planning · attempt 2** · Hit the marked block, collect the mushroom and reach the line powered up.

Full MP4 · [Left · Bare (passed)](docs/media/smb1-v2/gpt-6.2-sol-P02-bare-bo3-a2.mp4?raw=true) · [Right · Harness (frame budget exhausted)](docs/media/smb1-v2/gpt-6.2-sol-P02-harness-a2.mp4?raw=true)

**gemini-4-carbon**

![G02, attempt 3. Bare on the left (failed), Harness on the right (passed).](docs/media/smb1-v2/gemini-4-carbon-G02-comparison-a3.gif)

**G02 Instruction following · attempt 3** · Collect the marked coin before reaching the line.

Full MP4 · [Left · Bare (failed)](docs/media/smb1-v2/gemini-4-carbon-G02-bare-bo3-a3.mp4?raw=true) · [Right · Harness (passed)](docs/media/smb1-v2/gemini-4-carbon-G02-harness-a3.mp4?raw=true)

**gpt-6.1-terra**

![H02, attempt 1. Bare on the left (failed), Harness on the right (passed).](docs/media/smb1-v2/gpt-6.1-terra-H02-comparison-a1.gif)

**H02 Hazard avoidance · attempt 1** · Get past the nearby enemy and reach the line without taking damage.

Full MP4 · [Left · Bare (failed)](docs/media/smb1-v2/gpt-6.1-terra-H02-bare-bo3-a1.mp4?raw=true) · [Right · Harness (passed)](docs/media/smb1-v2/gpt-6.1-terra-H02-harness-a1.mp4?raw=true)

[General scoring and comparison protocol (中文)](docs/evaluation.md)

## Games seeking adapters

These seven games are proposed integrations. Six games include GIF previews of successful runs. Select a preview or replay title to watch the full MP4. The GTA VI artwork is from Rockstar Games and the other covers are from Steam.

Most of these games run on Windows, while v0.1 supports macOS and Linux. A turn-based game such as Slay the Spire 2 is a practical first target. For real-time games, an adapter can expose longer actions such as driving to a checkpoint and let the agent reassess progress along the way. [Latency measurements and run records (中文)](docs/experiments.md)

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA V</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/271590/header.jpg" alt="GTA V cover art" width="100%">
      <p><a href="docs/media/game-cases/gta-v-crystal-maze.mp4?raw=true"><img src="docs/media/game-cases/gta-v-crystal-maze-preview.gif" alt="Completed the Crystal Maze mission" width="100%"></a><br><a href="docs/media/game-cases/gta-v-crystal-maze.mp4?raw=true">Completed the Crystal Maze mission (43s)</a></p>
      <p>Third-party control reference · <a href="https://github.com/scripthookvdotnet/scripthookvdotnet/tree/main/source/scripting_v3/GTA">ScriptHookVDotNet</a> (zlib)</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA VI</strong></p>
      <img src="https://www.rockstargames.com/VI/_next/static/media/meta.0t8ty~nlmxq2s.jpg?6wC5t2qhtJZtllO-YhLcO" alt="Grand Theft Auto VI official artwork" width="100%">
      <p>Gameplay video pending</p>
      <p>Control interface to be evaluated · <a href="https://www.rockstargames.com/VI">Official game page</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Cyberpunk 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 cover art" width="100%">
      <p><a href="docs/media/game-cases/cyberpunk-2077-lizzies-bar.mp4?raw=true"><img src="docs/media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif" alt="Reached the entrance to Lizzie’s Bar on foot" width="100%"></a><br><a href="docs/media/game-cases/cyberpunk-2077-lizzies-bar.mp4?raw=true">Reached the entrance to Lizzie’s Bar on foot (43s)</a></p>
      <p>Third-party control reference · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP / CETBridge</a> (MIT)</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>Red Dead Redemption 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 cover art" width="100%">
      <p><a href="docs/media/game-cases/rdr2-train-jump.mp4?raw=true"><img src="docs/media/game-cases/rdr2-train-jump-preview.gif" alt="Jumped from the ridge onto the moving train" width="100%"></a><br><a href="docs/media/game-cases/rdr2-train-jump.mp4?raw=true">Jumped from the ridge onto the moving train (30s)</a></p>
      <p>Third-party control reference · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle</a> (MIT)</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Dave the Diver</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="Dave the Diver cover art" width="100%">
      <p><a href="docs/media/game-cases/dave-the-diver-fishing.mp4?raw=true"><img src="docs/media/game-cases/dave-the-diver-fishing-preview.gif" alt="Caught a large fish underwater" width="100%"></a><br><a href="docs/media/game-cases/dave-the-diver-fishing.mp4?raw=true">Caught a large fish underwater (12s)</a></p>
      <p>Third-party control reference · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a> (MIT)</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>Slay the Spire 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 cover art" width="100%">
      <p><a href="docs/media/game-cases/slay-the-spire-2-floor-33.mp4?raw=true"><img src="docs/media/game-cases/slay-the-spire-2-floor-33-preview.gif" alt="Defeated the floor 33 boss and earned a card reward" width="100%"></a><br><a href="docs/media/game-cases/slay-the-spire-2-floor-33.mp4?raw=true">Defeated the floor 33 boss and earned a card reward (26s)</a></p>
      <p>Third-party control reference · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a> (MIT)</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Overcooked! 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 cover art" width="100%">
      <p><a href="docs/media/game-cases/overcooked-2-level-2-5.mp4?raw=true"><img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" alt="Scored 483 points in level 2-5 with two cooks" width="100%"></a><br><a href="docs/media/game-cases/overcooked-2-level-2-5.mp4?raw=true">Scored 483 points in level 2-5 with two cooks (16s)</a></p>
      <p>Third-party control reference · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef plugin</a> (MIT)</p>
    </td>
  </tr>
</table>

## Contribute

Start with one verifiable task. For Overcooked! 2, for example, read the current order, submit a delivery, and record whether the game accepted it before the timer ran out. Include the control interface and license, launch command, one action and its receipt, and the condition for success on a fresh task. [Open a draft pull request](https://github.com/Coolnextai/RSIGames-Play/compare)

Run the local checks from the project root after the Python setup. Tests use a simulated model and require no API key.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

## License

[Apache License 2.0](LICENSE). See the [license directory](docs/licenses/) for dependency notices. Third-party control projects have their own licenses.

<a id="特别鸣谢"></a>

## Special thanks

Thank you to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04) for their participation and support.
