# RSIPlayGames

**English** · [简体中文](README.zh-CN.md)

**An open-source framework for game-playing agents that learn from past episodes.**

**Available in v0.1:** Taxi and MiniGrid gameplay, episode replay, LavaGap rule learning, and paired gameplay evaluation. Multi-generation recursive self-improvement (RSI) is on the [roadmap](#roadmap).

A gameplay agent chooses actions and checks what the game actually did. An offline learning workflow uses those records to extract rules, revise them against counterexamples, and test whether they hold on new maps.

[Replay offline (no API key)](#replay-offline) · [Play live (API key required)](#play-live) · [Architecture](#architecture) · [Model comparison](#model-comparison) · [Framework evaluation](#framework-evaluation) · [Build an adapter](#build-an-adapter) · [Roadmap](#roadmap) · [Games seeking adapters](#games-seeking-adapters) · [Contribute](#contribute)

<a id="框架分层"></a>

## Architecture

![RSIPlayGames v0.1 architecture. The Gameplay Agent records actions and receipts. The Learning Agent revises and tests rules offline. Reviewed rules can guide later decisions. The dashed loop for revising the extraction method is planned.](docs/media/architecture-en.svg)

| Module | How it works in v0.1 |
| --- | --- |
| Gameplay Agent · single episode | The adapter supplies game state and available actions. The strategy agent calls the LLM to choose an action while observation continues. Before submission, the runtime checks the session, state version and expiry. A game receipt confirms the outcome. |
| Learning Agent · across episodes | Offline scripts extract rules, revise them against counterexamples and retest them on unseen layouts. After maintainer review, the frozen rule can guide later decisions when its conditions match. |
| Paired evaluation | Run the same model on the same map with the same budget, with and without a frozen rule. Compare wins, lava deaths and native steps. |

[LavaGap evaluation](docs/lavagap-evaluation.md) · [Runtime design (中文)](DESIGN.md) · [Archived runs (中文)](docs/experiments.md) · [Architecture diagram (中文)](docs/media/rsiplaygames-v0.1-architecture.png)

## How the Learning Agent revises a rule

In one LavaGap episode, the agent moved forward onto an empty tile, then forward again into lava. The first move is a counterexample to “warn whenever the agent moves forward.” The offline learning script checks the tile before each recorded move and narrows the rule to **warn when moving forward into lava**.

![Replay of two forward moves from the same LavaGap episode, followed by the revised rule and its held-out evaluation.](docs/media/lavagap-replay-en.gif)

On 1,806 held-out actions, both rules detected all 47 immediate failures, while the revision reduced false alarms from 546 to 0. [Reproduce this example](docs/lavagap-evaluation.md)

## Model comparison

**Planned benchmark.** How often does each model win under the same conditions, and does a rule learned from earlier episodes help it win more often? MiniGrid LavaGap is the proposed first game. We can replay its maps and check each outcome directly in the game engine. We will select leading international and Chinese models available at the start of testing and publish their exact model IDs and test dates.

Planned model families are shown below. Each slot will hold a video or GIF from the tested version.

<table width="100%">
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Claude</strong><br>Anthropic</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>GPT</strong><br>OpenAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Gemini</strong><br>Google</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>DeepSeek</strong><br>DeepSeek</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Qwen</strong><br>Alibaba</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Kimi</strong><br>Moonshot AI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>GLM</strong><br>Z.ai (Zhipu AI)</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>MiniMax</strong><br>MiniMax</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Step</strong><br>StepFun</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Grok</strong><br>xAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Llama</strong><br>Meta</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
</table>

- **Match the conditions.** Use the same framework commit, maps, base prompt, action choices, step limit and time limit for every model.
- **Test the effect of experience.** For LavaGap, the proposed first round uses four held-out maps and three pairs per map (24 episodes per model). In each pair, both runs receive the adapter’s usual hints. One also receives the frozen rule. Each run starts a fresh session.
- **Publish the evidence.** For each model and condition, report wins out of episodes played, lava deaths and mean native steps. List timeouts and interrupted runs separately and link the per-episode records alongside the summary. [Paired gameplay runner](benchmarks/paired_play.py)

<a name="same-model-with-and-without-rsiplaygames"></a>

## Framework evaluation

**Planned benchmark.** In MiniGrid LavaGap, the same model will play each map from the same starting position in two configurations. The comparison will track which actions it chooses and how often it reaches the goal.

| Configuration | How the model interacts with the game |
| --- | --- |
| Direct model baseline | A minimal loop gives the model the visible state and available actions, submits its choice, and returns the game’s response. The model receives no cross-episode hints. |
| RSIPlayGames | The model chooses from the same actions. The runtime rechecks the choice before submission and confirms the outcome from the game receipt. The model receives a hint when the reviewed LavaGap rule matches the current state. |

Each episode starts in a fresh session. Each pair uses the same model version, sampling settings, map seed, initial heading, base prompt, visible game information, action choices, and step and time limits. Replays will align by game step so readers can see where the two runs diverge.

We will publish the framework commit and episode records, with wins out of episodes played, lava deaths, mean native steps, and timeouts for each configuration. Direct baseline runs will be collected separately. The existing runner measures the effect of experience hints within RSIPlayGames. [Paired gameplay runner](benchmarks/paired_play.py)

## Replay offline

Use Python 3.12 on macOS or Linux. After dependency installation, both commands run locally without a model account.

```sh
git clone https://github.com/Coolnextai/RSIPlayGames.git
cd RSIPlayGames
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/minigrid/requirements.txt
.venv/bin/python benchmarks/replay.py
.venv/bin/python benchmarks/learning.py --show-revision
```

Replay checks each archived action against the game engine’s state, reward and termination flags. The v0.1 archive contains **62 episodes and 1,050 native steps**. In the learning output, find `first_counterexample` for the step that challenges the original rule, then compare the `FP` column for `action_only` and `frozen_experience`.

## Play live

Start with the Python environment above, then install Node.js 24+ and npm. This path calls a model and requires an API key. The runtime defaults to DeepSeek’s `deepseek-flash`.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='your-api-key'

mkdir -p local
world=$(mktemp -d "$PWD/local/taxi.XXXXXX")
cp examples/taxi/episode.json "$world/episode.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter taxi
```

In a second terminal, run `.venv/bin/python monitor.py` from the project root. Open the local address it prints to inspect what the agent saw, which action it chose, and what the game confirmed. Press Ctrl+C in each terminal to stop. For another endpoint that supports streaming Chat Completions and tool calls, set `GAMEAGENT_API_KEY`, `GAMEAGENT_MODEL_URL`, and `GAMEAGENT_MODEL`. [Watch an archived Taxi run](docs/media/taxi-demo.gif) · [Runtime entry point](run.py)

Start each episode in a fresh state directory. To switch games, replace the source of the copy command below the directory setup and pass the corresponding adapter to the launcher. Keep the destination filename `episode.json`.

| Game | Source configuration | Adapter |
| --- | --- | --- |
| Taxi-v4 | `examples/taxi/episode.json` | `taxi` |
| MiniGrid DoorKey | `examples/minigrid/worlds/door-key-b.json` | `doorworld` |
| MiniGrid LavaGap with the frozen rule | `examples/minigrid/worlds/lava-gap-experience.json` | `doorworld` |

### Measure gameplay outcomes

With the live setup above, run one pair per map. Both arms receive the adapter’s usual action-effect hints. Only one arm also receives the frozen rule.

```sh
.venv/bin/python benchmarks/paired_play.py --seeds 1000 1001 1003 1004 --repeats 1 --steps 35 --seconds 180
```

This configuration calls the model for eight episodes. Each pair uses the same map, model and budget, with a fresh session for each episode. The runner prints its output directory. After all pairs complete, inspect `report.json` for wins, lava deaths and native steps. [Paired evaluation code](benchmarks/paired_play.py)

## Build an adapter

Create `adapters/<name>.py` and implement two functions. The sandbox shows the complete path from a starting position of 0 to a goal of 3. [Sandbox source](adapters/sandbox.py) · [Adapter protocol (中文)](docs/adapters.md)

| Function | Responsibility |
| --- | --- |
| `observe(root)` | Return the goal, visible state and available actions, together with session identity, state version and snapshot expiry. |
| `act(root, intent)` | Recheck that the intent is current, deduplicate its ID, submit the action and read back the actual game outcome. |

After the live setup, try the sandbox in its own directory. Omitting `GAMEAGENT_ROOT` uses the repository’s `state/` directory, and a subsequent run can pick up an already completed task.

```sh
mkdir -p local
world=$(mktemp -d "$PWD/local/sandbox.XXXXXX")
cp state/fixture.json "$world/fixture.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter sandbox
```

For learning or evaluation, also define reproducible starts, an outcome metric and independent retest tasks. The shipped extractor is specific to LavaGap. Each new game needs rules tied to its own observations and outcomes.

## Roadmap

- [x] Single-episode runtime with observation, action validation, game receipts and crash reconciliation.
- [x] Step-by-step replay of archived episodes in CI.
- [x] Offline LavaGap rule extraction, frozen evaluation and a paired gameplay runner.
- [ ] Multi-generation RSI using evaluation feedback to automatically revise how rules are extracted or selected.
- [ ] First commercial-game adapter, with a turn-based game as the initial target.
- [ ] Windows support and remote adapters.

## Games seeking adapters

These seven games are proposed integrations. Each card lists a task and links to a third-party control project where available. The GTA VI artwork comes from Rockstar Games and the other covers from Steam. Gameplay footage will follow as adapters become available.

Most of these games run on Windows, while v0.1 supports macOS and Linux. A turn-based game such as Slay the Spire 2 is a practical first target. For real-time games, an adapter can expose longer actions such as driving to a checkpoint and let the agent reassess progress along the way. [Latency measurements and run records (中文)](docs/experiments.md)

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA V</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/271590/header.jpg" alt="GTA V cover art" width="100%">
      <p><strong>Proposed task</strong> · Drive to a checkpoint and compare arrival rates on new routes.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/scripthookvdotnet/scripthookvdotnet/tree/main/source/scripting_v3/GTA">ScriptHookVDotNet</a> (zlib)<br>Read the player’s position and send movement and driving inputs through .NET scripts in PC single-player mode.</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA VI</strong></p>
      <img src="https://www.rockstargames.com/VI/_next/static/media/meta.0t8ty~nlmxq2s.jpg?6wC5t2qhtJZtllO-YhLcO" alt="Grand Theft Auto VI official artwork" width="100%">
      <p><strong>Proposed task</strong> · Drive to a waypoint and measure arrival rate and travel time across routes.<br>Gameplay video pending</p>
      <p>Control interface to be evaluated · <a href="https://www.rockstargames.com/VI">Official game page</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Cyberpunk 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 cover art" width="100%">
      <p><strong>Proposed task</strong> · Walk to a mission marker and measure detour distance and travel time.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP / CETBridge</a> (MIT)<br>Use Cyber Engine Tweaks to read player position, health and inventory, or move the player to specific coordinates.</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>Red Dead Redemption 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 cover art" width="100%">
      <p><strong>Proposed task</strong> · Ride to a waypoint and compare arrival rates from different starting positions.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle</a> (MIT)<br>Choose actions from game frames and use keyboard and mouse inputs to move, mount and dismount.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Dave the Diver</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="Dave the Diver cover art" width="100%">
      <p><strong>Proposed task</strong> · Return to the surface before oxygen runs out and record the safe-return rate.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a> (MIT)<br>This local co-op mod in development maps a second controller to swimming, dashing and firing a harpoon.</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>Slay the Spire 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 cover art" width="100%">
      <p><strong>Proposed task</strong> · Choose a card sequence and compare combat win rates across encounters.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a> (MIT)<br>Read the current run and use MCP to play cards, select rewards and choose a route.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Overcooked! 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 cover art" width="100%">
      <p><strong>Proposed task</strong> · Coordinate two cooks to serve orders on time and compare completion rates in new kitchens.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef plugin</a> (MIT)<br>Read the kitchen state and control the second chef with a virtual gamepad.</p>
    </td>
  </tr>
</table>

## Contribute

Start with one verifiable task. For Overcooked! 2, for example, read the current order, submit a delivery, and record whether the game accepted it before the timer ran out. Include the control interface and license, launch command, one action and its receipt, and the condition for success on a fresh task. [Propose an adapter](https://github.com/Coolnextai/RSIPlayGames/issues/new?template=game-adapter.md) · [Report a reproducibility issue](https://github.com/Coolnextai/RSIPlayGames/issues/new?template=reproduction.md) · [Open a draft pull request](https://github.com/Coolnextai/RSIPlayGames/compare)

Run the local checks from the project root after the Python setup. Tests use a simulated model and require no API key.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

## License

[Apache License 2.0](LICENSE). The demos use [Gymnasium](docs/licenses/gymnasium.txt) and [MiniGrid](docs/licenses/minigrid.txt). Third-party control projects have their own licenses.

<a id="特别鸣谢"></a>

## Special thanks

Thank you to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04) for their participation and support.
