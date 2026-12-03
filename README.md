<div align="center">

# RSIGames-Play — An open-source framework for self-improving game agents

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

**English** · [简体中文](README.zh-CN.md)

</div>

![A character in blue and gold surrounded by game scenes](docs/media/rsigames-play-hero.png)

RSIGames-Play pairs each action a model chooses with the outcome the game reports. The learning layer derives conditional rules from failures and checks them against successful runs. Once a rule is frozen, paired runs with hints enabled and disabled can test whether it helps the model complete a task at the same budget. [Learning design (中文)](docs/learning.md)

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
- **Learning example.** Use recorded MiniGrid runs to extract a rule, narrow its conditions with counterexamples and check where the frozen rule gives correct or false warnings. [Run the example (中文)](docs/learning.md)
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

1. **Make a task independently reproducible.** Publish the runner and adapter versions, initial state, model inputs, action log and success criteria. Replaying the recorded actions should reproduce the final state and score.
2. **Compare three configurations at equal budgets.** Fix the in-game model and task, then run the unaided model, the basic harness and the harness with frozen rules from the same starting state. Count training and retries in the total budget. Report completion rates, action costs and tasks where performance regresses.
3. **Test whether the learning method improves across rounds.** Use failures and counterexamples from one round to revise how the next round proposes and filters rules. Compare each revision with a fixed extraction method on fresh held-out tasks at the same budget. Track rule versions, gains and regressions. [Learning design (中文)](docs/learning.md)
4. **Test rule transfer in a commercial game.** Start with Slay the Spire 2. Implement tasks with repeatable resets and automatic scoring, then test which rules transfer. For real-time games, add interruptible actions whose adapters report progress and the actual stopping position. [Game adapter plans (中文)](docs/games.md)

## Contributing

Contribute an adapter, calibrate a benchmark scene or propose a game. [Contribution guide](CONTRIBUTING.md)

<details>
<summary>Local tests (no model key required)</summary>

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v  # historical short tasks
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

</details>

## License and acknowledgements

[Apache License 2.0](LICENSE). [Dependency licenses](docs/licenses/). Thanks to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04).
