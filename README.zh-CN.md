<div align="center">

# RSIGames-Play：自我改进的开源打游戏智能体框架

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

[English](README.md) · **简体中文**

</div>

![蓝金色角色与环绕她的游戏场景](docs/media/rsigames-play-hero.png)

RSIGames-Play 让智能体从对局中学习。它把模型选择的动作与游戏返回的实际结果配对，从失败记录中提取条件规则，再用成功记录检查反例。规则冻结后，可以在相同任务和预算下开关提示，检查它是否帮助模型完成任务。[学习层设计](docs/learning.md)

**同一套框架，可以接入不同游戏。** 每款游戏通过适配器的 `observe` 提供可见状态和可选动作，通过 `act` 执行动作并返回实际结果。运行时、对局记录和回放核验流程可以复用。新游戏的任务起点和成功判据由适配器开发者定义。

![RSIGames-Play 框架](docs/media/rsi-framework-zh.svg)

- **打游戏层**在执行前核对会话和状态版本，执行后向游戏读取回执，记录这一步实际发生了什么。
- **学习层**把经验保存为带条件和证据的规则。支持经验提示的适配器可以启用指定版本，复测时也可以关闭提示，对比同一模型的表现。
- **下一步**是让评测结果反馈到学习层，改变它提出和筛选规则的方法，再用新的留出任务检验。这个环节是项目的递归自我改进（RSI）目标。[学习层设计](docs/learning.md)

### 和端到端视觉模型有什么不同

视觉模型可以在 Play 中负责看画面、选动作。下面以重新训练或微调视觉策略为例，说明两种改进方式各自作用在哪一层。

| 维度 | 训练视觉策略 | Play 的跨局学习 |
| --- | --- | --- |
| 改进什么 | 用训练数据更新模型权重 | 用对局证据更新 Harness 中的条件规则 |
| 怎样检查一次改动 | 用相同任务比较不同模型版本 | 查看规则、触发条件和来源对局，固定模型做开关对照 |
| 怎样确认动作结果 | 取决于游戏接口提供的反馈 | 适配器执行前核对状态，执行后读取游戏回执 |
| 更换模型后 | 需要验证新模型的视觉判断和动作选择 | 规则和测试任务可保留，在新模型上重新检验收益 |
| 接入条件 | 模型需要能处理画面并输出游戏可用的动作 | 模型服务需支持流式 Chat Completions 和工具调用；视觉任务还需支持图像输入 |

### 现在有什么

