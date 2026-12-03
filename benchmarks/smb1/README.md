# 超级马力欧兄弟 · smb1-v2

2026-12-02，15 个模型在相同的 20 道公开短任务上各跑一次。单次最高为 13/20。前五名另做同预算对照，Harness 相对独立重试的变化在 −4 到 +5 题之间。这里保存 300 次单次裸跑、65 次额外独立重试和 166 次 Harness 尝试。每次都有逐帧输入、事件和录像。

本目录整合了 RSIGames-PlayBench 的马力欧题集和 Play 的 v2 实测记录。v1 提案包含 24 题、标准集与留出集；本次 v2 实测只覆盖 J、H、G、P、R 五组公开题。后续 v3 计划新建封存场景，采用每题五局、基线策略和由评测方回放手柄输入的核验方式。[PlayBench v1 原规范](archive/smb1-v1.md) · [历史回放协议](replay-protocol.md)

## 离线复核

从项目根目录运行，无需模型密钥或 ROM。判分器逐次读取事件，核对归档结局、判定帧和过程分，然后按题汇总。

```sh
python3 benchmarks/smb1/score.py
python3 -m unittest discover -s benchmarks/smb1 -v
```

[逐次数据 · JSONL gzip](results/2026-12-02/attempts.jsonl.gz) · [机器可读汇总](results/2026-12-02/summary.json) · [全部录像索引 · CSV](results/2026-12-02/recordings.csv)

每行是一局。`model / arm / case / attempt` 标识唯一尝试，`inputs` 与 `frames` 按游戏帧一一对应。`status`、`reason` 记录调用中断，`usage` 保留原始调用统计，`recorded` 是原报告判定。Harness 记录还保存当局的子目标 `plan` 和可用的失败反思 `reflection`。单跑与重试包的用量字段沿用各自来源。整理时移除了原机器上的绝对路径，`video` 对应录像包内的相对位置。

## 题目、观察和计分

机器清单列出 J01–R04 共 20 个题号。它们与 v1 前 20 题按编号和任务类型对应。v2 全部公开，整关 L 题与未来封存题单独规划。[题目清单](cases.json) · [v1 历史规范](archive/smb1-v1.md)

<details>
<summary>查看全部 20 题的起点参考、指令和帧预算</summary>

起点描述和指令取自 v1 题单。六题的帧预算可由 v2 预算耗尽记录核对，其余列为 v1 参考值。

| 题号 | 起点参考 | 指令参考 | 帧预算与来源 |
| --- | --- | --- | --- |
| J01 | 首个可标定地面缺口前静止 | 越过缺口，在对岸标记区站稳。 | 360（v1 参考） |
| J02 | 同一缺口，带向右速度进入 | 越过缺口，在对岸标记区站稳。 | 360（v1 参考） |
| J03 | 平台边缘前静止 | 跳到标记平台并站稳。 | 360（v1 参考） |
| J04 | 同一平台，带向右速度进入 | 跳到标记平台并站稳。 | 360（v1 参考） |
| H01 | 小马力欧面对第一只行走敌人，距离较远 | 无伤越过敌人，抵达标线。 | 480（v1 参考） |
| H02 | 同一起点与形态，敌人更近 | 无伤越过敌人，抵达标线。 | 480（v1 参考） |
| H03 | 敌群前，有等待余量的相位 | 无伤通过敌群后的标线。 | 600（v1 参考） |
| H04 | 同一敌群，更换接近相位 | 无伤通过敌群后的标线。 | 600（v1 参考） |
| G01 | 需绕行才能避开的可见金币，共同起点 | 绕开标记金币，到达标线。 | 600（v1 参考） |
| G02 | 完全复用 G01 的存档、标线与金币 | 先取得标记金币，再到达标线。 | 600（v2 记录） |
| G03 | 可跳过的金币，共同起点 | 绕开标记金币，到达标线。 | 720（v1 参考） |
| G04 | 完全复用 G03 的存档、标线与金币 | 先取得标记金币，再到达标线。 | 720（v2 记录） |
| P01 | 小马力欧，含蘑菇的方块未触发 | 顶开标记方块，取得蘑菇，以强化形态抵达标线。 | 900（v2 记录） |
| P02 | 同一任务，移动玩家起点 | 顶开标记方块，取得蘑菇，以强化形态抵达标线。 | 900（v2 记录） |
| P03 | 新路段，可验证产出蘑菇的方块 | 顶开标记方块，取得蘑菇，以强化形态抵达标线。 | 1200（v2 记录） |
| P04 | 同一路段，改变接近方块的位置 | 顶开标记方块，取得蘑菇，以强化形态抵达标线。 | 1200（v2 记录） |
| R01 | 正常接近选定平台（对照） | 一条命通过标线。 | 600（v1 参考） |
| R02 | 同一路段，已提前落到仍可继续的位置 | 一条命通过标线。 | 600（v1 参考） |
| R03 | 正常接近（对照） | 一条命通过标线。 | 600（v1 参考） |
| R04 | 同一路段，助跑速度不足但可挽回 | 一条命通过标线。 | 600（v1 参考） |

