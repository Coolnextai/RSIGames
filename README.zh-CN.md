# RSIPlayGames

[English](README.md) · **简体中文**

**基于递归自我改进（RSI）的通用 AI 打游戏智能体框架。**

v0.1 支持 Taxi 和 MiniGrid 单局运行、LavaGap 跨局规则学习与成对评测。多代自动递归改进见[路线图](#路线图)。

打游戏 Agent 记录每一步的观察、动作和游戏结果。学习 Agent 从这些记录中提取并检验规则，供后续对局决策时使用。

[离线复现（无需密钥）](#快速开始) · [在线游玩（需要模型密钥）](#让模型玩一局) · [框架分层](#框架分层) · [模型实测](#模型实测) · [框架对照评测](#框架对照评测) · [接入自己的游戏](#接入自己的游戏) · [路线图](#路线图) · [游戏案例](#游戏案例) · [贡献适配器](#贡献游戏适配器)

## 框架分层

![RSIPlayGames v0.1 架构。打游戏 Agent 负责单局运行。学习 Agent 通过离线脚本提取并验证经验，由维护者审核发布。实线表示冻结经验返回策略 Agent，虚线表示规划中的多代递归改进。](docs/media/rsiplaygames-v0.1-architecture.png)

| 模块 | v0.1 的工作方式 |
| --- | --- |
| 打游戏 Agent · 单局运行 | 接入游戏时编写适配器。策略 Agent 调用 LLM 从当前候选中选择动作，动作控制在提交前复核会话、版本和有效期，以游戏回执确认结果。 |
| 学习 Agent · 跨局学习 | 离线脚本根据归档对局提取规则，用反例修订，在未见布局上复测。维护者审核发布后，启用经验的对局只在条件匹配时提示策略 Agent。 |
| 成对评测 | 在相同模型、地图和预算下分别运行有经验提示和无经验提示的对局，比较通关率、死亡次数和动作步数。 |

[训练与评测方法](docs/learning.md) · [运行时设计](DESIGN.md) · [归档对局与评测记录](docs/experiments.md)

## 学习 Agent 如何用反例修订经验

同一局 LavaGap 中，智能体第一次前进时走到空地，第二次前进时踏入熔岩。第一步就是“只要前进就预警”的反例。离线学习脚本对照每次行动前的地块，把规则收窄为**面朝熔岩并选择前进时才预警**。

![LavaGap 同一局中两次前进的回放，以及规则修订后在未见布局上的复测结果。](docs/media/lavagap-replay-zh.gif)

在用于复测的 1,806 个动作上，两条规则都识别出全部 47 次立即失败，修订后的误报从 546 次降至 0。[复现这个案例](docs/learning.md#复现)

## 模型实测

**首轮对比筹备中。** 同样的地图和预算下，哪个模型更常通关？对同一个模型，加入从过去对局中学到的规则，能多赢几局？首选参考游戏是 MiniGrid LavaGap，它支持复现地图，并由游戏引擎直接判定结局。开测时将选取届时可用的国际头部模型和国内代表性模型，公开具体模型 ID 和测试日期。

以下是拟测模型系列。每个展位将放入对应实测版本的对局视频或 GIF。

<table width="100%">
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Claude</strong><br>Anthropic</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>GPT</strong><br>OpenAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Gemini</strong><br>Google</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>DeepSeek</strong><br>深度求索</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Qwen</strong><br>阿里巴巴</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Kimi</strong><br>月之暗面</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>GLM</strong><br>智谱</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>MiniMax</strong><br>稀宇科技</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Step</strong><br>阶跃星辰</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Grok</strong><br>xAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Llama</strong><br>Meta</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
</table>

- **统一条件。** 所有模型使用同一框架提交、地图、基础提示词和候选动作，每局的动作上限与时间上限也相同。
- **比较经验提示的作用。** LavaGap 首轮拟用 4 张未见地图，每张跑 3 对，每个模型共 24 局。每对均保留适配器原有提示，其中一局额外提供冻结规则；每局使用独立会话。
- **公开逐局结果。** 按模型和条件报告通关局数与总局数、熔岩死亡次数、平均原生动作数；另列超时与中断记录，并附逐局数据，方便复核。[成对游玩评测脚本](benchmarks/paired_play.py)

<a name="同一模型有无-rsiplaygames-框架的打游戏对比"></a>

## 框架对照评测

**首轮评测筹备中。** 在 MiniGrid LavaGap 中，让同一模型从相同起点分别玩两局，比较它直接操作游戏和通过 RSIPlayGames 运行时的动作选择与通关表现。

| 运行方式 | 模型如何与游戏交互 |
| --- | --- |
| 直接调用模型（基线） | 每步向模型提供可见状态和候选动作，将所选动作提交给游戏，再返回执行结果。全程使用最小控制循环，不启用跨局经验提示。 |
| 通过 RSIPlayGames 运行 | 模型从相同的候选动作中选择。运行时在提交前复核动作，再从游戏回执确认结果。局面匹配已审核的 LavaGap 规则时，模型会收到经验提示。 |

每对对局使用独立会话，固定模型版本、采样设置、地图种子、初始朝向、基础提示词、可见游戏信息、候选动作以及步数和时间上限。回放将按游戏步数对齐，方便查看两局从哪一步开始走出不同路线。

评测完成后将公开逐局记录和框架版本，并汇总各组的通关局数与总局数、熔岩死亡次数、平均原生动作数和超时次数。直接调用模型的基线对局将单独采集。现有脚本用于评估框架内经验提示的作用。[经验提示成对评测](benchmarks/paired_play.py)

## 快速开始

在 macOS 或 Linux 上使用 Python 3.12，先回放归档对局，再复现一次 LavaGap 规则修订。两步均可离线运行，无需模型密钥。

```sh
git clone https://github.com/Coolnextai/RSIPlayGames.git
cd RSIPlayGames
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

## 游戏案例

以下是七个待接入的训练场景。每张卡片列出拟训练任务，并在有参考项目时附上第三方控制层链接。GTA VI 配图来自 Rockstar Games，其余封面来自 Steam。实机视频将在接入后补充。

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
      <p><strong>GTA VI</strong></p>
      <img src="https://www.rockstargames.com/VI/_next/static/media/meta.0t8ty~nlmxq2s.jpg?6wC5t2qhtJZtllO-YhLcO" alt="Grand Theft Auto VI 官方宣传图" width="100%">
      <p><strong>拟训练任务</strong> · 驾车到达指定地点，比较不同路线的抵达率与耗时。<br>实机视频待补充</p>
      <p>控制接口待评估 · <a href="https://www.rockstargames.com/VI">游戏官网</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>赛博朋克 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 徒步到达任务标记，记录绕路距离与耗时。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a>（MIT）<br>通过 Cyber Engine Tweaks 查询角色位置、生命值和背包，也可将角色传送到指定坐标。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>荒野大镖客 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 骑马抵达目的地，比较不同起点的完成率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a>（MIT）<br>根据游戏画面选择动作，用键鼠控制转向、前进和上下马。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>潜水员戴夫</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="DAVE THE DIVER 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 在氧气耗尽前返回水面，记录成功返航率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a>（MIT）<br>开发中的本地双人模组，将第二位潜水员的手柄输入映射为游泳、冲刺和发射鱼叉。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>杀戮尖塔 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 在不同牌局选择出牌顺序，比较战斗胜率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a>（MIT）<br>通过 MCP 读取当前牌局，执行出牌、选择奖励和地图选路。</p>
    </td>
  </tr>
  <tr>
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

欢迎直接向 `main` 提交草案 PR，标题可用 `adapter: 游戏名`。请附上控制层来源、启动命令、一条动作前后的游戏回执，以及复测任务的成功条件。[创建 PR](https://github.com/Coolnextai/RSIPlayGames/compare)

如果想先讨论接入方案，可[提交游戏适配提案](https://github.com/Coolnextai/RSIPlayGames/issues/new?template=game-adapter.md)。如复现结果不同，请[反馈复现问题](https://github.com/Coolnextai/RSIPlayGames/issues/new?template=reproduction.md)。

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
