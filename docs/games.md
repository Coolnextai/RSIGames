# 游戏参考

SMB1 当前评测覆盖实时 1-1 整关和冻结规则的 1-2 跨关测试。以下商业游戏片段展示已有的实机场景，各行的控制层是待评估的接入参考。进入评测需同时满足四项条件：可以通过程序重置起点，成功事件可从游戏状态读取，环境版本可固定，第三方能独立复现。商业展示与主榜分别发布。

| 游戏 | 能力 | 实机片段 | 控制层（许可） | 可复现候选 | 状态 |
| --- | --- | --- | --- | --- | --- |
| 超级马力欧兄弟 | 实时推进、避险与冻结规则复测 | [1-1 录像与结果](../README.zh-CN.md#代表录像与逐局成绩) | 同关三个起跑时机 | [历史短任务题集](../benchmarks/smb1/README.md) | 已发布逐局成绩 |
| <img src="media/game-cases/covers/slay-the-spire-2.jpg" width="96" alt=""><br>杀戮尖塔 2 | 多步规划 | [击败第 33 层首领，获得选牌奖励（26 秒）](#杀戮尖塔-2) | [autoSpire](https://github.com/LightEnding/autoSpire)（MIT） | 《杀戮尖塔》+ CommunicationMod | 优先接入 |
| <img src="media/game-cases/covers/overcooked-2.jpg" width="96" alt=""><br>胡闹厨房 2 | 状态理解、变化适应、协作分工 | [2-5 关双人协作，得分 483（16 秒）](#胡闹厨房-2) | [CoChef](https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin)（MIT） | Overcooked-AI，中途换单或固定脚本搭档 | 待接入 |
| <img src="media/game-cases/covers/dave-the-diver.jpg" width="96" alt=""><br>潜水员戴夫 | 资源管理 | [水下捕获大鱼（12 秒）](#潜水员戴夫) | [Daves the Divers](https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src)（MIT） | 待选 | 待接入 |
| <img src="media/game-cases/covers/gta-v.jpg" width="96" alt=""><br>GTA V | 实时操控 | [完成「冰毒迷宫」任务（43 秒）](#gta-v) | [ScriptHookVDotNet](https://github.com/scripthookvdotnet/scripthookvdotnet)（zlib） | 开源赛车环境、SMB1 实时赛道 | 待接入 |
| <img src="media/game-cases/covers/rdr2.jpg" width="96" alt=""><br>荒野大镖客 2 | 空间导航 | [从山脊跃上行驶中的火车（30 秒）](#荒野大镖客-2) | [Cradle · RDR2](https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2)（MIT） | Minecraft（MineRL / Mineflayer） | 待接入 |
| <img src="media/game-cases/covers/cyberpunk-2077.jpg" width="96" alt=""><br>赛博朋克 2077 | 空间导航 | [下车后步行抵达丽姿酒吧（43 秒）](#赛博朋克-2077) | [WkMCP · CETBridge](https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge)（MIT） | 待选 | 待接入 |
| GTA VI | 待评估 | 待补充 | 待评估 | 待选 | 观察中 |
| 自制导航岔路 | 工作记忆 | — | 自制 | 固定线索与分叉点，遮蔽先前提示 | 构想 |

## 接入思路与片段

实时场景可将移动到目标点等操作交给游戏持续执行。模型根据途中进展选择继续、修改或取消，适配器报告实际停止位置。首个商业适配器优先接入回合制场景。[运行时延迟实测](runtime-latency.md)

### 杀戮尖塔 2

![击败第 33 层首领，获得选牌奖励（26 秒）](media/game-cases/slay-the-spire-2-floor-33-preview.gif)

[成功录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33.mp4) · [失败录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/slay-the-spire-2-floor-33-failure.mp4)

击败第 33 层首领，获得选牌奖励（26 秒）。先固定战斗存档，读取手牌与合法出牌，逐回合记录敌方状态和奖励。 [控制层源码 · autoSpire](https://github.com/LightEnding/autoSpire)

### 胡闹厨房 2

![2-5 关双人协作，得分 483（16 秒）](media/game-cases/overcooked-2-level-2-5-preview.gif)

[成功录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5.mp4) · [失败录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/overcooked-2-level-2-5-failure.mp4)

2-5 关双人协作，得分 483（16 秒）。固定搭档策略和时限，记录订单、工作台状态与每次交付结果。 [控制层源码 · CoChef](https://github.com/tungyee/overcooked-ai-teammate/tree/main/plugin)

### 潜水员戴夫

![水下捕获大鱼（12 秒）](media/game-cases/dave-the-diver-fishing-preview.gif)

[成功录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing.mp4) · [失败录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-fishing-failure.mp4)

水下捕获大鱼（12 秒）。以一次潜水为单位，记录氧气、背包余量、渔获与返航结果。 [控制层源码 · Daves the Divers](https://github.com/masonan777/Daves-the-Diver-Coop-Mod/tree/main/src)

**潜水员戴夫 · 鲨鱼片段**

![水下遭遇鲨鱼](media/game-cases/dave-the-diver-shark-preview.gif)

[鲨鱼片段完整录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/dave-the-diver-shark.mp4)

### GTA V

![完成「冰毒迷宫」任务（43 秒）](media/game-cases/gta-v-crystal-maze-preview.gif)

[成功录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze.mp4) · [失败录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/gta-v-crystal-maze-failure.mp4)

完成「冰毒迷宫」任务（43 秒）。把驾驶到检查点作为持续动作，途中报告偏航或到达事件。 [控制层源码 · ScriptHookVDotNet](https://github.com/scripthookvdotnet/scripthookvdotnet)

### 荒野大镖客 2

![从山脊跃上行驶中的火车（30 秒）](media/game-cases/rdr2-train-jump-preview.gif)

[成功录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump.mp4) · [失败录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/rdr2-train-jump-failure.mp4)

从山脊跃上行驶中的火车（30 秒）。以目标列车为移动地标，记录接近、起跳、登车的游戏回执。 [控制层源码 · Cradle · RDR2](https://github.com/BAAI-Agents/Cradle/tree/main/cradle/environment/rdr2)

### 赛博朋克 2077

![下车后步行抵达丽姿酒吧（43 秒）](media/game-cases/cyberpunk-2077-lizzies-bar-preview.gif)

[成功录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar.mp4) · [失败录像](https://github.com/Coolnextai/RSIGames-Play/releases/download/media-v1/cyberpunk-2077-lizzies-bar-failure.mp4)

下车后步行抵达丽姿酒吧（43 秒）。把驾驶和步行设为不同阶段，以离车和抵达任务标记作为切换条件。 [控制层源码 · WkMCP · CETBridge](https://github.com/Guikingone/WkMCP/tree/main/live-bridge/CETBridge)

封面取自各游戏的 Steam 商店页。[杀戮尖塔 2](https://store.steampowered.com/app/2868840/) · [胡闹厨房 2](https://store.steampowered.com/app/728880/) · [潜水员戴夫](https://store.steampowered.com/app/1868140/) · [GTA V](https://store.steampowered.com/app/271590/) · [荒野大镖客 2](https://store.steampowered.com/app/1174180/) · [赛博朋克 2077](https://store.steampowered.com/app/1091500/)
