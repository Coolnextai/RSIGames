<div align="center">

# RSIGames-Play

**面向递归自我改进（RSI）的开源打游戏智能体框架。**

智能体从每局的成败中提炼经验，在陌生局面复测，在旧策略失效时尝试新打法。

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

[English](README.md) · **简体中文** · [快速开始](#快速开始) · [马力欧评测 smb1-v2](#马力欧评测-smb1-v2) · [游戏参考](#游戏参考) · [接入自己的游戏](#接入自己的游戏)

</div>

![RSIGames-Play 框架](docs/media/rsi-framework-blue.svg)

- **单局游玩**：模型从适配器给出的动作中选择，运行时在执行前核对会话和状态版本，再向游戏读取回执。
- **跨局学习**：学习 Agent 从归档对局提炼规则，用反例修订并在未见布局复测。审核发布后，新对局可在条件匹配时使用经验。

## 快速开始

安装 Git 和 Python 3.12，即可离线验证归档对局。

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

`Verified 62 episodes, 1050 native steps.`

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

在 macOS / Linux 上使用 Node.js 24+。设置 `DEEPSEEK_API_KEY` 后运行以下命令，默认模型为 `deepseek-flash`。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python run.py --adapter sandbox --fresh
```

另开终端运行 `.venv/bin/python monitor.py`，查看每轮观察、动作和回执。其他支持流式 Chat Completions 和工具调用的服务可通过 `GAMEAGENT_API_KEY`、`GAMEAGENT_MODEL_URL`、`GAMEAGENT_MODEL` 配置。

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现以下两个函数。最小示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。 |

为评测准备可重复的起点、可核验的成功判据和独立的留出任务。学习规则应以该游戏可观察的状态和结果为依据。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

## 马力欧评测 smb1-v2

### 单次裸跑成绩

15 个模型各尝试 20 道公开短任务，每题一次。gpt-6.2-astra 和 gemini-4-neon 均通过 13 题，平均过程分分别为 69.2% 和 66.7%。过程分也计入部分完成的步骤。

![15 个模型的单次裸跑通过题数和平均过程分](docs/media/smb1-v2/single-attempt.svg)

<details>
<summary>全部 15 个模型的单次成绩</summary>

| 模型 | 通过题数 | 平均过程分 |
| --- | ---: | ---: |
| gpt-6.2-astra | 13/20 | 69.2% |
| gemini-4-neon | 13/20 | 66.7% |
| gpt-6.2-sol | 12/20 | 66.7% |
| gemini-4-carbon | 12/20 | 65.8% |
| gpt-6.1-terra | 12/20 | 63.3% |
| gemini-4-hydrogen | 9/20 | 50.0% |
| kimi-k3.1-pro | 7/20 | 35.0% |
| claude-opus-5-5 | 6/20 | 30.0% |
| glm-5.4-or | 6/20 | 30.0% |
| grok-4.7 | 5/20 | 25.0% |
| minimax-m3.1-flash | 5/20 | 25.0% |
| qwen4-max | 4/20 | 22.5% |
| claude-sonnet-5-5 | 4/20 | 20.0% |
| deepseek-v4.1-flash-1017 | 1/20 | 5.0% |
| step-5 | 1/20 | 5.0% |

</details>

### Harness 持平或提升的同预算对照

单次成绩前五名参加了重试对照。按每题最多三次的通过题数筛选，Harness 超过裸跑 Best-of-3 的有 2 个，持平的有 1 个。gpt-6.2-astra 多通过 5 题，其中 4 道是多步规划题。[全部 5 个模型的对照结果](benchmarks/smb1/README.md#结果)

![同预算下，Astra 多通过 5 题，Carbon 多通过 1 题，Terra 持平](docs/media/smb1-v2/harness-matches-or-beats-bare.svg)

<details>
<summary>查看这 3 个模型的同预算成绩</summary>

| 模型 | 单次裸跑 | 裸跑 Best-of-3 | Harness（最多 3 次） | Harness 相对 Best-of-3 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13/20 | 13/20 | 18/20 | +5 |
| gemini-4-carbon | 12/20 | 16/20 | 17/20 | +1 |
| gpt-6.1-terra | 12/20 | 14/20 | 14/20 | 0 |

</details>

**H02 避险** · gpt-6.1-terra 在同一起点无伤越过敌人。左侧裸跑失败，右侧 Harness 通过。

![H02 · gpt-6.1-terra](docs/media/smb1-v2/gpt-6.1-terra-H02-comparison-a1.gif)

[题目、判分、原始数据与录像](benchmarks/smb1/README.md)

## 游戏参考

动图展示成功片段。右栏列出接入时可参考的控制层，以及原始录屏中的成功与失败结果。括号内为片段时长。

<table width="100%">
  <thead><tr>
    <th scope="col">游戏</th>
    <th scope="col">实机片段</th>
    <th scope="col">控制层参考与录屏结果</th>
  </tr></thead>
  <tbody>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/slay-the-spire-2.jpg" width="144" alt=""><br>
      <strong>杀戮尖塔 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/slay-the-spire-2-floor-33-preview.gif" width="100%" alt="击败第 33 层首领">
    </td>
    <td width="36%">
      <a href="https://github.com/LightEnding/autoSpire">autoSpire</a><br>
      成功 · 第 33 层击败首领，进入选牌（26 秒）。<br>
      失败 · 第 48 层首领战败（28 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/overcooked-2.jpg" width="144" alt=""><br>
      <strong>胡闹厨房 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" width="100%" alt="双人协作完成 2-5 关">
    </td>
    <td width="36%">
      <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef</a><br>
      成功 · 2-5 关双人协作，483 分（16 秒）。<br>
      失败 · 同关厨房起火，−65 分（16 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/dave-the-diver.jpg" width="144" alt=""><br>
      <strong>潜水员戴夫</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/dave-the-diver-fishing-preview.gif" width="100%" alt="水下捕获大鱼">
    </td>
    <td width="36%">
      <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a><br>
      成功 · 水下捕获大鱼（12 秒）。<br>
      失败 · 氧气耗尽，潜水结束（24 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/gta-v.jpg" width="144" alt=""><br>
      <strong>GTA V</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/gta-v-crystal-maze-preview.gif" width="100%" alt="完成「冰毒迷宫」任务">
    </td>
    <td width="36%">
      <a href="https://github.com/scripthookvdotnet/scripthookvdotnet">Script&#8203;HookV&#8203;DotNet</a><br>
      成功 · 「冰毒迷宫」任务通过（43 秒）。<br>
      失败 · 同任务中角色阵亡（39 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/rdr2.jpg" width="144" alt=""><br>
      <strong>荒野大镖客 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/rdr2-train-jump-preview.gif" width="100%" alt="跃上行驶中的火车">
    </td>
    <td width="36%">
      <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a><br>
      成功 · 从山脊跃上行驶的火车（30 秒）。<br>
      失败 · 从同一山脊起跳，跌落铁轨（28 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/cyberpunk-2077.jpg" width="144" alt=""><br>
      <strong>赛博朋克 2077</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif" width="100%" alt="步行抵达丽姿酒吧">
    </td>
    <td width="36%">
      <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a><br>
      成功 · 提前下车，步行抵达丽姿酒吧（43 秒）。<br>
      失败 · 驾车前往时撞车，角色死亡（30 秒）。
    </td>
  </tr>
  </tbody>
</table>

六款商业游戏中，优先接入《杀戮尖塔 2》。超级马力欧兄弟的 20 题成绩与逐帧数据见 [smb1-v2 评测](benchmarks/smb1/README.md)。

评测任务需能程序化复位、自动判定成功、固定版本，并由第三方复现。商业游戏在展示赛道单列。[完整游戏参考](docs/games.md)

## 路线图

- **框架** · 开展首个跨局经验收益对照实验，记录新布局上的成功与退化。
- **评测** · v3 引入独立封存场景、基线锚点、每题五局、按题计算区间和手柄回放核验。整关与实时赛道后续接入。
- **游戏** · 优先接入《杀戮尖塔 2》，再用有途中回执的持续动作适配实时游戏。

## 参与贡献

欢迎贡献游戏适配器、评测场景标定和新游戏提议。[贡献指南](CONTRIBUTING.md)

<details>
<summary>本地测试（无需模型密钥）</summary>

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

</details>

## 许可与鸣谢

[Apache License 2.0](LICENSE)。[依赖许可](docs/licenses/) · 感谢 [@JunyeZzzz](https://github.com/JunyeZzzz) 和 [@belfiore04](https://github.com/belfiore04).
