# RSIGames-Play

**English** · [简体中文](README.zh-CN.md)

**An open-source framework for research on recursive self-improvement (RSI) in game-playing agents.**

Our goal is to give game-playing agents the ability to learn independently and keep improving as they play. An agent should learn from each success and failure, recognize which lessons still apply in an unfamiliar situation, and try a new approach when an old strategy breaks down.

<a id="框架分层"></a>

## Architecture

![RSIGames-Play architecture. The Gameplay Agent records actions and receipts. The Learning Agent revises and tests rules offline. Reviewed rules can guide later decisions. The dashed loop for revising the extraction method is planned.](docs/media/architecture-en.svg)

| Module | How it works in v0.1 |
| --- | --- |
| Gameplay Agent · single episode | The adapter supplies game state and available actions. The strategy agent calls the LLM to choose an action while observation continues. Before submission, the runtime checks the session, state version and expiry. A game receipt confirms the outcome. |
| Learning Agent · across episodes | Offline scripts extract rules, revise them against counterexamples and retest them on unseen layouts. After maintainer review, the frozen rule can guide later decisions when its conditions match. |
| Paired evaluation | Run the same model on the same map with the same budget, with and without a frozen rule. Compare success rates, deaths, and native steps. |

[Evaluation and scoring (中文)](docs/evaluation.md) · [Learning and rule validation (中文)](docs/learning.md) · [Runtime design (中文)](DESIGN.md) · [Run records (中文)](docs/experiments.md) · [Architecture diagram (中文)](docs/media/rsi-framework-blue.svg)

## Replay offline

Install Git and Python 3.12, then run the commands for your operating system to replay the archived episodes offline. No model account is required.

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

Replay checks the game state, reward, and termination flags after each action. A successful run on the current archive ends with `Verified 62 episodes, 1050 native steps.`

## Play live

For live play on macOS or Linux, start with the Python environment above, then install Node.js 24+ and npm. This path calls a model and requires an API key. The runtime defaults to DeepSeek’s `deepseek-flash`.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
export DEEPSEEK_API_KEY='your-api-key'