- **可运行的框架**包括游戏运行时、监控面板和离线学习脚本。可以从沙盒、出租车或基于 MiniGrid 的开门环境入手。[快速开始](#快速开始)
- **学习示例**用 MiniGrid 对局演示如何从失败动作提取规则、用反例收窄条件，再核对冻结规则的命中和误报。[运行示例](docs/learning.md)
- **游戏参考**收录六款商业游戏的实机动图、成功与失败录像，以及候选控制接口。首个计划接入的是《杀戮尖塔 2》。[查看游戏参考](#游戏参考)

## 快速开始

安装 Git 和 Python 3.12，即可离线验证归档对局。

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

全部回放通过后，最后一行应为 `Verified 62 episodes, 1050 native steps.`。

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

### 让模型玩一局

在 macOS 或 Linux 上运行需要 Node.js 24+ 和 DeepSeek 密钥。默认模型为 `deepseek-flash`。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='你的密钥'
.venv/bin/python run.py --adapter sandbox --fresh
```

另开终端运行 `.venv/bin/python monitor.py`，查看每轮观察、动作和回执。其他支持流式 Chat Completions 和工具调用的服务可通过 `GAMEAGENT_API_KEY`、`GAMEAGENT_MODEL_URL`、`GAMEAGENT_MODEL` 配置。

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现以下两个函数。最小示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。 |

正式评测还需可重复的起点、可核验的成功判据和独立留出任务。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

## 游戏参考

动图展示成功片段。右栏列出可参考的控制层、成功与失败的完整录像及片段时长。

<table width="100%">
  <thead><tr>
    <th scope="col">游戏</th>
    <th scope="col">实机片段</th>
    <th scope="col">控制接口参考与录屏结果</th>
  </tr></thead>
  <tbody>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/slay-the-spire-2.jpg" width="144" alt="杀戮尖塔 2 封面"><br>
      <strong>杀戮尖塔 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/slay-the-spire-2-floor-33-preview.gif" width="100%" alt="击败第 33 层首领">
    </td>
    <td width="36%">
      <a href="https://github.com/LightEnding/autoSpire">autoSpire</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33.mp4">成功</a> · 第 33 层击败首领，进入选牌（26 秒）。<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33-failure.mp4">失败</a> · 第 48 层首领战败（28 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/overcooked-2.jpg" width="144" alt="胡闹厨房 2 封面"><br>
      <strong>胡闹厨房 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" width="100%" alt="双人协作完成 2-5 关">
    </td>
    <td width="36%">
      <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5.mp4">成功</a> · 2-5 关双人协作，483 分（16 秒）。<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5-failure.mp4">失败</a> · 同关厨房起火，−65 分（16 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/dave-the-diver.jpg" width="144" alt="潜水员戴夫 封面"><br>
      <strong>潜水员戴夫</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/dave-the-diver-fishing-preview.gif" width="100%" alt="水下捕获大鱼">
    </td>
    <td width="36%">
      <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing.mp4">成功</a> · 水下捕获大鱼（12 秒）。<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing-failure.mp4">失败</a> · 氧气耗尽，潜水结束（24 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/gta-v.jpg" width="144" alt="GTA V 封面"><br>
      <strong>GTA V</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/gta-v-crystal-maze-preview.gif" width="100%" alt="完成「冰毒迷宫」任务">
    </td>
    <td width="36%">
      <a href="https://github.com/scripthookvdotnet/scripthookvdotnet">Script&#8203;HookV&#8203;DotNet</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze.mp4">成功</a> · 「冰毒迷宫」任务通过（43 秒）。<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze-failure.mp4">失败</a> · 同任务中角色阵亡（39 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/rdr2.jpg" width="144" alt="荒野大镖客 2 封面"><br>
      <strong>荒野大镖客 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/rdr2-train-jump-preview.gif" width="100%" alt="跃上行驶中的火车">
    </td>
    <td width="36%">
      <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump.mp4">成功</a> · 从山脊跃上行驶的火车（30 秒）。<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump-failure.mp4">失败</a> · 从同一山脊起跳，跌落铁轨（28 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/cyberpunk-2077.jpg" width="144" alt="赛博朋克 2077 封面"><br>
      <strong>赛博朋克 2077</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif" width="100%" alt="步行抵达丽姿酒吧">
    </td>
    <td width="36%">
      <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar.mp4">成功</a> · 提前下车，步行抵达丽姿酒吧（43 秒）。<br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar-failure.mp4">失败</a> · 驾车前往时撞车，角色死亡（30 秒）。
    </td>
  </tr>
  </tbody>
</table>

六款商业游戏用于实机展示，优先接入《杀戮尖塔 2》。进入评测排名的任务需能程序化复位、自动判定成功、固定版本，并可由第三方复现。[完整游戏参考](docs/games.md)

## 路线图

1. **让第三方复现一次任务。** 发布运行器与适配器版本、初始状态、模型输入、动作记录和成功判据。用记录的动作重放任务，检查能否得到相同的终局和评分。
2. **在相同预算下比较三种配置。** 固定局内模型和任务，从同一初始状态分别运行裸跑、基础 Harness 和启用冻结规则的 Harness。把训练和重试都计入总预算，报告各组的任务完成率、动作成本和出现退步的任务。
3. **验证学习方法能否逐轮改进。** 让上一轮的失败与反例参与下一轮规则的提炼和筛选。在每轮新留出的任务上，与固定提取方法做同预算对照，记录规则版本、收益和退步。[学习层设计](docs/learning.md)
4. **在商业游戏中验证规则迁移。** 优先接入《杀戮尖塔 2》，实现可复位、可自动判分的任务，再测试哪些规则能迁移。随后为实时游戏加入可中止的持续动作，由适配器报告途中进展和实际停止位置。[游戏接入计划](docs/games.md)

## 参与贡献

欢迎贡献游戏适配器、评测场景标定和新游戏提议。[贡献指南](CONTRIBUTING.md)

<details>
<summary>本地测试（无需模型密钥）</summary>

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v  # 历史短任务题集
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

</details>

## 许可与鸣谢

[Apache License 2.0](LICENSE)。[依赖许可](docs/licenses/) · 感谢 [@JunyeZzzz](https://github.com/JunyeZzzz) 和 [@belfiore04](https://github.com/belfiore04)。
