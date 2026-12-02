# RSIGames-Play

[English](README.md) · **简体中文**

**面向递归自我改进（RSI）的开源打游戏智能体框架。**

我们的目标是让 AI 在游戏中自主学习、持续进化。我们希望它能从每一局的成败中积累经验，面对陌生局面时判断哪些经验仍然适用，在原有策略失效时探索新的打法。

## 框架分层

![RSIGames-Play 架构。打游戏 Agent 负责单局运行。学习 Agent 通过离线脚本提取并验证经验，由维护者审核发布。实线表示冻结经验返回策略 Agent，虚线表示规划中的多代递归改进。](docs/media/rsi-framework-blue.svg)

| 模块 | v0.1 的工作方式 |
| --- | --- |
| 打游戏 Agent · 单局运行 | 接入游戏时编写适配器。策略 Agent 调用 LLM 从当前候选中选择动作，动作控制在提交前复核会话、版本和有效期，以游戏回执确认结果。 |
| 学习 Agent · 跨局学习 | 离线脚本根据归档对局提取规则，用反例修订，在未见布局上复测。维护者审核发布后，启用经验的对局只在条件匹配时提示策略 Agent。 |
| 成对评测 | 在相同模型、地图和预算下分别运行有经验提示和无经验提示的对局，比较通关率、死亡次数和动作步数。 |

[评测与评分标准](docs/evaluation.md) · [训练与规则验证](docs/learning.md) · [运行时设计](DESIGN.md) · [运行记录](docs/experiments.md)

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

**首轮正式评测筹备中，游戏和任务待定。** 各模型使用相同的任务起点、可见信息、候选动作和预算。

以下是拟测模型系列。每个展位将放入对应实测版本的对局视频或 GIF。

<table width="100%">
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Claude</strong><br>Anthropic</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>GPT</strong><br>OpenAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Gemini</strong><br>Google</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>DeepSeek</strong><br>深度求索</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Qwen</strong><br>阿里巴巴</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Kimi</strong><br>月之暗面</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>GLM</strong><br>智谱</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>MiniMax</strong><br>稀宇科技</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Step</strong><br>阶跃星辰</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Grok</strong><br>xAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Llama</strong><br>Meta</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>对局录像待补充</p>
    </td>
  </tr>
</table>

| 评分维度 | 权重 | 衡量什么 |
| --- | ---: | --- |
| 任务完成 | 50 | 标准场景的任务完成率 |
| 稳定性 | 20 | 可核验的终局比例，以及超时、崩溃和回执异常 |
| 动作效率 | 15 | 成功局相对预设参考策略的原生动作成本 |
| 泛化 | 15 | 未见起点、新地图或预设扰动中的任务完成率 |

评测发布时附上具体模型 ID、运行日期、逐局结果和代表性回放。经验提示的收益以同一模型和起点的配对结果汇报。 [评分与逐局记录格式](docs/evaluation.md)

<a name="同一模型有无-rsiplaygames-框架的打游戏对比"></a>

## 框架对照评测

**首轮评测筹备中。** 让同一模型在相同的游戏状态下开始同一项任务，比较直接调用和通过 RSIGames-Play 运行时的动作选择与任务完成率。

| 运行方式 | 模型如何与游戏交互 |
| --- | --- |
| 直接调用模型（基线） | 每步向模型提供可见状态和候选动作，将所选动作提交给游戏，再返回执行结果。全程使用最小控制循环，不启用跨局经验提示。 |
| 通过 RSIGames-Play 运行 | 模型从相同的候选动作中选择，运行时在提交前复核游戏状态，再从回执确认结果。如果游戏状态已经变化，运行时会拒绝过期动作。 |

![同一模型在相同起点的对局回放占位图：左侧为直接调用模型，右侧为通过 RSIGames-Play 运行。](docs/media/framework-comparison-zh.svg)

每对对局使用独立会话，固定模型版本、采样设置、起点、任务目标、基础提示词、可见信息、候选动作和预算。两组均关闭跨局经验。回放将按游戏步数对齐，方便查看两局从哪一步开始走出不同路线。

结果将随框架版本和逐局记录发布，包含四维分数、配对变化和失败原因。跨局经验另做一组对照，在相同运行时下切换冻结经验。 [三种对照方式](docs/evaluation.md#对照方式)

## 路线图

- [x] 单局运行时支持持续观察、提交前复核、游戏回执确认和崩溃后对账。
- [x] 归档对局可逐步回放，CI 在每次推送时运行回放。
- [x] 跨局学习示例和有无经验提示的成对评测。
- [ ] 多代递归改进，用评测结果和反例自动修订下一轮提取经验的方法。
- [ ] 接入第一款商业游戏，优先选择回合制游戏。
- [ ] 支持 Windows 原生在线游玩和远程适配器。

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
