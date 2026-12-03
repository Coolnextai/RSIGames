# Contributing to RSIGames-Play · 参与贡献

| 贡献类型 | 一份可复核的贡献包含什么 |
| --- | --- |
| [游戏适配器](docs/adapters.md) | 说明游戏版本、平台、控制层及许可。提交最小启动命令、一次动作前后的真实回执、幂等处理与一个能复位的起点。例如在《胡闹厨房 2》中固定搭档，提交一份订单，保存交单或超时回执。 |
| [评测场景标定](benchmarks/smb1-world-1-1/README.md) | 提交题号、模拟器版本、存档哈希、目标区或标线、成功和失败事件、帧预算与可复核的输入轨迹。说明模型能看到什么，记录判分器如何从游戏读取证据。新场景应单独指定题集版本。 |
| [新游戏提议](.github/ISSUE_TEMPLATE/new-game.md) | 说明如何复位、判定成功、固定版本并让第三方复现。商业展示可另外说明可复现的替代环境。 |

For an adapter PR, include a runnable example and an actual game receipt. For scene calibration, include state identity, event definitions and a reference input trace. For a new game proposal, describe its reset, success signal, version pin and independent reproduction steps.

在完成首页快速开始后，用本地模拟模型运行回归测试。Python 使用 3.12，Node.js 使用 24 或更高版本。

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python benchmarks/smb1-world-1-1/score.py
.venv/bin/python -m unittest discover -s benchmarks/smb1 -v  # 历史短任务题集
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```
