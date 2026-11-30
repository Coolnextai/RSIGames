# RSIGames

**English** · [简体中文](#简体中文)

**An open-source framework for game-playing agents that learn from past episodes.**

**Available in v0.1:** Taxi and MiniGrid gameplay, episode replay, LavaGap rule learning, and paired gameplay evaluation. Multi-generation recursive self-improvement (RSI) and game creation are on the [roadmap](#roadmap).

A gameplay agent chooses actions and checks what the game actually did. An offline learning workflow uses those records to extract rules, revise them against counterexamples, and test whether they hold on new maps.

[Replay offline (no API key)](#replay-offline) · [Play live (API key required)](#play-live) · [Architecture](#architecture) · [Build an adapter](#build-an-adapter) · [Roadmap](#roadmap) · [Games seeking adapters](#games-seeking-adapters) · [Contribute](#contribute)

## What changes after one failure?

![Two recorded moves from MiniGrid LavaGap. Moving forward onto an empty tile is safe. Moving forward onto lava ends the episode. A rule that checks the tile ahead eliminates 546 false alarms on held-out actions.](docs/media/lavagap-replay-en.gif)

In one archived episode the agent moved forward twice. The first move was safe. The second ended the game. Across 12 training episodes on that map, the action “forward” occurred in **154 steps that did not immediately fail**. The learning script uses those counterexamples to narrow the warning to a condition the agent can see before it acts: **moving forward while facing lava**.

We froze the rule and scored it on the same 1,806 actions as two comparison methods, across 53 held-out seeds and 14 unseen layouts. The v0.1 learning tools cover [rule extraction and frozen retesting](benchmarks/learning.py), [optional decision hints](adapters/doorworld.py), and [paired gameplay evaluation](benchmarks/paired_play.py).

| Immediate-failure predictor | Failures detected | False alarms |
| --- | ---: | ---: |
| Warn on any forward move | 47 / 47 | 546 |
| Warn on a forward move facing lava | 47 / 47 | 0 |
| Adapter’s built-in action-effect hint | 47 / 47 | 0 |

These results measure one-step risk prediction. To measure whether a hint improves win rate, run the [paired gameplay evaluation](#measure-gameplay-outcomes) with a live model. [Frozen rule and source steps](examples/minigrid/experience/lavagap-v1.json) · [Extraction and scoring code](benchmarks/learning.py)

## Architecture

![RSIGames v0.1 architecture. The Gameplay Agent records actions and receipts. The Learning Agent revises and tests rules offline. Reviewed rules can guide later decisions. The dashed loop for revising the extraction method is planned.](docs/media/architecture-en.svg)

| Module | How it works in v0.1 |
| --- | --- |
| Gameplay Agent · single episode | The adapter supplies game state and available actions. The strategy agent calls the LLM to choose an action while observation continues. Before submission, the runtime checks the session, state version and expiry. A game receipt confirms the outcome. |
| Learning Agent · across episodes | Offline scripts extract rules, revise them against counterexamples and retest them on unseen layouts. After maintainer review, the frozen rule can guide later decisions when its conditions match. |
| Paired evaluation | Run the same model on the same map with the same budget, with and without a frozen rule. Compare wins, lava deaths and native steps. |

[Evaluation notes (中文)](docs/learning.md) · [Runtime design (中文)](DESIGN.md) · [Archived runs (中文)](docs/experiments.md) · [Architecture diagram (中文)](docs/media/rsigames-v0.1-architecture.png)

## Replay offline

Use Python 3.12 on macOS or Linux. After dependency installation, both commands run locally without a model account.

```sh
git clone https://github.com/Coolnextai/RSIGames.git
cd RSIGames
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
- [ ] Game creation with playable levels revised from playtest outcomes.

## Games seeking adapters

These six games are proposed integrations. Each card shows a task and a third-party control project developers can use as a starting point. Cover art comes from Steam. Gameplay footage will follow as adapters become available.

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
      <p><strong>Cyberpunk 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 cover art" width="100%">
      <p><strong>Proposed task</strong> · Walk to a mission marker and measure detour distance and travel time.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP / CETBridge</a> (MIT)<br>Use Cyber Engine Tweaks to read player position, health and inventory, or move the player to specific coordinates.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Red Dead Redemption 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 cover art" width="100%">
      <p><strong>Proposed task</strong> · Ride to a waypoint and compare arrival rates from different starting positions.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle</a> (MIT)<br>Choose actions from game frames and use keyboard and mouse inputs to move, mount and dismount.</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>Dave the Diver</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="Dave the Diver cover art" width="100%">
      <p><strong>Proposed task</strong> · Return to the surface before oxygen runs out and record the safe-return rate.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a> (MIT)<br>This local co-op mod in development maps a second controller to swimming, dashing and firing a harpoon.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>Slay the Spire 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 cover art" width="100%">
      <p><strong>Proposed task</strong> · Choose a card sequence and compare combat win rates across encounters.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a> (MIT)<br>Read the current run and use MCP to play cards, select rewards and choose a route.</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>Overcooked! 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 cover art" width="100%">
      <p><strong>Proposed task</strong> · Coordinate two cooks to serve orders on time and compare completion rates in new kitchens.<br>Gameplay video pending</p>
      <p>Third-party control reference · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef plugin</a> (MIT)<br>Read the kitchen state and control the second chef with a virtual gamepad.</p>
    </td>
  </tr>
</table>

## Contribute

Start with one verifiable task. For Overcooked! 2, for example, read the current order, submit a delivery, and record whether the game accepted it before the timer ran out. Include the control interface and license, launch command, one action and its receipt, and the condition for success on a fresh task. [Propose an adapter](https://github.com/Coolnextai/RSIGames/issues/new?template=game-adapter.md) · [Report a reproducibility issue](https://github.com/Coolnextai/RSIGames/issues/new?template=reproduction.md) · [Open a draft pull request](https://github.com/Coolnextai/RSIGames/compare)

Run the local checks from the project root after the Python setup. Tests use a simulated model and require no API key.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

## License

[Apache License 2.0](LICENSE). The demos use [Gymnasium](docs/licenses/gymnasium.txt) and [MiniGrid](docs/licenses/minigrid.txt). Third-party control projects have their own licenses.

## Special thanks

Thank you to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04) for their participation and support.

---

# 简体中文

[English](#rsigames) · **简体中文**

**基于递归自我改进（RSI）的通用 AI 打游戏智能体框架。**

v0.1 支持 Taxi 和 MiniGrid 单局运行、LavaGap 跨局规则学习与成对评测。多代自动递归改进和游戏创作见[路线图](#路线图)。

打游戏 Agent 记录每一步的观察、动作和游戏结果。学习 Agent 从失败对局中提取规则，用成功对局中的反例修订规则，再到新关卡复测。维护者审核并发布冻结版本后，下一局遇到相同条件时，策略 Agent 就能看到这条经验。后续版本将利用评测结果自动改进提取经验的方法。

[离线复现（无需密钥）](#快速开始) · [在线游玩（需要模型密钥）](#让模型玩一局) · [框架分层](#框架分层) · [接入自己的游戏](#接入自己的游戏) · [路线图](#路线图) · [游戏案例](#游戏案例) · [贡献适配器](#贡献游戏适配器)

## 看一次失败怎样改变规则

![LavaGap 归档回放。第 1 步向前安全，第 2 步向前踏入熔岩。加入前方地块条件后，误报由 546 降至 0。](docs/media/lavagap-replay-zh.gif)

同一局里，两次“前进”的结果完全不同。维护者审核并冻结修订后的规则，再用 53 个种子生成的 14 种未见布局复测。下表中的方法判断的是同一批 1,806 个动作。

| 单步风险预警 | 识别立即失败 | 误报 |
| --- | ---: | ---: |
| 只要前进就预警 | 47 / 47 | 546 |
| 面朝熔岩并前进才预警 | 47 / 47 | 0 |
| 适配器内置的动作效果提示 | 47 / 47 | 0 |

这些数字衡量单步风险预测。要检验提示是否提高通关率，可在相同地图与预算下运行[成对游玩评测](docs/learning.md#成对游玩评测)。[冻结规则与来源步号](examples/minigrid/experience/lavagap-v1.json) · [Taxi 单局执行回放](docs/media/taxi-demo.gif)

## 框架分层

![RSIGames v0.1 架构。打游戏 Agent 负责单局运行。学习 Agent 通过离线脚本提取并验证经验，由维护者审核发布。实线表示冻结经验返回策略 Agent，虚线表示规划中的多代递归改进。](docs/media/rsigames-v0.1-architecture.png)

| 模块 | v0.1 的工作方式 |
| --- | --- |
| 打游戏 Agent · 单局运行 | 接入游戏时编写适配器。策略 Agent 调用 LLM 从当前候选中选择动作，动作控制在提交前复核会话、版本和有效期，以游戏回执确认结果。 |
| 学习 Agent · 跨局学习 | 离线脚本根据归档对局提取规则，用反例修订，在未见布局上复测。维护者审核发布后，启用经验的对局只在条件匹配时提示策略 Agent。 |
| 成对评测 | 在相同模型、地图和预算下分别运行有经验提示和无经验提示的对局，比较通关率、死亡次数和动作步数。 |

[训练与评测方法](docs/learning.md) · [运行时设计](DESIGN.md) · [归档对局与评测记录](docs/experiments.md)

## 快速开始

在 macOS 或 Linux 上使用 Python 3.12，先回放归档对局，再复现一次 LavaGap 规则修订。两步均可离线运行，无需模型密钥。

```sh
git clone https://github.com/Coolnextai/RSIGames.git
cd RSIGames
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/minigrid/requirements.txt
.venv/bin/python benchmarks/replay.py
.venv/bin/python benchmarks/learning.py --show-revision
```

回放会把归档动作重新送进 Gymnasium 和 MiniGrid，逐步核对状态、奖励和终局。规则修订输出中的 `first_counterexample` 指向触发修订的反例。比较 `action_only` 和 `frozen_experience`，可以看到修订前后的误报与漏报。

## 让模型玩一局

完成 Python 环境配置后，准备 Node.js 24+、npm 和模型密钥。默认模型为 DeepSeek 的 `deepseek-flash`。如使用其他支持流式 Chat Completions 和工具调用的服务，设置 `GAMEAGENT_API_KEY`、`GAMEAGENT_MODEL_URL` 和 `GAMEAGENT_MODEL`。环境变量沿用上游的 `GAMEAGENT_` 前缀。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='你的密钥'

mkdir -p local
world=$(mktemp -d "$PWD/local/taxi.XXXXXX")
cp examples/taxi/episode.json "$world/episode.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter taxi
```

另开终端，在项目根目录运行 `.venv/bin/python monitor.py`，打开它打印的本机地址，即可查看模型每轮看到的现场、选择的动作和游戏回执。在各自终端按 Ctrl+C 结束运行。

每局使用新的状态目录，复用目录会沿用已有进度。要换游戏，在上例的复制命令中替换源文件，目标文件仍为 `$world/episode.json`，并相应修改 `--adapter`。

| 游戏 | 局配置 | 适配器 |
| --- | --- | --- |
| Taxi-v4 | `examples/taxi/episode.json` | `taxi` |
| MiniGrid 钥匙迷宫 | `examples/minigrid/worlds/door-key-b.json` | `doorworld` |
| LavaGap（启用冻结经验） | `examples/minigrid/worlds/lava-gap-experience.json` | `doorworld` |

要检验经验是否有助于通关，运行以下成对评测。它会调用模型，在四张地图上各玩两局，分别启用和关闭经验提示。[评测设计与报告字段](docs/learning.md#成对游玩评测)

```sh
.venv/bin/python benchmarks/paired_play.py --seeds 1000 1001 1003 1004 --repeats 1 --steps 35 --seconds 180
```

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现以下两个函数。最小示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。例如，乘客改址后要更新目的地与版本。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。例如，只有引擎确认乘客在目标站下车，才能记录送达。 |

完成[让模型玩一局](#让模型玩一局)中的 Node.js 与密钥配置后，在新状态目录启动沙盒。

```sh
mkdir -p local
world=$(mktemp -d "$PWD/local/sandbox.XXXXXX")
cp state/fixture.json "$world/fixture.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter sandbox
```

省略 `GAMEAGENT_ROOT` 时，运行时默认使用仓库的 `state/`。沙盒会改写其中的 `fixture.json`，完成后再次启动会读到已达目标的状态。Taxi 和 doorworld 从各自状态目录的 `episode.json` 加载游戏。

要把游戏用于训练，还要准备可重复的起点，指定结果指标，并留出独立的复测任务。当前仓库提供 LavaGap 的提取与评分实现，接入其他游戏时需按自己的状态和结果定义学习规则。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

## 路线图

- [x] 单局运行时支持持续观察、提交前复核、游戏回执确认和崩溃后对账。
- [x] 归档对局可逐步回放，CI 在每次推送时运行回放。
- [x] LavaGap 跨局学习示例和有无经验提示的成对评测。
- [ ] 多代递归改进，用评测结果和反例自动修订下一轮提取经验的方法。
- [ ] 接入第一款商业游戏，优先选择回合制游戏。
- [ ] 支持 Windows 和远程适配器。
- [ ] 游戏创作模块，设计可试玩的关卡，并根据试玩结果调整布局或规则。

## 游戏案例

以下是六个待接入的训练场景。每张卡片给出一个拟训练的任务和可参考的第三方控制层。封面来自 Steam，实机视频将在接入后补充。

这些场景多为 Windows PC 游戏，v0.1 运行时支持 macOS 和 Linux。归档中的部分 MiniGrid 对局，单次模型决策中位数约为 1 秒，因此优先考虑《杀戮尖塔 2》这类回合制游戏。接入实时游戏时，可由适配器提供“开到检查点”“走到任务标记”等持续动作，由游戏执行，模型根据途中回执决定是否调整。[延迟测量与运行记录](docs/experiments.md)

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA V</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/271590/header.jpg" alt="Grand Theft Auto V 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 驾车抵达检查点，在新路线比较抵达率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/scripthookvdotnet/scripthookvdotnet/tree/main/source/scripting_v3/GTA">ScriptHookVDotNet</a>（zlib）<br>在 PC 单机版中读取角色位置，通过 .NET 脚本发送移动和驾驶输入。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>赛博朋克 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 徒步到达任务标记，记录绕路距离与耗时。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a>（MIT）<br>通过 Cyber Engine Tweaks 查询角色位置、生命值和背包，也可将角色传送到指定坐标。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>荒野大镖客 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 骑马抵达目的地，比较不同起点的完成率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a>（MIT）<br>根据游戏画面选择动作，用键鼠控制转向、前进和上下马。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>潜水员戴夫</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="DAVE THE DIVER 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 在氧气耗尽前返回水面，记录成功返航率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a>（MIT）<br>开发中的本地双人模组，将第二位潜水员的手柄输入映射为游泳、冲刺和发射鱼叉。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>杀戮尖塔 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 在不同牌局选择出牌顺序，比较战斗胜率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a>（MIT）<br>通过 MCP 读取当前牌局，执行出牌、选择奖励和地图选路。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>胡闹厨房 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 双人协作按时交单，在新厨房比较订单完成率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef 插件源码</a>（MIT）<br>读取厨房状态，通过虚拟手柄控制第二位厨师。</p>
    </td>
  </tr>
</table>

## 贡献游戏适配器

从一个能明确判定成功的小任务开始。以《胡闹厨房 2》为例，先读取订单和工作台状态，让一位厨师执行一次交付，保存游戏确认的交单或超时结果。再固定搭档策略和时间预算，在留出的厨房布局比较按时交付率。

欢迎直接向 `main` 提交草案 PR，标题可用 `adapter: 游戏名`。请附上控制层来源、启动命令、一条动作前后的游戏回执，以及复测任务的成功条件。[创建 PR](https://github.com/Coolnextai/RSIGames/compare)

如果想先讨论接入方案，可[提交游戏适配提案](https://github.com/Coolnextai/RSIGames/issues/new?template=game-adapter.md)。如复现结果不同，请[反馈复现问题](https://github.com/Coolnextai/RSIGames/issues/new?template=reproduction.md)。

提交前请在完成快速开始的环境中运行测试和回放。测试使用本地模拟模型，无需密钥。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

## 项目来源与许可

仓库随附上游的 [Apache License 2.0](LICENSE)。游戏演示素材的相关依赖许可分别见 [Gymnasium](docs/licenses/gymnasium.txt) 和 [MiniGrid](docs/licenses/minigrid.txt)。各第三方控制层的源码与许可见对应项目。

## 特别鸣谢

感谢 [@JunyeZzzz](https://github.com/JunyeZzzz) 和 [@belfiore04](https://github.com/belfiore04) 的参与和支持。
