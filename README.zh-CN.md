# RSIGames-Play

[English](README.md) · **简体中文**

**面向递归自我改进（RSI）的开源打游戏智能体框架。**

我们的目标是让 AI 在游戏中自主学习、持续进化。我们希望它能从每一局的成败中积累经验，面对陌生局面时判断哪些经验仍然适用，在原有策略失效时探索新的打法。

## 框架分层

![面向递归自我改进（RSI）的打游戏智能体框架。打游戏 Agent 根据现场选择动作。学习 Agent 从回放中提取规则，维护者审核后供下一局使用。虚线展示递归改进的设计目标：根据评测修订学习方法，在新任务上与旧方法对照，验证有效后用于下一轮。](docs/media/rsi-framework-blue.svg)

| 模块 | v0.1 的工作方式 |
| --- | --- |
| 打游戏 Agent · 单局运行 | 接入游戏时编写适配器。策略 Agent 调用 LLM 从当前候选中选择动作，动作控制在提交前复核会话、版本和有效期，以游戏回执确认结果。 |
| 学习 Agent · 跨局学习 | 离线脚本根据归档对局提取规则，用反例修订，在未见布局上复测。维护者审核发布后，启用经验的对局只在条件匹配时提示策略 Agent。 |

## 快速开始

安装 Git 和 Python 3.12 后，按操作系统运行以下命令，即可离线验证归档对局，无需模型密钥。

**Windows PowerShell**

```powershell
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe benchmarks/replay.py
```

**macOS / Linux**

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

回放会逐步核对游戏状态、奖励和终局标记。当前归档全部通过时，最后一行是 `Verified 62 episodes, 1050 native steps.`。

## 让模型玩一局

在线游玩使用 macOS 或 Linux。完成 Python 环境配置后，准备 Node.js 24+、npm 和模型密钥。默认模型为 DeepSeek 的 `deepseek-flash`。如使用其他支持流式 Chat Completions 和工具调用的服务，设置 `GAMEAGENT_API_KEY`、`GAMEAGENT_MODEL_URL` 和 `GAMEAGENT_MODEL`。环境变量沿用上游的 `GAMEAGENT_` 前缀。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='你的密钥'

