# RSIGames: Recursive Self-Improvement for Playing and Creating Games

**v1.0 聚焦打游戏智能体的训练。游戏创作模块将在后续版本发布。**

智能体记录每一步的观察、动作和游戏结果，从失败对局中提取规则，用反例修订规则，再到新关卡复测。经过验证的规则用于提示下一局的决策，评测结果则用于改进下一轮提取经验的方法。

[框架分层](#框架分层) · [快速开始](#快速开始) · [接入自己的游戏](#接入自己的游戏) · [游戏案例](#游戏案例) · [贡献适配器](#贡献游戏适配器)

## 框架分层

![RSIGames v1.0 · 基于 RSI 的通用 AI 打游戏智能体框架。打游戏 Agent（Gameplay Agent）负责单局运行，其中的策略 Agent 调用 LLM 选择动作。Learning Agent 从对局中提取和验证规则，将适用的经验反馈给策略 Agent，并根据评测改进下一轮规则提取。](docs/media/rsigames-v1-gameplay-framework-49281aaa.png)

| 能力 | 当前进展 |
| --- | --- |
| 运行游戏 | Taxi-v4、MiniGrid 和本地沙盒已有适配器。归档的 Taxi 与 MiniGrid 对局支持逐步回放。 |
| 跨局学习与递归改进 | LavaGap 示例从回执提取条件规则，在新布局复测后按需提示模型。成对评测可比较有无提示的表现，为下一轮修订提供依据。 |
| 游戏创作 | 后续版本发布。智能体将设计可试玩的关卡，并根据试玩结果调整关卡布局或玩法规则。 |
| 商业游戏 | 六款游戏正在征集适配器，每款已列出拟训练任务和第三方控制层参考。 |

[训练与评测方法](docs/learning.md)

## 快速开始

使用 Python 3.12 在本机复现一次规则修订，无需模型密钥。以下命令适用于 macOS 和 Linux。

```sh
git clone https://github.com/Coolnextai/RSIGames.git
cd RSIGames
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/minigrid/requirements.txt
.venv/bin/python benchmarks/learning.py --show-revision
```

输出中的 `first_counterexample` 指向触发修订的反例。比较 `action_only` 和 `frozen_experience` 两行，可以查看修订前后的误报与漏报。

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现两个函数，再用 `python3 run.py --adapter <名称>` 启动。最小的可运行示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。例如，乘客改址后要更新目的地与版本。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。例如，只有引擎确认乘客在目标站下车，才能记录送达。 |

要把游戏用于训练，还要准备可重复的起点，指定结果指标，并留出独立的复测任务。当前仓库提供 LavaGap 的提取与评分实现，接入其他游戏时需按自己的状态和结果定义学习规则。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

[配置在线模型](docs/learning.md#在线模型配置) · [运行时设计](DESIGN.md) · [归档对局与评测记录](docs/experiments.md)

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

欢迎直接向 `main` 提交草案 PR，标题可用 `adapter: 游戏名`。请附上控制层来源、启动命令、一条动作前后的游戏回执，以及复测任务的成功条件。[创建 PR](https://github.com/Coolnextai/RSIGames/compare)

## 项目来源与许可

本仓库由 Coolnextai 从 [JunyeZzzz/GameAgent](https://github.com/JunyeZzzz/gameagent) 派生。感谢上游作者提供运行时、游戏适配器、对局归档与学习层设计。Coolnextai 在此基础上提供 LavaGap 经验提取、冻结评测、可选决策提示和游戏控制层接入参考。

仓库随附上游的 [Apache License 2.0](LICENSE)。游戏演示素材的相关依赖许可分别见 [Gymnasium](docs/licenses/gymnasium.txt) 和 [MiniGrid](docs/licenses/minigrid.txt)。各第三方控制层的源码与许可见对应项目。
