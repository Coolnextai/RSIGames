<div align="center">

# RSIGames-Play：自我改进的开源打游戏智能体框架

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

[English](README.md) · **简体中文**

</div>

![蓝金色角色与环绕她的游戏场景](docs/media/rsigames-play-hero.png)

RSIGames-Play 让智能体把上一局的教训带到下一局。学习层从游戏回执中找出哪些动作在什么条件下容易失败，再用成功记录寻找反例，在未见过的布局上复测。维护者审核后，这条经验就能进入打游戏的 Harness（控制层），在相同条件下提醒模型。比如在 MiniGrid 的 LavaGap 中，只有前方是熔岩时，模型才会收到「向前一步曾导致立即失败」的提示。[查看这条规则及其对局证据](examples/minigrid/experience/lavagap-v1.json)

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

马力欧实验说明了为什么要做对照。在每题最多三次的相同预算下，gpt-6.2-astra 独立重试通过 13 题，使用人工设计的视觉 Harness 通过 18 题；gpt-6.2-sol 则从 16 题降至 12 题。[查看五个模型的完整对照](#harness-与独立重试对照)

### 现在有什么

- **可运行的框架**包括游戏运行时、监控面板和离线学习脚本。可以从沙盒、出租车或基于 MiniGrid 的开门环境入手。[快速开始](#快速开始)
- **马力欧评测**覆盖两种任务。1-1 整关榜比较 15 个模型在实时操作下能走多远，另有两个模型的学习层盲测成绩。20 道短任务考查跳跃、避险和规划等能力，531 次尝试可离线复算。[整关榜](#马力欧-1-1-实时整关评测) · [短任务与复核](benchmarks/smb1/README.md)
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

## 马力欧 1-1 实时整关评测

每个模型从 X=40 出发，用一条命跑向 X=3161 的旗杆，游戏以 45 帧/秒连续运行。裸跑和基础单局 Harness 各用相同的三个起跑种子，共 90 局。裸跑时，15 个模型的平均最远位置都是 X=315，均分都是 6.17。加上基础 Harness 后，所有模型都走得更远，**gemini-4-hydrogen** 以 **18.66 分、平均最远 X=872** 排第一。两档均无通关。

![15 个模型的基础 Harness 均分，虚线表示裸跑均分 6.17](docs/media/smb1-world-1-1/basic-harness-zh.svg)

<details>
<summary>15 个模型的排名、推进距离与三局得分</summary>

| 排名 | 模型 | 基础 Harness 均分 | 比裸跑多得 | 平均最远 X | 三局得分（s1 / s2 / s3） |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | gemini-4-hydrogen | 18.66 | +12.49 | 872 | 19.3 / 18.5 / 18.3 |
| 2 | gemini-4-neon | 16.95 | +10.78 | 796 | 19.3 / 15.8 / 15.8 |
| 3 | gemini-4-carbon | 15.71 | +9.54 | 741 | 15.7 / 15.7 / 15.7 |
| 4 | gpt-6.2-astra | 15.70 | +9.53 | 740 | 15.3 / 16.1 / 15.7 |
| 5 | gpt-6.2-sol | 15.67 | +9.50 | 739 | 15.3 / 15.7 / 16.0 |
| 6 | gpt-6.1-terra | 14.50 | +8.33 | 687 | 12.5 / 15.3 / 15.7 |
| 7 | step-5 | 14.36 | +8.19 | 680 | 12.4 / 15.3 / 15.3 |
| 8 | kimi-k3.1-pro | 13.97 | +7.80 | 663 | 15.7 / 12.4 / 13.7 |
| 9 | deepseek-v4.1-flash-1017 | 13.19 | +7.02 | 628 | 8.9 / 15.4 / 15.3 |
| 10 | qwen4-max | 12.33 | +6.16 | 590 | 12.5 / 15.3 / 9.2 |
| 11 | grok-4.7 | 12.31 | +6.14 | 589 | 12.4 / 9.2 / 15.3 |
| 12 | claude-sonnet-5-5 | 11.69 | +5.52 | 561 | 13.7 / 12.5 / 8.9 |
| 13 | claude-opus-5-5 | 10.68 | +4.51 | 516 | 8.9 / 10.7 / 12.4 |
| 14 | glm-5.4-or | 10.25 | +4.08 | 497 | 9.5 / 8.9 / 12.4 |
| 15 | minimax-m3.1-flash | 10.10 | +3.93 | 490 | 8.9 / 8.9 / 12.4 |

三个种子的起跑预热分别为 11、29、47 帧。所有模型的裸跑单局得分按一位小数均为 6.2。满分 100，未通关按最远有效推进比例乘以 70 计分，最高 69.9。通关得 80 分，另加状态分（最多 5 分）和速度分（最多 15 分）。评测汇总记载这 90 局均有操作日志及 30 fps 录像，录像均通过 ffprobe 检查。

</details>

### 学习层盲测

只有两个模型报告了加入学习层后的盲测成绩。两者的测试轮数不同，表中增分均相对于各自 6.17 分的裸跑基线。

| 模型 | 轮数 | 学习层均分 | 通关率 | 比裸跑多得 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 10 | 98.50 | 100% | +92.33 |
| gemini-4-neon | 5 | 67.09 | 0% | +60.92 |

## 马力欧评测 smb1-v2

15 个模型各跑 20 道公开题，单次最多通过 **13 题**。在每题最多三次的相同预算下，gpt-6.2-astra 独立重试通过 **13 题**，使用 Harness 通过 **18 题**。

### PlayBench 题集与评测方法

PlayBench 是本仓库的游戏评测题集。2026-12-02 发布的 `smb1-v2` 在《超级马力欧兄弟》中测试五项能力，每项四题。每题从指定起点开始，按游戏帧记录按键和事件。

| 能力与题号 | 怎样才算通过 |
| --- | --- |
| 跳跃 J01–J04 | 落在目标区，并连续着地 4 帧。 |
| 避险 H01–H04 | 无伤越过敌人，抵达标线。 |
| 指令遵循 G01–G04 | G01/G03 要绕开标记金币；G02/G04 要先取币再过线。 |
| 多步规划 P01–P04 | 依次顶开标记方块、取得蘑菇、以强化形态过线。 |
| 失误恢复 R01–R04 | 从正常接近或已出现失误的起点出发，用一条命过线。 |

<details>
<summary>观察、动作与计分方式</summary>

**模型怎样操作？** 每次决策只看最近 4 帧带标线的画面、本题中文指令和上一步按键，再选一种按键组合，持续 4、8、12、16、20 或 24 帧。独立重试和 Harness 都最多尝试三次，看到的画面、可用的按键和时长相同。Harness 加入视觉子目标、卡顿自检和失败画面反思。

**怎样算分？** 完整达成目标计为通过。平均过程分给 20 题相同权重，也计入部分完成的步骤。例如 G02 取到金币记 0.5 分，随后过线记满 1 分。

</details>

运行 `python3 benchmarks/smb1/score.py` 可从逐帧事件离线复算 531 次尝试（300 次单跑、65 次额外独立重试、166 次 Harness），无需 ROM 或模型密钥。重新运行模型还需原运行器、模拟器版本、存档标定和模型参数。

[复现范围](benchmarks/smb1/README.md#复现资料的范围) · [20 题清单](benchmarks/smb1/cases.json) · [逐次原始记录](benchmarks/smb1/results/2026-12-02/attempts.jsonl.gz)

### 单次裸跑成绩

![15 个模型的单次裸跑通过题数和平均过程分](docs/media/smb1-v2/single-attempt-zh.svg)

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

### Harness 与独立重试对照

单次成绩前五名参加同预算对照。与裸跑 Best-of-3 相比，使用 Harness 后两个模型多通过题目，一个持平，两个减少。Astra 多通过的五题中有四道多步规划题，Sol 少通过四题。

本次实验采用人工设计的视觉 Harness，独立于 Play 运行时。学习层在 1-1 整关上的盲测结果见[整关榜](#马力欧-1-1-实时整关评测)。

![五个模型的单次裸跑、独立重试与 Harness 通过题数](docs/media/smb1-v2/top5-zh.svg)

<details>
<summary>查看五个模型的同预算成绩</summary>

| 模型 | 单次裸跑 | 裸跑 Best-of-3 | Harness（最多 3 次） | Harness 相对独立重试 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13/20 | 13/20 | 18/20 | +5 |
| gemini-4-carbon | 12/20 | 16/20 | 17/20 | +1 |
| gpt-6.1-terra | 12/20 | 14/20 | 14/20 | 0 |
| gemini-4-neon | 13/20 | 18/20 | 16/20 | −2 |
| gpt-6.2-sol | 12/20 | 16/20 | 12/20 | −4 |

</details>

**P01 多步规划** · gpt-6.2-astra 要依次顶开标记方块、取得蘑菇、以强化形态过线。三次裸跑均在第 16 帧失败。动图并排展示首次尝试：左侧裸跑结束后定格，右侧 Harness 在第 372 帧过线。

![Astra 的 P01 首次尝试，左侧裸跑失败，右侧 Harness 完成三步目标](docs/media/smb1-v2/gpt-6.2-astra-P01-comparison-a1.gif)

[题目、判分、原始数据与录像](benchmarks/smb1/README.md)

## 游戏参考

动图展示成功片段。右栏列出可参考的控制层、成功与失败的完整录像及片段时长。

<table width="100%">
  <thead><tr>
    <th scope="col">游戏</th>
    <th scope="col">实机片段</th>
    <th scope="col">控制层参考与录屏结果</th>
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

- **框架** · 在新布局上用同一模型对照学习层改写前后的 Harness，记录收益与退化。
- **学习** · 根据评测结果修订经验的提炼和筛选方法，并检验经验能否跨游戏迁移。
- **评测** · v3 优先开源 SMB1 运行器并发布存档标定，再引入独立封存场景、基线锚点、每题五局、按题计算区间和手柄回放核验。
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

[Apache License 2.0](LICENSE)。[依赖许可](docs/licenses/) · 感谢 [@JunyeZzzz](https://github.com/JunyeZzzz) 和 [@belfiore04](https://github.com/belfiore04)。
