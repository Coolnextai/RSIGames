# RSI Games

**用 RSI 训练打游戏智能体的通用框架。**

*A framework for training agents to play games through recursive self-improvement.*

接入一款游戏，定义什么算成功，再让智能体从每一局的动作和结果中学习。框架把经验写成有适用条件、可回放验证的规则，供下一局决策使用。

[免密钥看训练](#快速开始) · [让模型玩一局](#让模型自己玩一局) · [接入自己的游戏](#接入自己的游戏) · [贡献游戏适配器](#贡献游戏适配器)

![RSI Games 分层架构。左侧为六层单局运行架构，右侧为学习层。对局轨迹进入学习层，冻结经验在下一局按条件返回决策层。](docs/media/rsi-framework.svg)

| 当前可以做什么 | 覆盖范围 |
| --- | --- |
| 运行游戏 | Taxi-v4、MiniGrid 和本地沙盒已有适配器。归档的 Taxi 与 MiniGrid 对局支持逐步回放。 |
| 跨局学习 | LavaGap 可从失败回执提取规则、冻结复测，并在下一局按条件给出提示。 |
| 递归训练 | 多代自动修订经验提取方法、衡量各代通关表现，是后续开发目标。 |
| 商业游戏 | 六款游戏正在征集适配器，每款已列出拟训练任务和第三方控制层参考。 |

## 训练流程

1. **定义任务。** 选定目标、起点和计分方式。例如，在迷宫中记录角色到达出口、掉入熔岩或耗尽步数的结果。预先留出一组地图，供规则定稿后复测。
2. **积累对局。** 智能体从玩家可见的信息中选择动作。适配器从游戏读回实际结果，把动作前的状态与动作后的变化对应起来。
3. **修订玩法。** 从多局记录中提出一条经验，再找出相同动作成功或失败的反例，收窄规则的适用条件。冻结版本，在保留关卡与已有方法比较，再按条件把提示交给下一局。

**RSI（递归自我改进）还多一层反馈。** 一轮训练可以改进“遇到什么情况该怎样玩”。递归训练进一步使用这一轮的反例和评测结果，改进“下一轮怎样提出、筛选经验”。当前学习层在 LavaGap 使用固定提取器，由维护者审核经验版本。多代提取器自动修订及其通关收益是后续实现目标。[学习层与评测方法](docs/learning.md)

## 快速开始

**想看智能体怎么学？** 用 Python 3.12 在本机重放失败、修订规则、比较误报，全程免模型密钥。想直接观察模型驾驶 Taxi，可在安装 Python 依赖后跳到[让模型自己玩一局](#让模型自己玩一局)。在 macOS 或 Linux 上运行：

```sh
git clone https://github.com/Coolnextai/rsigames.git
cd rsigames
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/minigrid/requirements.txt
.venv/bin/python benchmarks/learning.py --show-revision
```

从输出里找 `first_counterexample`，可以定位推翻初始假设的那一步。再看末尾表格里的两行预测结果：`action_only` 的 FP（误报）为 546，`frozen_experience` 的 FP 为 0，两者 FN（漏报）均为 0。

| 想尝试什么 | 命令或入口 |
| --- | --- |
| 打印冻结经验及两条失败证据 | `.venv/bin/python benchmarks/learning.py --show-knowledge` |
| 核对全部 62 局、1,050 个归档动作 | `.venv/bin/python benchmarks/replay.py` |
| 单独回放 Taxi 乘客改址的一局 | `.venv/bin/python benchmarks/replay.py --episode live-20261126/taxi-redirect-42` |
| 让模型在匹配场景读取经验 | [启用可选提示](docs/learning.md#在模型决策时使用冻结经验) |

## 训练示例 · 从一次熔岩失误学到什么

同一局的前两步，角色都选择了前进。第一步踏上空地，第二步踏入熔岩，游戏立即结束。仅凭动作名得出的“前进就预警”，在训练记录中遇到 154 个反例。加入角色行动前能看到的地块后，规则变成了“面朝熔岩时前进才预警”。

![LavaGap 原生回放：seed 24 第 2 步前进掉入熔岩，但同局第 1 步前进安全；在 seed 1000 的不同布局中测试修订后的预警。](docs/media/lavagap-rule-revision.png)

| 在相同的 1,806 个原生动作上检验 | 识别出立即失败 | 误报 |
| --- | ---: | ---: |
| 初始假设：只要前进就预警 | 47 / 47 | 546 |
| 修订经验：面朝熔岩才对前进发出预警 | 47 / 47 | 0 |
| 独立对照：适配器原有的动作效果提示 | 47 / 47 | 0 |

经验来自同一种子的 12 局。冻结后在 53 个种子、14 种未见布局上复测，三种方法判断同一批动作。修订后识别出全部 47 次立即失败，误报降到 0，与适配器已有提示持平。这项指标衡量单步风险预测。要测提示是否帮助模型通关，可在相同地图和预算下运行[成对游玩评测](docs/learning.md#成对游玩评测)。[数据与复现方法](docs/learning.md)

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现两个函数，再用 `python3 run.py --adapter <名称>` 启动。最小的可运行示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。例如，乘客改址后要更新目的地与版本。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。例如，只有引擎确认乘客在目标站下车，才能记录送达。 |

要把游戏用于训练，还要准备可重复的起点，指定结果指标，并留出独立的复测任务。当前仓库提供 LavaGap 的提取与评分实现，接入其他游戏时需按自己的状态和结果定义学习规则。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

模型思考期间，观察进程会继续采样。动作完成后，运行时读取新现场再做下一次选择。开发适配器时，可以用本地模拟模型运行以下检查，覆盖工具调用、动作回执、跨轮状态和监控查询。[架构设计](DESIGN.md)

```sh
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
```

## 框架分层

![RSI Games 三层循环：单局中核实动作，跨局修订并复测经验，多代递归改进为规划目标。](docs/media/rsi-framework-blue.svg)

| 对局中遇到的问题 | 框架怎样处理 |
| --- | --- |
| 模型还在思考，Taxi 乘客已经改了目的地 | 编排层持续采样。动作控制层在提交前再核对会话、状态版本和有效期，拒绝已经过期的选择。 |
| 模型选了下车，乘客真的送到了吗？ | 适配器从游戏读回动作结果。可以在 Taxi 的原生状态、奖励和终局记录中核对是否送达。 |
| 一条经验在新地图上误报，怎样定位原因？ | 学习层保留规则的来源对局与步号。回放动作前的地块和动作后的结果，找到反例后再冻结复测。 |

[查看分层图](docs/media/rsi-framework.svg) · [查看训练流程图](docs/media/training-framework.svg)

[运行时设计](DESIGN.md) · [归档对局与评测记录](docs/experiments.md)

## 让模型自己玩一局

![Taxi-v4 的归档演示：智能体驾驶出租车接客并送达。](docs/media/taxi-demo.gif)

这段录像来自归档对局 `demo/live`。乘客在第 11 个原生动作后送达。下面的命令会启动一局新的 Taxi，由你配置的模型选择动作。[归档记录](benchmarks/data/episodes.json) · [Gymnasium 许可](docs/licenses/gymnasium.txt)

完成快速开始的 Python 环境配置后，准备 Node.js 24+ 和 npm，在当前终端设置 `GAMEAGENT_API_KEY` 或 `DEEPSEEK_API_KEY`。默认服务为 DeepSeek，模型 ID 为 `deepseek-flash`。其他支持流式 Chat Completions 和工具调用的服务可通过 `GAMEAGENT_MODEL_URL` 与 `GAMEAGENT_MODEL` 配置。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
mkdir -p local
world=$(mktemp -d "$PWD/local/taxi.XXXXXX")
cp examples/taxi/episode.json "$world/episode.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter taxi
```

默认是晴天、seed 11。要改玩迷宫，在项目根目录为新的一局创建状态目录，换用 DoorKey 配置和适配器即可。

```sh
world=$(mktemp -d "$PWD/local/minigrid.XXXXXX")
cp examples/minigrid/worlds/door-key-b.json "$world/episode.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter doorworld
```

另开终端，在同一项目根目录运行 `python3 monitor.py`，打开它打印的本机地址，即可查看模型每轮看到的现场、选择的动作和游戏回执。按 Ctrl+C 结束运行。

## 游戏案例

以下是六个待接入的训练场景。每张卡片给出一个拟训练的任务和可参考的第三方控制层。封面来自 Steam，实机视频将在接入后补充。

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

欢迎直接向 `main` 提交草案 PR，标题可用 `adapter: 游戏名`。请附上控制层来源、启动命令、一条动作前后的游戏回执，以及复测任务的成功条件。可以从最小沙盒起步。[沙盒源码](adapters/sandbox.py) · [适配器协议](docs/adapters.md) · [创建 PR](https://github.com/Coolnextai/rsigames/compare)

## 项目来源与许可

本仓库由 Coolnextai 从 [JunyeZzzz/GameAgent](https://github.com/JunyeZzzz/gameagent) 派生。感谢上游作者提供运行时、游戏适配器、对局归档与学习层设计。Coolnextai 在此基础上提供 LavaGap 经验提取、冻结评测、可选决策提示和游戏控制层接入参考。

仓库随附上游的 [Apache License 2.0](LICENSE)。游戏演示素材的相关依赖许可分别见 [Gymnasium](docs/licenses/gymnasium.txt) 和 [MiniGrid](docs/licenses/minigrid.txt)。各第三方控制层的源码与许可见对应项目。
