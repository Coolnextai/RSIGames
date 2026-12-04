# parity-v2：首次从零运行的结果

[English](README.md)

这是 [CAIRNFALL 学习层实验](../../README.zh-CN.md)第一次从空知识起步的完整运行。学习层只靠自己的对局和配对回放试验写出了控制规则，然后冻结一个版本，在它从未见过的封存种子上验收。

## 结果

| 阶段 | 数字 |
| --- | --- |
| 训练 | 18 局（预算 90）、21 次配对试验（预算 260）、接口修订 0 次（预算 8） |
| 控制器 | v0 到 v8，规则数 0 → 7 → 9 → 10 → 12 → 13 → 14 → 15 → 17 |
| 冻结 | v8，`freeze.json` 的 sha256 为 `d99e215a…2ab57` |
| 验收 | 第十关 Zheryx，30 个封存种子各打一局：**胜 28，负 2**。协议的及格线是 20/30 |

- 两局失利时 Boss 只剩 9.5% 和 12.0% 血量。
- 冻结版平均每局被击中 7.3 次，GameAgent 平均每局下 49.5 条指令。
- 30 局都是第一次就跑完，没有重跑。

训练里，学习层在每个 Boss 上第一次出战的结果是：Morok、Ghaer、Korvath、Umbra、Kaelum、Zheryx 先输后赢，Vosk、Selene、Thalos、Nirrak 一次就赢。最难的是 Umbra：用了 4 局，控制器从 v3 改到 v6 才赢。

## 可以自己核对的部分

- `freeze/freeze.json` 的 sha256 等于 `freeze/freeze.sha256` 中的值。
- `acceptance/protocol.md` 的 sha256 等于 `acceptance/protocol-lock.json` 中的 `protocol_sha256`。
- `acceptance/round1-seeds.revealed.json` 的 sha256 等于 `protocol-lock.json` 中的 `round1_commitment`。这个承诺在冻结之后、第一局验收之前公布，种子在验收结束后才揭示。
- `acceptance/round1-games.jsonl` 每一行都带有 `freeze_sha256`，可以确认验收用的就是冻结版。

## 文件

| 文件 | 内容 |
| --- | --- |
| `training/v2-state.json` | 训练台账：每一局、每次试验、每个控制器版本和学习层的笔记 |
| `training/launch.json` | 启动记录：起始知识为空、凭据来源、各代码文件的哈希 |
| `training/zheryx-training-seeds.json` | 第十关训练用的种子，已核对与封存种子不重叠 |
| `freeze/freeze.json`、`freeze.sha256` | 冻结的控制器 v8 及其哈希 |
| `acceptance/protocol.md` | 验收协议 v2.1（中文） |
| `acceptance/protocol-lock.json` | 协议哈希和第 1 轮种子承诺 |
| `acceptance/round1-seeds.revealed.json` | 揭示后的 30 个验收种子和盐 |
| `acceptance/round1-acceptance.jsonl` | 验收台账，每个种子一行 |
| `acceptance/round1-recount.json` | 根据台账重新计数的结果 |
| `acceptance/round1-games.jsonl` | 每局验收的详细结果 |

## 原始记录

每局的输入、原生帧记录和日志不放进仓库，作为 Release [`cairnfall-parity-v2-data`](https://github.com/Coolnextai/RSIGames-Play/releases/tag/cairnfall-parity-v2-data) 的附件发布（压缩后约 8 MB）。游戏副本和学习层读到的游戏源码不在任何发布内容里。

解压后，在仓库根目录运行以下命令（Linux 或 macOS，Python 3.12）：

```sh
python experiments/cairnfall/audit_acceptance.py /path/to/cairnfall-parity-v2-raw
```

命令复用实验的终局验证逻辑，核对公开的 30 个种子，并根据保留的终局状态、引擎日志和原生日志重算结果。预期为 28 胜、2 负。此检查不会启动游戏、调用模型或证明种子承诺的公布时间。
