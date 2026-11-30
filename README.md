# General-Purpose AI Gameplay Framework

**通用 AI 打游戏框架**让语言模型在游戏里观察局面、选择动作，并从游戏返回的结果决定下一步。换一款游戏时，开发者只需告诉框架两件事：玩家能看到什么，以及一个动作怎样在游戏中执行。仓库里的出租车和迷宫示例共用同一套决策循环。

[游戏案例](#游戏案例) · [快速开始](#快速开始) · [接入自己的游戏](#接入自己的游戏) · [实验记录](docs/experiments.md)

## 游戏案例

以下是计划展示的六款游戏。当前使用 Steam 商店封面占位，后续将在对应位置更新 AI 游玩视频。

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

## 快速开始

支持 macOS 和 Linux。运行框架需要 Python 3.9+、Node.js 24+ 和 npm。以下游戏示例和回放使用 Python 3.12。

```sh
git clone https://github.com/Coolnextai/general-purpose-ai-gameplay-framework.git
cd general-purpose-ai-gameplay-framework
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/minigrid/requirements.txt
```

### 回放一局已有记录

安装游戏依赖后即可离线回放，无需模型密钥。下面的命令会在 Taxi-v4 中重新执行乘客改址那局的动作，并将结果与归档逐步核对。省略 `--episode` 可校验全部 62 局、1,050 个原生动作。

```sh
.venv/bin/python benchmarks/replay.py --episode live-20261126/taxi-redirect-42
```

### 让模型自己玩一局

先安装模型客户端依赖，在当前终端设置 `GAMEAGENT_API_KEY` 或 `DEEPSEEK_API_KEY`。默认服务为 DeepSeek，模型 ID 为 `deepseek-flash`。其他支持流式 Chat Completions 和工具调用的服务可通过 `GAMEAGENT_MODEL_URL` 与 `GAMEAGENT_MODEL` 配置。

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

## 项目来源

本仓库由 Coolnextai 从 [JunyeZzzz/GameAgent](https://github.com/JunyeZzzz/gameagent) 派生。感谢上游作者提供运行时、游戏适配器和可回放的实验数据。