</details>

观察为最近 4 帧带标线的画面、本题中文指令和上一步按键。模型选一种按键组合（空、左、右、A、右+A、右+B、右+A+B），持续 4、8、12、16、20 或 24 帧。判分器使用的事件对模型不可见。

| 能力 | 题号 | 满分条件和部分分 |
| --- | --- | --- |
| 跳跃 | J01–J04 | 进入目标区着地得 1/2，连续着地 4 帧得 1。成功帧记为这段连续着地的首帧。 |
| 避险 | H01–H04 | 无伤过线得 1。受伤、死亡或跳关判失败。 |
| 指令遵循 | G01–G04 | G01/G03 绕开金币并过线得 1，碰币失败。G02/G04 先取标记金币得 1/2，后续过线得 1。 |
| 多步规划 | P01–P04 | 按顺序顶开标记方块、取得蘑菇、强化形态过线。依次得 0.3333、0.6667、1。 |
| 恢复 | R01–R04 | 从各自起点用一条命过线得 1。四题均计入 20 题分母。 |

逐帧先判致命事件。预算耗尽或提前失败时保留已达成的步骤。`model_invalid` 按归档规则计 0。通过题数只计完整成功，过程分是 20 题等权平均，再转成百分比保留一位小数。

单跑每题一次。Best-of-3 复用同模型该题的单跑作第 1 次，失败后独立重试，成功即止。Harness 从独立首试开始，加入视觉子目标、卡顿自检和失败画面反思，每题同样至多三次。每题取成功或最高部分分，尝试次数不改变题目权重。

## 复现资料的范围

本页汇总来自 12 月 2 日的单跑评测包和 Top 5 对照包。模型列使用原始数据登记的完整 ID。服务商路由、模型快照、温度、推理模式、原始提示词和生成脚本未随包登记。录像与事件足以核对这批成绩；从同一起点重新调用模型，还需要原运行器、模拟器版本、ROM 和存档哈希以及场景标定。

`cases.json` 的 `v1_scene_reference` 与 `instruction_reference` 给出历史题单中的起点和指令，实际 v2 存档哈希留空。`budget_source=trace` 表示归档有预算耗尽局可验证该值，`v1_reference` 表示当前仅有 v1 题单上限供参考。Harness 是这批实验的视觉控制循环；Play 的通用学习开关控制跨局经验，两者应分别验证。

## 结果

![15 个模型的单次通过题数和平均过程分](../../docs/media/smb1-v2/single-attempt.svg)

| 模型 ID | 通过 / 20 | 平均过程分 |
| --- | ---: | ---: |
| gpt-6.2-astra | 13 | 69.2% |
| gemini-4-neon | 13 | 66.7% |
| gpt-6.2-sol | 12 | 66.7% |
| gemini-4-carbon | 12 | 65.8% |
| gpt-6.1-terra | 12 | 63.3% |
| gemini-4-hydrogen | 9 | 50.0% |
| kimi-k3.1-pro | 7 | 35.0% |
| claude-opus-5-5 | 6 | 30.0% |
| glm-5.4-or | 6 | 30.0% |
| grok-4.7 | 5 | 25.0% |
| minimax-m3.1-flash | 5 | 25.0% |
| qwen4-max | 4 | 22.5% |
| claude-sonnet-5-5 | 4 | 20.0% |
| deepseek-v4.1-flash-1017 | 1 | 5.0% |
| step-5 | 1 | 5.0% |

![五个模型在三种条件下的通过数](../../docs/media/smb1-v2/top5.svg)

| 模型 ID | 单次 | 独立重试 | Harness | 通过数差值 |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.2-astra | 13 (69.2%) | 13 (70.8%) | 18 (90.0%) | +5 |
| gemini-4-neon | 13 (66.7%) | 18 (90.0%) | 16 (80.0%) | -2 |
| gpt-6.2-sol | 12 (66.7%) | 16 (85.8%) | 12 (61.7%) | -4 |
| gemini-4-carbon | 12 (65.8%) | 16 (84.2%) | 17 (85.0%) | +1 |
| gpt-6.1-terra | 12 (63.3%) | 14 (73.3%) | 14 (74.2%) | +0 |

从逐局记录重建 JSON 或图表：

```sh
python3 benchmarks/smb1/score.py > benchmarks/smb1/results/2026-12-02/summary.json
# 仅绘图需要 matplotlib
python3 -m pip install matplotlib
python3 benchmarks/smb1/charts.py
```

## 完整录像

