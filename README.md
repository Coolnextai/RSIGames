# RSIGames-Play

**English** · [简体中文](README.zh-CN.md)

**An open-source framework for research on recursive self-improvement (RSI) in game-playing agents.**

Our goal is to give game-playing agents the ability to learn independently and keep improving as they play. An agent should learn from each success and failure, recognize which lessons still apply in an unfamiliar situation, and try a new approach when an old strategy breaks down.

Version 0.1 extracts rules from recorded play, revises them using counterexamples, and tests them on unseen layouts. You can also compare play with and without those rules as hints, keeping the model, starting state, and budget fixed. The next step is for the agent to revise how it extracts and selects rules, then test how well the revised method learns on fresh tasks. [Roadmap](#roadmap)

### When does a lesson from one map hold on another?

In MiniGrid LavaGap, stepping forward into lava ends the episode. Yet across 12 archived episodes from one starting seed, the agent also stepped forward 154 times without an immediate loss. Those counterexamples narrow the warning to forward steps with lava directly ahead.

Both rules were frozen and scored on the same 1,806 actions across 14 unseen layouts (53 seeds). Both caught all 47 immediate losses. The difference was how often they warned on other actions.

| Warn when the agent… | Immediate losses detected | False alarms |
| --- | ---: | ---: |
| Steps forward | 47 / 47 | 546 |
| Steps forward with lava directly ahead | 47 / 47 | 0 |

The adapter’s built-in hazard check also recorded zero false alarms and zero missed losses on these actions. This experiment measures single-step risk. To test whether the hint helps a model finish an episode, run paired games with the hint enabled and disabled. [Rule validation script](benchmarks/learning.py) · [Paired gameplay runner](benchmarks/paired_play.py)

## Replay offline

Use Python 3.12 on macOS or Linux. Once dependencies are installed, the archived episodes can be replayed offline without a model account.

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

Replay checks the game state, reward, and termination flags after each action. A successful run on the current archive ends with `Verified 62 episodes, 1050 native steps.`

To reproduce the LavaGap result above, run the following command in the same environment. It prints the counterexample, the revised rule, and the counts of correct and incorrect warnings on unseen layouts.

```sh
.venv/bin/python benchmarks/learning.py --show-revision
```

## Play live

Start with the Python environment above, then install Node.js 24+ and npm. This path calls a model and requires an API key. The runtime defaults to DeepSeek’s `deepseek-flash`.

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

<a id="框架分层"></a>

## Architecture

![RSIGames-Play v0.1 architecture. The Gameplay Agent records actions and receipts. The Learning Agent revises and tests rules offline. Reviewed rules can guide later decisions. The dashed loop for revising the extraction method is planned.](docs/media/architecture-en.svg)

| Module | How it works in v0.1 |
| --- | --- |
| Gameplay Agent · single episode | The adapter supplies game state and available actions. The strategy agent calls the LLM to choose an action while observation continues. Before submission, the runtime checks the session, state version and expiry. A game receipt confirms the outcome. |
| Learning Agent · across episodes | Offline scripts extract rules, revise them against counterexamples and retest them on unseen layouts. After maintainer review, the frozen rule can guide later decisions when its conditions match. |
| Paired evaluation | Run the same model on the same map with the same budget, with and without a frozen rule. Compare success rates, deaths, and native steps. |

[Evaluation and scoring (中文)](docs/evaluation.md) · [Learning and rule validation (中文)](docs/learning.md) · [Runtime design (中文)](DESIGN.md) · [Run records (中文)](docs/experiments.md) · [Architecture diagram (中文)](docs/media/rsi-framework-blue.svg)

<a id="evaluation"></a>

## Model comparison

**The first benchmark is in preparation. Games and tasks are pending.** Each model receives the same starting conditions, visible information, available actions, and budgets.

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

| Dimension | Weight | What it measures |
| --- | ---: | --- |
| Task completion | 50 | Completion rate on standard scenarios |
| Reliability | 20 | Rate of verified outcomes, with timeouts, crashes, and receipt errors reported separately |
| Action efficiency | 15 | Native actions in successful episodes relative to a fixed reference policy |
| Generalization | 15 | Completion rate on unseen starts, maps, or reproducible variations |

Results will include exact model IDs, dates, episode records, and representative replays. Paired runs on the same model and starts will measure the effect of cross-episode hints. [Scoring and episode format (中文)](docs/evaluation.md)

<a name="same-model-with-and-without-rsiplaygames"></a>

## Framework evaluation

**Planned benchmark.** The same model will attempt the same task from the same initial game state in both configurations. We will compare its action choices and how often it completes the task.

| Configuration | How the model interacts with the game |
| --- | --- |
| Direct model baseline | A minimal loop gives the model the visible state and available actions, submits its choice, and returns the game’s response. The model receives no cross-episode hints. |
| RSIGames-Play | The model chooses from the same actions. The runtime rechecks the game state before submission and confirms the outcome from the game receipt. If the game state changes, the runtime can reject a stale action. |

![Paired replay placeholder for the same model and starting state. Left: direct model baseline. Right: RSIGames-Play.](docs/media/framework-comparison-en.svg)

Each episode starts in a fresh session. Each pair uses the same model version, sampling settings, starting state, objective, base prompt, visible information, actions, and budgets. Both configurations run with cross-episode hints disabled. Replays will align by game step so readers can see where the two runs diverge.

Results will include the framework commit, episode records, dimension scores, paired changes, and failure reasons. A separate comparison measures cross-episode hints by toggling frozen experience on the same runtime. [Comparison design (中文)](docs/evaluation.md#对照方式)

## Roadmap

- [x] Single-episode runtime with observation, action validation, game receipts and crash reconciliation.
- [x] Step-by-step replay of archived episodes in CI.
- [x] Offline rule extraction, frozen evaluation and a paired gameplay runner.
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