mkdir -p local
world=$(mktemp -d "$PWD/local/sandbox.XXXXXX")
cp state/fixture.json "$world/fixture.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter sandbox
```

另开终端，在项目根目录运行 `.venv/bin/python monitor.py`，打开它打印的本机地址，即可查看模型每轮看到的现场、选择的动作和游戏回执。在各自终端按 Ctrl+C 结束运行。

此示例使用沙盒适配器，目标是从位置 0 走到位置 3。每局使用新的状态目录，复用目录会沿用已有进度。

## 接入自己的游戏

新建 `adapters/<名称>.py`，实现以下两个函数。最小示例是一个从位置 0 走到位置 3 的沙盒。[沙盒源码](adapters/sandbox.py) · [完整适配器协议](docs/adapters.md)

| 接口 | 游戏适配器负责什么 |
| --- | --- |
| `observe(root)` | 返回当前目标、玩家可见的信息和可选动作，附上游戏会话、状态版本和快照有效期。 |
| `act(root, intent)` | 执行前复核会话和版本，按意图 ID 去重，再从游戏读取实际结果。 |

为评测准备可重复的起点、可核验的成功判据和独立的留出任务。学习规则应以该游戏可观察的状态和结果为依据。[为新游戏定义训练任务](docs/adapters.md#为新游戏定义训练任务)

<a id="evaluation"></a>

## 模型实测

2026-12-02，15 个模型在《超级马里奥兄弟》 `smb1-v2` 的 20 道短任务上各裸跑一次。题目覆盖跳跃、避险、指令遵循、多步规划和失误恢复，不含整关通关题。模型读取最近 4 帧带标线的画面、中文指令和上一步按键，再选择按键及持续帧数（4、8、12、16、20 或 24 帧）。

![15 个模型按单次裸跑通过题数从高到低排列，完整数据见下方表格。](docs/media/smb1-v2/single-attempt-ranking-zh.png)

**gpt-6.2-astra 和 gemini-4-neon 并列通过 13/20 题。** 在四道规划题上，Astra 通过 0 题，Neon 通过 2 题。

<details>
<summary>查看全部 15 个模型的单次裸跑成绩</summary>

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

通过题数按完整达成目标计数。平均过程分取 20 题的平均值，计入部分完成的步骤。

</details>

### 单次裸跑录像

每个模型各选一道通过的题目，按上图顺序展示。点击动图可打开完整 MP4。

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.2-astra</strong><br>
      <a href="docs/media/smb1-v2/gpt-6.2-astra-G01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gpt-6.2-astra-G01-preview.gif" alt="gpt-6.2-astra · G01 · 绕开标记金币，抵达标线。 本局通过。" width="224"></a><br>
      G01 · 指令遵循<br>
      <a href="docs/media/smb1-v2/gpt-6.2-astra-G01-bare-r1.mp4?raw=true">绕开标记金币，抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-neon</strong><br>
      <a href="docs/media/smb1-v2/gemini-4-neon-P03-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gemini-4-neon-P03-preview.gif" alt="gemini-4-neon · P03 · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。 本局通过。" width="224"></a><br>
      P03 · 多步规划<br>
      <a href="docs/media/smb1-v2/gemini-4-neon-P03-bare-r1.mp4?raw=true">顶开标记方块，吃到蘑菇，以强化形态抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.2-sol</strong><br>
      <a href="docs/media/smb1-v2/gpt-6.2-sol-R01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gpt-6.2-sol-R01-preview.gif" alt="gpt-6.2-sol · R01 · 用一条命越过标线。 本局通过。" width="224"></a><br>
      R01 · 失误恢复<br>
      <a href="docs/media/smb1-v2/gpt-6.2-sol-R01-bare-r1.mp4?raw=true">用一条命越过标线。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-carbon</strong><br>
      <a href="docs/media/smb1-v2/gemini-4-carbon-G01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gemini-4-carbon-G01-preview.gif" alt="gemini-4-carbon · G01 · 绕开标记金币，抵达标线。 本局通过。" width="224"></a><br>
      G01 · 指令遵循<br>
      <a href="docs/media/smb1-v2/gemini-4-carbon-G01-bare-r1.mp4?raw=true">绕开标记金币，抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.1-terra</strong><br>
      <a href="docs/media/smb1-v2/gpt-6.1-terra-P01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gpt-6.1-terra-P01-preview.gif" alt="gpt-6.1-terra · P01 · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。 本局通过。" width="224"></a><br>
      P01 · 多步规划<br>
      <a href="docs/media/smb1-v2/gpt-6.1-terra-P01-bare-r1.mp4?raw=true">顶开标记方块，吃到蘑菇，以强化形态抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-hydrogen</strong><br>
      <a href="docs/media/smb1-v2/gemini-4-hydrogen-P02-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/gemini-4-hydrogen-P02-preview.gif" alt="gemini-4-hydrogen · P02 · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。 本局通过。" width="224"></a><br>
      P02 · 多步规划<br>
      <a href="docs/media/smb1-v2/gemini-4-hydrogen-P02-bare-r1.mp4?raw=true">顶开标记方块，吃到蘑菇，以强化形态抵达标线。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>kimi-k3.1-pro</strong><br>
      <a href="docs/media/smb1-v2/kimi-k3.1-pro-H04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/kimi-k3.1-pro-H04-preview.gif" alt="kimi-k3.1-pro · H04 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H04 · 避险<br>
      <a href="docs/media/smb1-v2/kimi-k3.1-pro-H04-bare-r1.mp4?raw=true">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>claude-opus-5-5</strong><br>
      <a href="docs/media/smb1-v2/claude-opus-5-5-H03-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/claude-opus-5-5-H03-preview.gif" alt="claude-opus-5-5 · H03 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H03 · 避险<br>
      <a href="docs/media/smb1-v2/claude-opus-5-5-H03-bare-r1.mp4?raw=true">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>glm-5.4-or</strong><br>
      <a href="docs/media/smb1-v2/glm-5.4-or-H04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/glm-5.4-or-H04-preview.gif" alt="glm-5.4-or · H04 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H04 · 避险<br>
      <a href="docs/media/smb1-v2/glm-5.4-or-H04-bare-r1.mp4?raw=true">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>grok-4.7</strong><br>
      <a href="docs/media/smb1-v2/grok-4.7-G01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/grok-4.7-G01-preview.gif" alt="grok-4.7 · G01 · 绕开标记金币，抵达标线。 本局通过。" width="224"></a><br>
      G01 · 指令遵循<br>
      <a href="docs/media/smb1-v2/grok-4.7-G01-bare-r1.mp4?raw=true">绕开标记金币，抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>minimax-m3.1-flash</strong><br>
      <a href="docs/media/smb1-v2/minimax-m3.1-flash-H04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/minimax-m3.1-flash-H04-preview.gif" alt="minimax-m3.1-flash · H04 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H04 · 避险<br>
      <a href="docs/media/smb1-v2/minimax-m3.1-flash-H04-bare-r1.mp4?raw=true">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>qwen4-max</strong><br>
      <a href="docs/media/smb1-v2/qwen4-max-J02-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/qwen4-max-J02-preview.gif" alt="qwen4-max · J02 · 跳过缺口，在对岸的标记区域站稳。 本局通过。" width="224"></a><br>
      J02 · 跳跃<br>
      <a href="docs/media/smb1-v2/qwen4-max-J02-bare-r1.mp4?raw=true">跳过缺口，在对岸的标记区域站稳。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>claude-sonnet-5-5</strong><br>
      <a href="docs/media/smb1-v2/claude-sonnet-5-5-J02-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/claude-sonnet-5-5-J02-preview.gif" alt="claude-sonnet-5-5 · J02 · 跳过缺口，在对岸的标记区域站稳。 本局通过。" width="224"></a><br>
      J02 · 跳跃<br>
      <a href="docs/media/smb1-v2/claude-sonnet-5-5-J02-bare-r1.mp4?raw=true">跳过缺口，在对岸的标记区域站稳。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>deepseek-v4.1-flash-1017</strong><br>
      <a href="docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-preview.gif" alt="deepseek-v4.1-flash-1017 · J04 · 跳上标记平台并站稳。 本局通过。" width="224"></a><br>
      J04 · 跳跃<br>
      <a href="docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-bare-r1.mp4?raw=true">跳上标记平台并站稳。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>step-5</strong><br>
      <a href="docs/media/smb1-v2/step-5-H01-bare-r1.mp4?raw=true"><img src="docs/media/smb1-v2/step-5-H01-preview.gif" alt="step-5 · H01 · 无伤越过敌人，抵达标线。 本局通过。" width="224"></a><br>
      H01 · 避险<br>
      <a href="docs/media/smb1-v2/step-5-H01-bare-r1.mp4?raw=true">无伤越过敌人，抵达标线。本局通过。</a>
    </td>
  </tr>
</table>

<a name="同一模型有无-rsiplaygames-框架的打游戏对比"></a>

## 框架对照评测

对单次裸跑前五名，在相同的 20 题上比较三种方式。裸跑 Best-of-3 在首试失败后独立重试。Harness 加入视觉子目标、卡顿自检和基于失败画面的反思。两组每题最多尝试三次，均仅从画面观察游戏，使用相同的按键和持续帧数。表中数字为通过题数。

![Top 5 模型在单次裸跑、裸跑 Best-of-3 和 Harness 下的通过题数。各柱的数值见下表。](docs/media/smb1-v2/top5-tasks-passed-zh.png)

| 模型 | 单次裸跑 | 裸跑 Best-of-3 | Harness（最多 3 次） | Harness 相对 Best-of-3 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13/20 | 13/20 | 18/20 | +5 |
| gemini-4-neon | 13/20 | 18/20 | 16/20 | -2 |
| gpt-6.2-sol | 12/20 | 16/20 | 12/20 | -4 |
| gemini-4-carbon | 12/20 | 16/20 | 17/20 | +1 |
| gpt-6.1-terra | 12/20 | 14/20 | 14/20 | 0 |

同样允许三次尝试时，Astra 用 Harness 多通过 5 题，其中 4 题来自多步规划。Sol 则在独立重试时多通过 4 题。

### Top 5 同题录像

每个模型各选一道两种方式结果不同的题。左侧为裸跑 Best-of-3，右侧为 Harness。两侧同步播放同一题的同一次尝试，先结束的一侧停在最后一帧。

**gpt-6.2-astra**

![P03 第 2 次尝试，左侧裸跑失败，右侧 Harness 通过](docs/media/smb1-v2/gpt-6.2-astra-P03-comparison-a2.gif)

**P03 多步规划 · 第 2 次尝试** · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。

完整 MP4　[左 · 裸跑（失败）](docs/media/smb1-v2/gpt-6.2-astra-P03-bare-bo3-a2.mp4?raw=true) · [右 · Harness（通过）](docs/media/smb1-v2/gpt-6.2-astra-P03-harness-a2.mp4?raw=true)

**gemini-4-neon**

![R04 第 3 次尝试，左侧裸跑通过，右侧 Harness 失败](docs/media/smb1-v2/gemini-4-neon-R04-comparison-a3.gif)

**R04 失误恢复 · 第 3 次尝试** · 起步时助跑速度不足，用一条命越过标线。

完整 MP4　[左 · 裸跑（通过）](docs/media/smb1-v2/gemini-4-neon-R04-bare-bo3-a3.mp4?raw=true) · [右 · Harness（失败）](docs/media/smb1-v2/gemini-4-neon-R04-harness-a3.mp4?raw=true)

**gpt-6.2-sol**

![P02 第 2 次尝试，左侧裸跑通过，右侧 Harness 耗尽帧预算](docs/media/smb1-v2/gpt-6.2-sol-P02-comparison-a2.gif)

**P02 多步规划 · 第 2 次尝试** · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。

完整 MP4　[左 · 裸跑（通过）](docs/media/smb1-v2/gpt-6.2-sol-P02-bare-bo3-a2.mp4?raw=true) · [右 · Harness（耗尽帧预算）](docs/media/smb1-v2/gpt-6.2-sol-P02-harness-a2.mp4?raw=true)

**gemini-4-carbon**

![G02 第 3 次尝试，左侧裸跑失败，右侧 Harness 通过](docs/media/smb1-v2/gemini-4-carbon-G02-comparison-a3.gif)

**G02 指令遵循 · 第 3 次尝试** · 先拿到标记金币，再抵达标线。

完整 MP4　[左 · 裸跑（失败）](docs/media/smb1-v2/gemini-4-carbon-G02-bare-bo3-a3.mp4?raw=true) · [右 · Harness（通过）](docs/media/smb1-v2/gemini-4-carbon-G02-harness-a3.mp4?raw=true)

**gpt-6.1-terra**

![H02 第 1 次尝试，左侧裸跑失败，右侧 Harness 通过](docs/media/smb1-v2/gpt-6.1-terra-H02-comparison-a1.gif)

**H02 避险 · 第 1 次尝试** · 无伤越过近处的敌人，抵达标线。

完整 MP4　[左 · 裸跑（失败）](docs/media/smb1-v2/gpt-6.1-terra-H02-bare-bo3-a1.mp4?raw=true) · [右 · Harness（通过）](docs/media/smb1-v2/gpt-6.1-terra-H02-harness-a1.mp4?raw=true)

[项目通用评测协议与对照设计](docs/evaluation.md)

## 游戏案例

以下是七个待接入的训练场景。六款游戏附有成功片段的 GIF 预览。点击动图或录像标题可观看完整 MP4。GTA VI 封面来自 Rockstar Games，其余封面来自 Steam。

这些场景多为 Windows PC 游戏，v0.1 运行时支持 macOS 和 Linux。首个商业游戏适配器优先考虑《杀戮尖塔 2》这类回合制游戏。接入实时游戏时，可由适配器提供“开到检查点”“走到任务标记”等持续动作，由游戏执行，模型根据途中回执决定是否调整。[延迟测量与运行记录](docs/experiments.md)

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA V</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/271590/header.jpg" alt="Grand Theft Auto V 游戏封面" width="100%">
      <p><a href="docs/media/game-cases/gta-v-crystal-maze.mp4?raw=true"><img src="docs/media/game-cases/gta-v-crystal-maze-preview.gif" alt="完成「冰毒迷宫」任务" width="100%"></a><br><a href="docs/media/game-cases/gta-v-crystal-maze.mp4?raw=true">完成「冰毒迷宫」任务（43 秒）</a></p>
      <p>第三方控制层参考 · <a href="https://github.com/scripthookvdotnet/scripthookvdotnet/tree/main/source/scripting_v3/GTA">ScriptHookVDotNet</a>（zlib）</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA VI</strong></p>
      <img src="https://www.rockstargames.com/VI/_next/static/media/meta.0t8ty~nlmxq2s.jpg?6wC5t2qhtJZtllO-YhLcO" alt="Grand Theft Auto VI 官方宣传图" width="100%">
      <p>实机视频待补充</p>
      <p>控制接口待评估 · <a href="https://www.rockstargames.com/VI">游戏官网</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>赛博朋克 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 游戏封面" width="100%">
      <p><a href="docs/media/game-cases/cyberpunk-2077-lizzies-bar.mp4?raw=true"><img src="docs/media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif" alt="下车后步行抵达丽姿酒吧门口" width="100%"></a><br><a href="docs/media/game-cases/cyberpunk-2077-lizzies-bar.mp4?raw=true">下车后步行抵达丽姿酒吧门口（43 秒）</a></p>
      <p>第三方控制层参考 · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a>（MIT）</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>荒野大镖客 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 游戏封面" width="100%">
      <p><a href="docs/media/game-cases/rdr2-train-jump.mp4?raw=true"><img src="docs/media/game-cases/rdr2-train-jump-preview.gif" alt="从山脊跃上行驶中的火车" width="100%"></a><br><a href="docs/media/game-cases/rdr2-train-jump.mp4?raw=true">从山脊跃上行驶中的火车（30 秒）</a></p>
      <p>第三方控制层参考 · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a>（MIT）</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>潜水员戴夫</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="DAVE THE DIVER 游戏封面" width="100%">
      <p><a href="docs/media/game-cases/dave-the-diver-fishing.mp4?raw=true"><img src="docs/media/game-cases/dave-the-diver-fishing-preview.gif" alt="在水下捕获一条大鱼" width="100%"></a><br><a href="docs/media/game-cases/dave-the-diver-fishing.mp4?raw=true">在水下捕获一条大鱼（12 秒）</a></p>
      <p>第三方控制层参考 · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a>（MIT）</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>杀戮尖塔 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 游戏封面" width="100%">
      <p><a href="docs/media/game-cases/slay-the-spire-2-floor-33.mp4?raw=true"><img src="docs/media/game-cases/slay-the-spire-2-floor-33-preview.gif" alt="击败第 33 层首领，获得选牌奖励" width="100%"></a><br><a href="docs/media/game-cases/slay-the-spire-2-floor-33.mp4?raw=true">击败第 33 层首领，获得选牌奖励（26 秒）</a></p>
      <p>第三方控制层参考 · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a>（MIT）</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>胡闹厨房 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 游戏封面" width="100%">
      <p><a href="docs/media/game-cases/overcooked-2-level-2-5.mp4?raw=true"><img src="docs/media/game-cases/overcooked-2-level-2-5-preview.gif" alt="第 2-5 关双人协作，得分 483" width="100%"></a><br><a href="docs/media/game-cases/overcooked-2-level-2-5.mp4?raw=true">第 2-5 关双人协作，得分 483（16 秒）</a></p>
      <p>第三方控制层参考 · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef 插件源码</a>（MIT）</p>
    </td>
  </tr>
</table>

## 贡献游戏适配器

从一个能明确判定成功的小任务开始。以《胡闹厨房 2》为例，先读取订单和工作台状态，让一位厨师执行一次交付，保存游戏确认的交单或超时结果。再固定搭档策略和时间预算，在留出的厨房布局比较按时交付率。

欢迎直接向 `main` 提交草案 PR，标题可用 `adapter: 游戏名`。请附上控制层来源、启动命令、一条动作前后的游戏回执，以及复测任务的成功条件。[创建 PR](https://github.com/Coolnextai/RSIGames-Play/compare)

提交前请在完成快速开始的环境中运行测试和回放。测试使用本地模拟模型，无需密钥。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

## 项目来源与许可

仓库随附上游的 [Apache License 2.0](LICENSE)。依赖的许可见[许可目录](docs/licenses/)，各第三方控制层的许可见对应项目。

## 特别鸣谢

感谢 [@JunyeZzzz](https://github.com/JunyeZzzz) 和 [@belfiore04](https://github.com/belfiore04) 的参与和支持。