mkdir -p local
world=$(mktemp -d "$PWD/local/sandbox.XXXXXX")
cp state/fixture.json "$world/fixture.json"
GAMEAGENT_ROOT="$world" .venv/bin/python run.py --adapter sandbox
```

In a second terminal, run `.venv/bin/python monitor.py` from the project root. Open the local address it prints to inspect what the agent saw, which action it chose, and what the game confirmed. Press Ctrl+C in each terminal to stop. For another endpoint that supports streaming Chat Completions and tool calls, set `GAMEAGENT_API_KEY`, `GAMEAGENT_MODEL_URL`, and `GAMEAGENT_MODEL`. [Runtime entry point](run.py)

The sandbox task is to move from position 0 to position 3. Start each episode in a fresh state directory. Reusing the directory resumes the previous episode.

## Build an adapter

Create `adapters/<name>.py` and implement two functions. The sandbox shows the complete path from a starting position of 0 to a goal of 3. [Sandbox source](adapters/sandbox.py) · [Adapter protocol (中文)](docs/adapters.md)

| Function | Responsibility |
| --- | --- |
| `observe(root)` | Return the goal, visible state and available actions, together with session identity, state version and snapshot expiry. |
| `act(root, intent)` | Recheck that the intent is current, deduplicate its ID, submit the action and read back the actual game outcome. |

For evaluation, define reproducible starts, a verifiable success criterion, and holdout tasks. Each new game needs rules tied to its own observations and outcomes.

<a id="evaluation"></a>

## Model comparison

**The first benchmark is in preparation. Games and tasks are pending.** Each model receives the same starting conditions, visible information, available actions, and budgets.

Planned model families are shown below. Each slot will hold a video or GIF from the tested version.

<table width="100%">
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Claude</strong><br>Anthropic</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>GPT</strong><br>OpenAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Gemini</strong><br>Google</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>DeepSeek</strong><br>DeepSeek</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Qwen</strong><br>Alibaba</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Kimi</strong><br>Moonshot AI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>GLM</strong><br>Z.ai (Zhipu AI)</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>MiniMax</strong><br>MiniMax</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Step</strong><br>StepFun</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center" valign="top">
      <p><strong>Grok</strong><br>xAI</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
    <td width="33%" align="center" valign="top">
      <p><strong>Llama</strong><br>Meta</p>
      <img src="docs/media/model-replay-placeholder.svg" alt="" width="100%">
      <p>Gameplay footage pending</p>
    </td>
  </tr>
</table>

| Dimension | Weight | What it measures |
| --- | ---: | --- |
| Task completion | 50 | Completion rate on standard scenarios |
| Reliability | 20 | Rate of verified outcomes, with timeouts, crashes, and receipt errors reported separately |
| Action efficiency | 15 | Native actions in successful episodes relative to a fixed reference policy |
| Generalization | 15 | Completion rate on unseen starts, maps, or reproducible variations |

Results will include exact model IDs, dates, episode records, and representative replays. Paired runs on the same model and starts will measure the effect of cross-episode hints. [Scoring and episode format (中文)](docs/evaluation.md)

<a name="same-model-with-and-without-rsiplaygames"></a>

## Framework evaluation

**Planned benchmark.** The same model will attempt the same task from the same initial game state in both configurations. We will compare its action choices and how often it completes the task.

| Configuration | How the model interacts with the game |
| --- | --- |
| Direct model baseline | A minimal loop gives the model the visible state and available actions, submits its choice, and returns the game’s response. The model receives no cross-episode hints. |
| RSIGames-Play | The model chooses from the same actions. The runtime rechecks the game state before submission and confirms the outcome from the game receipt. If the game state changes, the runtime can reject a stale action. |

![Paired replay placeholder for the same model and starting state. Left: direct model baseline. Right: RSIGames-Play.](docs/media/framework-comparison-en.svg)

Each episode starts in a fresh session. Each pair uses the same model version, sampling settings, starting state, objective, base prompt, visible information, actions, and budgets. Both configurations run with cross-episode hints disabled. Replays will align by game step so readers can see where the two runs diverge.

Results will include the framework commit, episode records, dimension scores, paired changes, and failure reasons. A separate comparison measures cross-episode hints by toggling frozen experience on the same runtime. [Comparison design (中文)](docs/evaluation.md#对照方式)

## Roadmap

- [x] Single-episode runtime with observation, action validation, game receipts and crash reconciliation.
- [x] Step-by-step replay of archived episodes in CI.
- [x] Offline rule extraction, frozen evaluation and a paired gameplay runner.
- [ ] Multi-generation RSI using evaluation feedback to automatically revise how rules are extracted or selected.
- [ ] First commercial-game adapter, with a turn-based game as the initial target.
- [ ] Native Windows support for live play and support for remote adapters.

## Contribute

Start with one verifiable task. For Overcooked! 2, for example, read the current order, submit a delivery, and record whether the game accepted it before the timer ran out. Include the control interface and license, launch command, one action and its receipt, and the condition for success on a fresh task. [Open a draft pull request](https://github.com/Coolnextai/RSIGames-Play/compare)

Run the local checks from the project root after the Python setup. Tests use a simulated model and require no API key.

```sh
(cd runtime && npm ci --ignore-scripts --no-audit --no-fund)
.venv/bin/python -m unittest discover -s tests -v
node --test tests/test_*.mjs
.venv/bin/python benchmarks/replay.py
```

## License

[Apache License 2.0](LICENSE). See the [license directory](docs/licenses/) for dependency notices. Third-party control projects have their own licenses.

<a id="特别鸣谢"></a>

## Special thanks

Thank you to [@JunyeZzzz](https://github.com/JunyeZzzz) and [@belfiore04](https://github.com/belfiore04) for their participation and support.