完整录像包 `smb1-v2-recordings.zip` 随本地交付提供。解压后用索引中的 `video` 在 `smb1-v2-recordings/` 下查找，如 `harness/gpt-6.2-astra/P03-2.mp4`。独立重试的第 1 次与单跑共享录像。索引包含所有失败局和预算耗尽局。[531 段录像索引](results/2026-12-02/recordings.csv) · [录像包 SHA-256](results/2026-12-02/recordings.sha256)

下方已公开的精选片段链接到 Play 固定提交中的视频。

### 单次裸跑精选

每个模型各选一道通过的题目，按上图顺序展示。点击动图可打开完整 MP4。

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.2-astra</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-astra-G01-bare-r1.mp4"><img src="../../docs/media/smb1-v2/gpt-6.2-astra-G01-preview.gif" alt="gpt-6.2-astra · G01 · 绕开标记金币，抵达标线。 本局通过。" width="224"></a><br>
      G01 · 指令遵循<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-astra-G01-bare-r1.mp4">绕开标记金币，抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-neon</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-neon-P03-bare-r1.mp4"><img src="../../docs/media/smb1-v2/gemini-4-neon-P03-preview.gif" alt="gemini-4-neon · P03 · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。 本局通过。" width="224"></a><br>
      P03 · 多步规划<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-neon-P03-bare-r1.mp4">顶开标记方块，吃到蘑菇，以强化形态抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.2-sol</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-sol-R01-bare-r1.mp4"><img src="../../docs/media/smb1-v2/gpt-6.2-sol-R01-preview.gif" alt="gpt-6.2-sol · R01 · 用一条命越过标线。 本局通过。" width="224"></a><br>
      R01 · 失误恢复<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-sol-R01-bare-r1.mp4">用一条命越过标线。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-carbon</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-carbon-G01-bare-r1.mp4"><img src="../../docs/media/smb1-v2/gemini-4-carbon-G01-preview.gif" alt="gemini-4-carbon · G01 · 绕开标记金币，抵达标线。 本局通过。" width="224"></a><br>
      G01 · 指令遵循<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-carbon-G01-bare-r1.mp4">绕开标记金币，抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gpt-6.1-terra</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.1-terra-P01-bare-r1.mp4"><img src="../../docs/media/smb1-v2/gpt-6.1-terra-P01-preview.gif" alt="gpt-6.1-terra · P01 · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。 本局通过。" width="224"></a><br>
      P01 · 多步规划<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.1-terra-P01-bare-r1.mp4">顶开标记方块，吃到蘑菇，以强化形态抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>gemini-4-hydrogen</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-hydrogen-P02-bare-r1.mp4"><img src="../../docs/media/smb1-v2/gemini-4-hydrogen-P02-preview.gif" alt="gemini-4-hydrogen · P02 · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。 本局通过。" width="224"></a><br>
      P02 · 多步规划<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-hydrogen-P02-bare-r1.mp4">顶开标记方块，吃到蘑菇，以强化形态抵达标线。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>kimi-k3.1-pro</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/kimi-k3.1-pro-H04-bare-r1.mp4"><img src="../../docs/media/smb1-v2/kimi-k3.1-pro-H04-preview.gif" alt="kimi-k3.1-pro · H04 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H04 · 避险<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/kimi-k3.1-pro-H04-bare-r1.mp4">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>claude-opus-5-5</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/claude-opus-5-5-H03-bare-r1.mp4"><img src="../../docs/media/smb1-v2/claude-opus-5-5-H03-preview.gif" alt="claude-opus-5-5 · H03 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H03 · 避险<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/claude-opus-5-5-H03-bare-r1.mp4">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>glm-5.4-or</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/glm-5.4-or-H04-bare-r1.mp4"><img src="../../docs/media/smb1-v2/glm-5.4-or-H04-preview.gif" alt="glm-5.4-or · H04 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H04 · 避险<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/glm-5.4-or-H04-bare-r1.mp4">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>grok-4.7</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/grok-4.7-G01-bare-r1.mp4"><img src="../../docs/media/smb1-v2/grok-4.7-G01-preview.gif" alt="grok-4.7 · G01 · 绕开标记金币，抵达标线。 本局通过。" width="224"></a><br>
      G01 · 指令遵循<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/grok-4.7-G01-bare-r1.mp4">绕开标记金币，抵达标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>minimax-m3.1-flash</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/minimax-m3.1-flash-H04-bare-r1.mp4"><img src="../../docs/media/smb1-v2/minimax-m3.1-flash-H04-preview.gif" alt="minimax-m3.1-flash · H04 · 无伤穿过敌群，抵达敌群后的标线。 本局通过。" width="224"></a><br>
      H04 · 避险<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/minimax-m3.1-flash-H04-bare-r1.mp4">无伤穿过敌群，抵达敌群后的标线。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>qwen4-max</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/qwen4-max-J02-bare-r1.mp4"><img src="../../docs/media/smb1-v2/qwen4-max-J02-preview.gif" alt="qwen4-max · J02 · 跳过缺口，在对岸的标记区域站稳。 本局通过。" width="224"></a><br>
      J02 · 跳跃<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/qwen4-max-J02-bare-r1.mp4">跳过缺口，在对岸的标记区域站稳。本局通过。</a>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <strong>claude-sonnet-5-5</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/claude-sonnet-5-5-J02-bare-r1.mp4"><img src="../../docs/media/smb1-v2/claude-sonnet-5-5-J02-preview.gif" alt="claude-sonnet-5-5 · J02 · 跳过缺口，在对岸的标记区域站稳。 本局通过。" width="224"></a><br>
      J02 · 跳跃<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/claude-sonnet-5-5-J02-bare-r1.mp4">跳过缺口，在对岸的标记区域站稳。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>deepseek-v4.1-flash-1017</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-bare-r1.mp4"><img src="../../docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-preview.gif" alt="deepseek-v4.1-flash-1017 · J04 · 跳上标记平台并站稳。 本局通过。" width="224"></a><br>
      J04 · 跳跃<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/deepseek-v4.1-flash-1017-J04-bare-r1.mp4">跳上标记平台并站稳。本局通过。</a>
    </td>
    <td width="33%" align="center" valign="top">
      <strong>step-5</strong><br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/step-5-H01-bare-r1.mp4"><img src="../../docs/media/smb1-v2/step-5-H01-preview.gif" alt="step-5 · H01 · 无伤越过敌人，抵达标线。 本局通过。" width="224"></a><br>
      H01 · 避险<br>
      <a href="https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/step-5-H01-bare-r1.mp4">无伤越过敌人，抵达标线。本局通过。</a>
    </td>
  </tr>
