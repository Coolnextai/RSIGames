# RSIGames-Play

[English](README.md) · **简体中文**

**面向递归自我改进（RSI）的开源打游戏智能体框架。**

我们的目标是让 AI 在游戏中自主学习、持续进化。我们希望它能从每一局的成败中积累经验，面对陌生局面时判断哪些经验仍然适用，在原有策略失效时探索新的打法。

v0.1 已能从游戏回放中提取规则，用反例修订规则，并在未见地图上复测。你也可以固定模型、起点和预算，比较启用经验提示前后的表现。下一阶段的目标是让智能体自己改进提取和筛选规则的方法，再用新任务检验下一代的学习效果。[路线图](#路线图)

### 一条经验如何经得起复测？

在 MiniGrid 的 LavaGap 场景中，智能体向前走进熔岩会立即失败。但在同一起点的 12 局归档里，有 154 次向前走并未立即失败。根据这些反例，规则把预警条件收窄为「正前方是熔岩，并且下一步选择向前」。

固定规则后，在 14 种未见布局（53 个种子）上，让两条规则判断同样的 1,806 个动作。两者都识别出全部 47 次立即失败，区别在于对其余动作的判断。

| 预警条件 | 识别出的立即失败 | 误报 |
| --- | ---: | ---: |
| 向前走 | 47 / 47 | 546 |
| 面朝相邻熔岩时向前走 | 47 / 47 | 0 |

游戏适配器内置的危险判断在这批动作上也达到 0 次误报和漏报。这个实验衡量单步预警。经验能否提高整局通关率，可以用同一模型开关提示做另一组成对实验。[规则验证脚本](benchmarks/learning.py) · [成对游玩方法](docs/learning.md#成对游玩评测)

## 快速开始

在 macOS 或 Linux 上使用 Python 3.12。安装依赖后即可离线验证归档对局，无需模型密钥。

```sh
git clone https://github.com/Coolnextai/RSIGames-Play.git
cd RSIGames-Play
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python benchmarks/replay.py
```

回放会逐步核对游戏状态、奖励和终局标记。当前归档全部通过时，最后一行是 `Verified 62 episodes, 1050 native steps.`。

要复现上面的熔岩预警实验，在同一环境运行以下命令。输出包含原始反例、修订后的规则，以及未见布局上的命中、误报和漏报数。

```sh
.venv/bin/python benchmarks/learning.py --show-revision
```

## 让模型玩一局

完成 Python 环境配置后，准备 Node.js 24+、npm 和模型密钥。默认模型为 DeepSeek 的 `deepseek-flash`。如使用其他支持流式 Chat Completions 和工具调用的服务，设置 `GAMEAGENT_API_KEY`、`GAMEAGENT_MODEL_URL` 和 `GAMEAGENT_MODEL`。环境变量沿用上游的 `GAMEAGENT_` 前缀。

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

## 框架分层

![RSIGames-Play v0.1 架构。打游戏 Agent 负责单局运行。学习 Agent 通过离线脚本提取并验证经验，由维护者审核发布。实线表示冻结经验返回策略 Agent，虚线表示规划中的多代递归改进。](docs/media/rsi-framework-blue.svg)

| 模块 | v0.1 的工作方式 |
| --- | --- |
| 打游戏 Agent · 单局运行 | 接入游戏时编写适配器。策略 Agent 调用 LLM 从当前候选中选择动作，动作控制在提交前复核会话、版本和有效期，以游戏回执确认结果。 |
| 学习 Agent · 跨局学习 | 离线脚本根据归档对局提取规则，用反例修订，在未见布局上复测。维护者审核发布后，启用经验的对局只在条件匹配时提示策略 Agent。 |
| 成对评测 | 在相同模型、地图和预算下分别运行有经验提示和无经验提示的对局，比较通关率、死亡次数和动作步数。 |

[评测与评分标准](docs/evaluation.md) · [训练与规则验证](docs/learning.md) · [运行时设计](DESIGN.md) · [运行记录](docs/experiments.md)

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
- [ ] 支持 Windows 和远程适配器。

## 游戏案例

以下是七个待接入的训练场景。每张卡片列出拟训练任务，并在有参考项目时附上第三方控制层链接。GTA VI 配图来自 Rockstar Games，其余封面来自 Steam。实机视频将在接入后补充。

这些场景多为 Windows PC 游戏，v0.1 运行时支持 macOS 和 Linux。首个商业游戏适配器优先考虑《杀戮尖塔 2》这类回合制游戏。接入实时游戏时，可由适配器提供“开到检查点”“走到任务标记”等持续动作，由游戏执行，模型根据途中回执决定是否调整。[延迟测量与运行记录](docs/experiments.md)

<table width="100%">
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA V</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/271590/header.jpg" alt="Grand Theft Auto V 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 驾车抵达检查点，在新路线比较抵达率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/scripthookvdotnet/scripthookvdotnet/tree/main/source/scripting_v3/GTA">ScriptHookVDotNet</a>（zlib）<br>在 PC 单机版中读取角色位置，通过 .NET 脚本发送移动和驾驶输入。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>GTA VI</strong></p>
      <img src="https://www.rockstargames.com/VI/_next/static/media/meta.0t8ty~nlmxq2s.jpg?6wC5t2qhtJZtllO-YhLcO" alt="Grand Theft Auto VI 官方宣传图" width="100%">
      <p><strong>拟训练任务</strong> · 驾车到达指定地点，比较不同路线的抵达率与耗时。<br>实机视频待补充</p>
      <p>控制接口待评估 · <a href="https://www.rockstargames.com/VI">游戏官网</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>赛博朋克 2077</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1091500/48a93d6445a67520ea49833c93dae8f2e68fc540/header_alt_assets_9.jpg" alt="Cyberpunk 2077 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 徒步到达任务标记，记录绕路距离与耗时。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge">WkMCP · CETBridge</a>（MIT）<br>通过 Cyber Engine Tweaks 查询角色位置、生命值和背包，也可将角色传送到指定坐标。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>荒野大镖客 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1174180/header.jpg" alt="Red Dead Redemption 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 骑马抵达目的地，比较不同起点的完成率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2">Cradle · RDR2</a>（MIT）<br>根据游戏画面选择动作，用键鼠控制转向、前进和上下马。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>潜水员戴夫</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1868140/81bdb3bce15d27ca1b4554a642d91096e89be229/header.jpg" alt="DAVE THE DIVER 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 在氧气耗尽前返回水面，记录成功返航率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src">Daves the Divers</a>（MIT）<br>开发中的本地双人模组，将第二位潜水员的手柄输入映射为游泳、冲刺和发射鱼叉。</p>
    </td>
    <td width="50%" align="center" valign="top">
      <p><strong>杀戮尖塔 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2868840/b0958d387dc366211e0f353443710cfcf9fdb020/header.jpg" alt="Slay the Spire 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 在不同牌局选择出牌顺序，比较战斗胜率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/LightEnding/autoSpire">autoSpire</a>（MIT）<br>通过 MCP 读取当前牌局，执行出牌、选择奖励和地图选路。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <p><strong>胡闹厨房 2</strong></p>
      <img src="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/728880/9305414f49b2f7aee7f7198dc507d6b66383fdd6/header.jpg" alt="Overcooked! 2 游戏封面" width="100%">
      <p><strong>拟训练任务</strong> · 双人协作按时交单，在新厨房比较订单完成率。<br>实机视频待补充</p>
      <p>第三方控制层参考 · <a href="https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin">CoChef 插件源码</a>（MIT）<br>读取厨房状态，通过虚拟手柄控制第二位厨师。</p>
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
