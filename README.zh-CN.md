<div align="center">

# RSIGames-Play：跨局自我改进的开源打游戏智能体框架

[![Verify](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml/badge.svg)](https://github.com/Coolnextai/RSIGames-Play/actions/workflows/verify.yml) ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![Node 24+](https://img.shields.io/badge/Node-24%2B-339933) [![Apache 2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE) [![加入 Discord 社区](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fdiscord.com%2Fapi%2Fv10%2Finvites%2F2MECXbC6Q%3Fwith_counts%3Dtrue&query=%24.approximate_presence_count&suffix=%20online&label=Chat%20on%20Discord&logo=discord&logoColor=white&color=5865F2)](https://discord.gg/2MECXbC6Q)

[English](README.md) · **简体中文**

</div>

![蓝金色角色与环绕她的游戏场景](docs/media/rsigames-play-hero.png)

RSIGames-Play 让智能体把上一局的教训带到下一局。学习层从游戏回执中找出哪些动作在什么条件下会失败，把它们提炼成带条件和证据的规则；规则冻结并复测有效后，放回打游戏的 Harness，在相同条件下提醒模型。模型本身不变，变得更好的是它所用的 Harness。

> **马力欧实测。** 同样由 DeepSeek 操作，基础 Harness 在三个起跑时机上的均分为 **13.19，0/3 通关**。加载 Astra 修订的冻结规则后，均分为 **98.50，3/3 通关**。后者额外用了 10 局训练，跨关收益仍待验证。[查看复测成绩与录像](#冻结规则后的复测)

**同一套框架，可以接入不同游戏。** 每款游戏通过适配器的 `observe` 提供可见状态和可选动作，通过 `act` 执行动作并返回实际结果。运行时、对局记录和回放核验流程可以复用。新游戏的任务起点和成功判据由适配器开发者定义。

![RSIGames-Play 框架](docs/media/rsi-framework-zh.svg)

- **打游戏层**在执行前核对会话和状态版本，执行后向游戏读取回执，记录这一步实际发生了什么。
- **学习层**把经验保存为带条件和证据的规则。支持经验提示的适配器可以启用指定版本，复测时也可以关闭提示，对比同一模型的表现。
- **下一步**是让评测结果反馈到学习层，改变它提出和筛选规则的方法，再用新的留出任务检验。这个环节是项目的递归自我改进（RSI）目标。[学习层设计](docs/learning.md)

### 现在有什么

- **可运行的框架**包括游戏运行时、监控面板和离线学习脚本。可以从沙盒、出租车或基于 MiniGrid 的开门环境入手。[快速开始](#快速开始)
- **马力欧整关评测**比较 15 个模型在裸跑和基础 Harness 下的推进距离与得分，并报告由 Astra 或 Neon 修订规则、DeepSeek 执行的冻结复测结果。[查看整关榜](#马力欧实时整关评测)
- **游戏参考**收录六款商业游戏的实机动图、成功录像，以及候选控制接口。首个计划接入的是《杀戮尖塔 2》。[查看游戏参考](#游戏参考)

## 快速开始

安装 Git 和 Python 3.12，即可离线验证归档对局。CI 使用 Python 3.12，以下离线回放也已在 macOS 的 Python 3.13 上验证通过。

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

在 macOS 或 Linux 上运行需要 Node.js 24+ 和 DeepSeek 密钥。默认模型为 `deepseek-flash`。 实时运行器使用 POSIX 文件锁。Windows 用户可在 WSL 的 Linux 环境中按下列命令运行。上面的原生 PowerShell 命令用于离线回放。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='你的密钥'
.venv/bin/python run.py --adapter sandbox --fresh
```

另开终端运行 `.venv/bin/python monitor.py`，查看每轮观察、动作和回执。其他支持流式 Chat Completions 和工具调用的服务可通过 `GAMEAGENT_API_KEY`、`GAMEAGENT_MODEL_URL`、`GAMEAGENT_MODEL` 配置。

## 马力欧实时整关评测

本组数据来自独立的 `gameagent / learning-layer-v2` 马力欧实验。SMB1 运行器通过 `gym-super-mario-bros` 和 `nes-py` 以 45 帧/秒连续运行。每局一条命，从 X=40 出发，目标是 X=3161 的旗杆。裸跑和基础 Harness 使用相同的三个起跑时机。

45 局裸跑均在第一只栗子怪处结束，最远 X=315，得 6.17 分。使用基础 Harness 后，15 个模型的均分为 10.10 至 18.66，均未通关。图中空心点是单局成绩，菱形是三局均分。按均分排序，第 3 至 5 位的 gemini-4-carbon、gpt-6.2-astra 和 gpt-6.2-sol 分别为 15.71、15.70 和 15.67，最大分差仅 0.04。

<details>
<summary>评测局限与待补对照</summary>

- 仓库提供逐局索引、计分核验脚本和代表录像。独立实验的原运行器、基础 Harness、规则修订源码及逐帧操作日志尚待公开。报告记录了配对回放与冻结复测，现有材料不足以核验框架图中的反例收窄和维护者审核。
- 逐局记录缺少平均决策延迟和首个有效按键的物理帧号，无法据此判断裸跑失败是否由模型响应速度导致。
- 每个模型每档只有三局，细小的均分差异不足以判断能力高低。
- 学习组额外获得 5 或 10 局训练。要单独估计规则的贡献，还缺一组给予基础 Harness 同样 10 局练习机会、关闭规则提取的对照。
- 跨关测试还缺 DeepSeek 使用基础 Harness、分别预热 13 和 37 帧的两局对照。

</details>

![15 个模型的基础 Harness 均分，虚线表示裸跑均分 6.17](docs/media/mario/basic-harness-zh.svg)

<details>
<summary>15 个模型的均分、推进距离与三局得分</summary>

| 模型 | 基础 Harness 均分 | 平均最远 X | 三局得分（s1 / s2 / s3） |
| --- | ---: | ---: | --- |
| gemini-4-hydrogen | 18.66 | 872 | 19.3 / 18.5 / 18.3 |
| gemini-4-neon | 16.95 | 796 | 19.3 / 15.8 / 15.8 |
| gemini-4-carbon | 15.71 | 741 | 15.7 / 15.7 / 15.7 |
| gpt-6.2-astra | 15.70 | 740 | 15.3 / 16.1 / 15.7 |
| gpt-6.2-sol | 15.67 | 739 | 15.3 / 15.7 / 16.0 |
| gpt-6.1-terra | 14.50 | 687 | 12.5 / 15.3 / 15.7 |
| step-5 | 14.36 | 680 | 12.4 / 15.3 / 15.3 |
| kimi-k3.1-pro | 13.97 | 663 | 15.7 / 12.4 / 13.7 |
| deepseek-v4.1-flash-1017 | 13.19 | 628 | 8.9 / 15.4 / 15.3 |
| qwen4-max | 12.33 | 590 | 12.5 / 15.3 / 9.2 |
| grok-4.7 | 12.31 | 589 | 12.4 / 9.2 / 15.3 |
| claude-sonnet-5-5 | 11.69 | 561 | 13.7 / 12.5 / 8.9 |
| claude-opus-5-5 | 10.68 | 516 | 8.9 / 10.7 / 12.4 |
| glm-5.4-or | 10.25 | 497 | 9.5 / 8.9 / 12.4 |
| minimax-m3.1-flash | 10.10 | 490 | 8.9 / 8.9 / 12.4 |

裸跑时，模型读取当前状态并选择一个固定帧数的动作。基础 Harness 会在首次遇险时把控制权交还模型，并在等待决策时允许原地防守。每局结束即清空动作记录。

三个起跑时机分别预热 11、29、47 帧。未通关按最远有效推进比例乘以 70 计分，最高 69.9 分。通关得 80 分，另加状态分（最多 5 分）和速度分（最多 15 分）。表中单局分数保留一位小数。模型标识沿用原始成绩汇总，逐局调用日期和更细的服务端版本未随索引发布。

</details>

### 冻结规则后的复测

**局内操作模型同为 `deepseek-v4.1-flash-1017`。使用基础 Harness 时，DeepSeek 均分 13.19，0/3 通关。加载 Astra 经十轮学习修订的规则（v5）后，DeepSeek 均分 98.50，3/3 通关。** 这 85.31 分的差额包含额外十局训练。按相同的五轮学习预算比较，DeepSeek 使用 Neon 规则时均分 67.09，使用 Astra 规则时均分 40.04，两组均为 0/3。所有配置都在 s1–s3 三个起跑时机上复测。

![DeepSeek 基础 Harness 基线 13.19。冻结后三局同关复测：五轮 Neon 67.09 分、0/3 通关，五轮 Astra 40.04 分、0/3 通关，十轮 Astra 98.50 分、3/3 通关。](docs/media/mario/learning-layer-zh.svg)

| 学习层模型 | 学习轮数 · 版本 | 同关三局得分（s1 / s2 / s3） | 同关通关 | 跨关均分（2 局） |
| --- | ---: | --- | ---: | ---: |
| DeepSeek 基础 Harness（无学习规则） | 0 | 8.86 / 15.36 / 15.34 | 0/3 | 待测 |
| gemini-4-neon | 5 · v4 | 67.24 / 67.02 / 67.02 | 0/3 | 19.91 |
| gpt-6.2-astra | 5 · v4 | 40.04 / 40.04 / 40.04 | 0/3 | 19.76 |
| gpt-6.2-astra | 10 · v5 | 98.50 / 98.50 / 98.50 | 3/3 | 19.76 |

同关复测中，两个 Astra 版本各自的三局得分完全相同，Neon 版本三局仅相差 0.22 分。这三个起跑时机下的结果一致性较高，更广泛起点上的稳定性仍需验证。

跨关留出测试使用预热 13、37 帧的两个起点，三个版本均未通关。DeepSeek 在相同起点上使用基础 Harness 的对照尚缺，因此规则在新关卡上的收益方向仍未知。

### 代表录像与逐局成绩

DeepSeek 使用 Astra 十轮规则（v5）在种子 s1 夺旗。下图是录像的最后五秒。

![DeepSeek 使用 Astra 十轮规则在同关复测中夺旗](docs/media/smb1-world-1-1/astra-v5-flag-preview.gif)

| 对照 | 同一起跑种子 s1 的录像（单局得分） |
| --- | --- |
| 前两档由 Astra 操作，第三档由 DeepSeek 执行 Astra 规则 | [裸跑 6.17](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-bare-1-1-s1.mp4) · [基础 Harness 15.34](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-basic-1-1-s1.mp4) · [学习 10 轮 98.50](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-10-blind-1-1-s1.mp4) |
| 学习 5 轮后复测 | [Neon 67.24](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/neon-learning-5-blind-1-1-s1.mp4) · [Astra 40.04](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-5-blind-1-1-s1.mp4) |
| 基础 Harness 均分第一 | [Hydrogen 19.27](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/hydrogen-basic-1-1-s1.mp4) |

DeepSeek 在训练第 5 轮使用 Astra 的 v4 规则首次夺旗（98.50 分）。冻结 v4 后，三个复测起点均停在 X=1825。Astra 在第 7 轮修订出 v5，此后第 8 至 10 轮沿用该版本，DeepSeek 三局均夺旗。第 10 轮结束后冻结 v5，DeepSeek 又在三个复测起点全部通关。[第 5 轮学习录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-5-training-1-1.mp4) · [第 5 轮冻结后的 s1 录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-5-blind-1-1-s1.mp4) · [10 轮版跨关测试](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v2/astra-learning-10-blind-1-2-s1.mp4)

<details>
<summary>逐轮训练得分与冻结复测</summary>

![DeepSeek 使用 Astra 规则在训练第 5 轮得 98.50，同关复测均分 40.04，第 10 轮版本复测均分 98.50。](docs/media/smb1-world-1-1/training-zh.svg)

</details>

逐局索引共 120 局：45 局裸跑、45 局基础 Harness、15 局学习和 15 局冻结后评测。评测汇总记载，前两组共 90 局均留存操作日志与 30 fps 录像，录像通过了 ffprobe 检查。公开的 8 段代表录像选自全部 120 局，包括 1 局裸跑、2 局基础 Harness 和 5 局学习或复测。CSV 列出每局得分、最远 X 和原始录像的 SHA-256。[逐局成绩 CSV](benchmarks/smb1-world-1-1/runs.csv)

[复算脚本与字段来源](benchmarks/smb1-world-1-1/README.md) · [历史短任务题集 smb1-v2](benchmarks/smb1/README.md)

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现以下两个函数。最小示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。 |

正式评测还需可重复的起点、可核验的成功判据和独立留出任务。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

<details>
<summary>和端到端视觉模型有什么不同</summary>

视觉模型可以在 Play 中负责看画面、选动作。下面以重新训练或微调视觉策略为例，说明两种改进方式各自作用在哪一层。

| 维度 | 训练视觉策略 | Play 的跨局学习 |
| --- | --- | --- |
| 改进什么 | 用训练数据更新模型权重 | 用对局证据更新 Harness 中的条件规则 |
| 怎样检查一次改动 | 用相同任务比较不同模型版本 | 查看规则、触发条件和来源对局，固定模型做开关对照 |
| 怎样确认动作结果 | 取决于游戏接口提供的反馈 | 适配器执行前核对状态，执行后读取游戏回执 |
| 更换模型后 | 需要验证新模型的视觉判断和动作选择 | 规则和测试任务可保留，在新模型上重新检验收益 |
| 接入条件 | 模型需要能处理画面并输出游戏可用的动作 | 模型服务需支持流式 Chat Completions 和工具调用；视觉任务还需支持图像输入 |

</details>

## 游戏参考

动图展示成功片段。右栏给出控制接口和成功录像链接。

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
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33.mp4">成功</a> · 第 33 层击败首领，进入选牌（26 秒）。
    </td>
  </tr>
  <tr>
    <td align="center" width="24%">
      <img src="docs/media/game-cases/covers/overcooked-2.jpg" width="144" alt="胡闹厨房 2 封面"><br>
      <strong>胡闹厨房 2</strong>
    </td>
    <td align="center" width="40%">
      <img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" width="100%" alt="双人协作完成订单">
    </td>
    <td width="36%">
      <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef</a><br>
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5.mp4">成功</a> · 双人协作，483 分（16 秒）。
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
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing.mp4">成功</a> · 水下捕获大鱼（12 秒）。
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
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze.mp4">成功</a> · 「冰毒迷宫」任务通过（43 秒）。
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
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump.mp4">成功</a> · 从山脊跃上行驶的火车（30 秒）。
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
      <a href="https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar.mp4">成功</a> · 提前下车，步行抵达丽姿酒吧（43 秒）。
    </td>
  </tr>
  </tbody>
</table>

六款商业游戏用于实机展示，优先接入《杀戮尖塔 2》。进入评测排名的任务需能程序化复位、自动判定成功、固定版本，并可由第三方复现。[完整游戏参考](docs/games.md)

## 参与贡献

欢迎贡献游戏适配器、评测场景标定和新游戏提议。[贡献指南](CONTRIBUTING.md)

<details>
<summary>本地测试（无需模型密钥）</summary>

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python benchmarks/smb1-world-1-1/score.py
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v  # 历史短任务题集
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

</details>

## 许可与鸣谢

[Apache License 2.0](LICENSE)。[依赖许可](docs/licenses/) · [游戏素材来源](docs/licenses/game-media.md) · 感谢 [@JunyeZzzz](https://github.com/JunyeZzzz) 和 [@belfiore04](https://github.com/belfiore04)。
