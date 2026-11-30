# General-Purpose AI Gameplay Framework

**通用 AI 打游戏框架**让语言模型在游戏里观察局面、选择动作，并从游戏返回的结果决定下一步。换一款游戏时，开发者只需告诉框架两件事：玩家能看到什么，以及一个动作怎样在游戏中执行。仓库里的出租车和迷宫示例共用同一套决策循环。

[游戏案例](#游戏案例) · [快速开始](#快速开始) · [接入自己的游戏](#接入自己的游戏) · [实验记录](docs/experiments.md)

## 游戏案例

**Taxi-v4 · 乘客中途改目的地**  
乘客上车后把目的地从 Y 改成了 B。模型从下一次观察读到新站点，调整路线，把乘客送到 B。DeepSeek Flash 在 seed 42 的这一局执行了 10 个游戏动作，发起了 10 次模型请求。可以按下文的命令在本机逐步回放这局行程。

![早期 Taxi-v4 演示：出租车驶向乘客，接客后前往目的地](docs/media/taxi-demo.gif)

*上图为另一局早期演示（seed 7）：出租车在第 2 步接客，第 11 步送达。画面由 Gymnasium 渲染。* [轨迹与实验条件](docs/experiments.md) · [素材许可](docs/licenses/gymnasium.txt)

**MiniGrid · 拿钥匙、开门、到达目标**  
在 DoorKey 6×6 的 seed 31 中，模型可以查看全图、朝向和背包，选择转身、前进或与物体交互。它用了 9 次模型请求、11 个游戏动作完成任务。同一适配器也有穿越熔岩通道、躲避移动障碍和探索多个房间的通关记录。[MiniGrid 适配器](adapters/doorworld.py) · [逐局数据](benchmarks/data/episodes.json)

后续游戏案例视频将在这里更新。

### 如何读这些结果

上游于 2026-11-26 用 DeepSeek Flash 记录了以下 9 局，每个场景与种子组合运行一次。表中的步数按游戏引擎实际执行的动作计数。

| 游戏 | 场景（seed） | 原生步数 | 结果 |
| --- | --- | ---: | --- |
| Taxi-v4 | 晴天（11 / 33） | 16 / 9 | 两局均以最短步数送达 |
| Taxi-v4 | 雨天（23） | 18 | 偏离路线一次后送达 |
| Taxi-v4 | 乘客改址（42） | 10 | 送至新站点 B |
| MiniGrid | DoorKey（31） / UnlockPickup（19） | 11 / 20 | 两局均完成任务 |
| MiniGrid | LavaCrossing（107） / Dynamic Obstacles（29） / MultiRoom（73） | 28 / 19 / 38 | 三局均抵达目标 |

归档也保留了失败的尝试。例如在另一组固定地图的 LavaGap 测试中，常规适配器的 10 局有 8 局通关，另 2 局用完了 35 步。可以对照每一步的位置和朝向，检查模型从哪个岔口开始绕远。[实验方法与结果](docs/experiments.md) · [原生动作记录](benchmarks/data/native-steps.jsonl)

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
