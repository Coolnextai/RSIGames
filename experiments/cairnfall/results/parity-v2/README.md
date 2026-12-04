# parity-v2: results of the first run from zero

[中文](README.zh-CN.md)

This is the first complete run of the [CAIRNFALL learning layer experiment](../../README.md) starting from empty knowledge. The learner wrote the control rules from its own games and paired replay trials only, then froze one version, which was accepted on sealed seeds it had never seen.

## Results

| Stage | Numbers |
| --- | --- |
| Training | 18 games (budget 90), 21 paired trials (budget 260), 0 binding revisions (budget 8) |
| Controller | v0 to v8, rule count 0 → 7 → 9 → 10 → 12 → 13 → 14 → 15 → 17 |
| Freeze | v8, sha256 of `freeze.json` is `d99e215a…2ab57` |
| Acceptance | Boss 10, Zheryx, one game on each of 30 sealed seeds: **28 wins, 2 losses**. The protocol's bar is 20/30 |

- In the two losses the boss had 9.5% and 12.0% of its health left.
- The frozen version took 7.3 hits per game on average; GameAgent sent 49.5 commands per game.
- All 30 games completed on the first attempt; none was rerun.

In training, Morok, Ghaer, Korvath, Umbra, Kaelum and Zheryx were each lost at least once before being won; Vosk, Selene, Thalos and Nirrak were won on the first try. Umbra was the hardest: it took 4 games, with the controller revised from v3 to v6, before the first win.

## What you can check yourself

- The sha256 of `freeze/freeze.json` equals the value in `freeze/freeze.sha256`.
- The sha256 of `acceptance/protocol.md` equals `protocol_sha256` in `acceptance/protocol-lock.json`.
- The sha256 of `acceptance/round1-seeds.revealed.json` equals `round1_commitment` in `protocol-lock.json`. The commitment was published after the freeze and before the first acceptance game; the seeds were revealed after acceptance ended.
- Every line of `acceptance/round1-games.jsonl` carries `freeze_sha256`, showing that acceptance used the frozen version.

## Files

| File | Contents |
| --- | --- |
| `training/v2-state.json` | Training ledger: every game, trial, controller version and learner note |
| `training/launch.json` | Launch record: empty starting knowledge, credential source, hashes of every code file |
| `training/zheryx-training-seeds.json` | Seeds used to train on boss 10, checked disjoint from the sealed seeds |
| `freeze/freeze.json`, `freeze.sha256` | The frozen controller v8 and its hash |
| `acceptance/protocol.md` | Acceptance protocol v2.1 (Chinese) |
| `acceptance/protocol-lock.json` | Protocol hash and the round-1 seed commitment |
| `acceptance/round1-seeds.revealed.json` | The 30 acceptance seeds and salt, revealed |
| `acceptance/round1-acceptance.jsonl` | Acceptance ledger, one line per seed |
| `acceptance/round1-recount.json` | Recount of the ledger |
| `acceptance/round1-games.jsonl` | Detailed result of each acceptance game |

## Raw records

Per-game inputs, native frame records and logs are not in the repository. They are published as an asset of the Release [`cairnfall-parity-v2-data`](https://github.com/Coolnextai/RSIGames-Play/releases/tag/cairnfall-parity-v2-data) (about 8 MB compressed). Neither the game copy nor the game source the learner read is in any published file.

After extracting the archive, reuse the live experiment's terminal verifier to
audit all 30 acceptance games offline (Python 3.12 on Linux or macOS):

```sh
python experiments/cairnfall/audit_acceptance.py /path/to/cairnfall-parity-v2-raw
```

Run from the repository root. The command checks the exact revealed seed set
and rebuilds each published result from the saved terminal view, original
engine log and native journal. Expect 28 victories and 2 wipes. It does not
run the game, call a model or prove when the recorded commitment was published.