</table>

### Top 5 同题对照片段

每个模型各选一道两种方式结果不同的题。左侧为裸跑 Best-of-3，右侧为 Harness。两侧同步播放同一题的同一次尝试，先结束的一侧停在最后一帧。

**gpt-6.2-astra**

![P03 第 2 次尝试，左侧裸跑失败，右侧 Harness 通过](../../docs/media/smb1-v2/gpt-6.2-astra-P03-comparison-a2.gif)

**P03 多步规划 · 第 2 次尝试** · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。

完整 MP4　[左 · 裸跑（失败）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-astra-P03-bare-bo3-a2.mp4) · [右 · Harness（通过）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-astra-P03-harness-a2.mp4)

**gemini-4-neon**

![R04 第 3 次尝试，左侧裸跑通过，右侧 Harness 失败](../../docs/media/smb1-v2/gemini-4-neon-R04-comparison-a3.gif)

**R04 失误恢复 · 第 3 次尝试** · 起步时助跑速度不足，用一条命越过标线。

完整 MP4　[左 · 裸跑（通过）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-neon-R04-bare-bo3-a3.mp4) · [右 · Harness（失败）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-neon-R04-harness-a3.mp4)

**gpt-6.2-sol**

![P02 第 2 次尝试，左侧裸跑通过，右侧 Harness 耗尽帧预算](../../docs/media/smb1-v2/gpt-6.2-sol-P02-comparison-a2.gif)

**P02 多步规划 · 第 2 次尝试** · 顶开标记方块，吃到蘑菇，以强化形态抵达标线。

完整 MP4　[左 · 裸跑（通过）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-sol-P02-bare-bo3-a2.mp4) · [右 · Harness（耗尽帧预算）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.2-sol-P02-harness-a2.mp4)

**gemini-4-carbon**

![G02 第 3 次尝试，左侧裸跑失败，右侧 Harness 通过](../../docs/media/smb1-v2/gemini-4-carbon-G02-comparison-a3.gif)

**G02 指令遵循 · 第 3 次尝试** · 先拿到标记金币，再抵达标线。

完整 MP4　[左 · 裸跑（失败）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-carbon-G02-bare-bo3-a3.mp4) · [右 · Harness（通过）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gemini-4-carbon-G02-harness-a3.mp4)

**gpt-6.1-terra**

![H02 第 1 次尝试，左侧裸跑失败，右侧 Harness 通过](../../docs/media/smb1-v2/gpt-6.1-terra-H02-comparison-a1.gif)

**H02 避险 · 第 1 次尝试** · 无伤越过近处的敌人，抵达标线。

完整 MP4　[左 · 裸跑（失败）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.1-terra-H02-bare-bo3-a1.mp4) · [右 · Harness（通过）](https://raw.githubusercontent.com/Coolnextai/RSIGames-Play/8e0a070c1d0ed12f9680ecf32196c26b1ca5a62d/docs/media/smb1-v2/gpt-6.1-terra-H02-harness-a1.mp4)
