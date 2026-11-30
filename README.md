# Respawn Lab

**让 AI 从上一局，学会下一局。** Respawn Lab 是一个探索递归自我改进（RSI）的游戏智能体实验框架。你可以从一次失败的游戏回执出发，提出经验，找出反例，然后换一组地图检验修订后的规则。

[复现实验](#快速开始) · [看框架分层](#框架分层) · [接入自己的游戏](#接入自己的游戏) · [游戏控制层参考](#游戏案例)

![LavaGap 原生回放：seed 24 第 2 步前进掉入熔岩，但同局第 1 步前进安全；在 seed 1000 的不同布局中测试修订后的预警。](docs/media/respawn-lab.png)

**一条经验怎样被修订？** 在训练记录里，两局都因前进而立即失败。但把“前进”本身标为危险会遇到 154 个反例，其中一个就在同一局的前一步。实验加入动作前可见的条件，把范围缩小到“面朝熔岩时前进”。

| 在相同的 1,806 个原生动作上检验 | 识别出立即失败 | 误报 |
| --- | ---: | ---: |
| 初始假设：只要前进就预警 | 47 / 47 | 546 |
| 修订经验：面朝熔岩才对前进发出预警 | 47 / 47 | 0 |
| 独立对照：适配器原有的动作效果提示 | 47 / 47 | 0 |

提取经验只用了一个种子的 12 局记录。复测使用 53 个其他种子，排除与训练地图相同的布局后，共覆盖 14 种新布局。三种方法判断完全相同的动作。这里测量的是一步风险预测；模型获得提示后的通关率和多轮自我改进收益仍待验证。[实验方法与完整结果](docs/learning.md)

## 快速开始

**离线复现**只需 Python 3.12 和游戏依赖，无需模型密钥或 Node.js。在 macOS 或 Linux 上运行：

```sh
git clone https://github.com/Coolnextai/respawn-lab.git
cd respawn-lab
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/minigrid/requirements.txt
.venv/bin/python benchmarks/learning.py --show-revision
```

从输出里找 `first_counterexample`，可以定位推翻初始假设的那一步。末尾的 `action_only` 与 `frozen_experience` 两行比较修订前后的误报与漏报。

| 想尝试什么 | 命令或入口 |
| --- | --- |
| 打印冻结经验及两条失败证据 | `.venv/bin/python benchmarks/learning.py --show-knowledge` |
| 核对全部 62 局、1,050 个归档动作 | `.venv/bin/python benchmarks/replay.py` |
| 单独回放 Taxi 乘客改址的一局 | `.venv/bin/python benchmarks/replay.py --episode live-20261126/taxi-redirect-42` |
| 让模型在匹配场景读取经验 | [启用可选提示](docs/learning.md#在模型决策时使用冻结经验) |

## 框架分层

单局运行时，**编排层**持续读取现场，决定何时发起或中止判断；**动作控制层**在提交前检查会话、版本和有效期，再核对游戏回执。跨局时，**学习层**从这些回执提取候选经验，冻结后再测；经验证的提示可以在下一局交给模型。

![Respawn Lab 分层架构。蓝色路径表示已实现的经验提取、冻结评估与情境提示，橙色虚线表示规划中的反射规则与技能。](docs/media/rsi-framework.svg)

**RSI 的下一项实验**是检验上一轮经验能否帮助系统提出、筛选出更好的下一条经验。当前实验的提取方法固定，冻结版本由维护者审核。后续比较将固定模型和预算，在连续多轮的新任务上测量改进收益。[学习路线与贡献方向](docs/learning.md#从跨局学习到-rsi)

## 让模型自己玩一局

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

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现两个函数，再用 `python3 run.py --adapter <名称>` 启动。最小的可运行示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。例如，乘客改址后要更新目的地与版本。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。例如，只有引擎确认乘客在目标站下车，才能记录送达。 |

模型思考期间，观察进程会继续采样。动作完成后，运行时读取新现场再做下一次选择。开发适配器时，可以用本地模拟模型运行以下检查，覆盖工具调用、动作回执、跨轮状态和监控查询。[架构设计](DESIGN.md)

```sh
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
```

## 游戏案例

以下六款游戏列出可供适配器开发借鉴的第三方控制层。当前使用 Steam 商店封面占位，实机接入与视频待补充。

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA V</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/271590/header.jpg" alt="Grand Theft Auto V 游戏封面" width="100%">
      <p>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/scripthookvdotnet/scripthookvdotnet/tree/main/source/scripting_v3/GTA">ScriptHookVDotNet</a>（zlib）<br>在 PC 单机版中读取角色位置，通过 .NET 脚本发送移动和驾驶输入。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>赛博朋克 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 游戏封面" width="100%">
      <p>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a>（MIT）<br>通过 Cyber Engine Tweaks 查询角色位置、生命值和背包，也可将角色传送到指定坐标。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>荒野大镖客 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 游戏封面" width="100%">
      <p>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a>（MIT）<br>根据游戏画面选择动作，用键鼠控制转向、前进和上下马。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>潜水员戴夫</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="DAVE THE DIVER 游戏封面" width="100%">
      <p>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a>（MIT）<br>开发中的本地双人模组，将第二位潜水员的手柄输入映射为游泳、冲刺和发射鱼叉。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>杀戮尖塔 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 游戏封面" width="100%">
      <p>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a>（MIT）<br>通过 MCP 读取当前牌局，执行出牌、选择奖励和地图选路。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>胡闹厨房 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 游戏封面" width="100%">
      <p>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef 插件源码</a>（MIT）<br>读取厨房状态，通过虚拟手柄控制第二位厨师。</p>
    </td>
  </tr>
</table>

## 项目来源

本仓库由 Coolnextai 从 [JunyeZzzz/GameAgent](https://github.com/JunyeZzzz/gameagent) 派生。感谢上游作者提供运行时、游戏适配器、可回放的实验数据与学习层设计。Coolnextai 在此基础上提供可复现的 LavaGap 经验提取与对照实验、可选的决策提示，以及商业游戏控制层参考。
