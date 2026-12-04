import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import gameTools from '../runtime/game-tools.mjs';

const project = dirname(dirname(fileURLToPath(import.meta.url)));
const python = 'python3';
const worker = join(project, 'runtime', 'environment.py');
const local = join(project, 'local');

for (const scenario of ['prefetched', 'refreshed', 'retried']) {
  test(`learner links a ${scenario} action to its dispatch observation`, async () => {
    mkdirSync(local, { recursive: true });
    const root = mkdtempSync(join(local, 'learning-basis-'));
    const clock = join(root, 'round.json');
    const traceDir = join(root, 'flow-trace');
    Object.assign(process.env, { GAMEAGENT_ROOT: root, GAMEAGENT_HOME: root, GAMEAGENT_PROMPT_CLOCK: clock,
      GAMEAGENT_TRACE_DIR: traceDir, GAMEAGENT_ADAPTER: 'sandbox', GAMEAGENT_PYTHON: python });
    const exchange = (request) => JSON.parse(execFileSync(python, [worker], {
      input: JSON.stringify(request), encoding: 'utf8', cwd: project,
    }));
    const hooks = new Map(), tools = new Map();
    gameTools({ on: (name, fn) => hooks.set(name, fn), registerTool: tool => tools.set(tool.name, tool),
      getActiveTools: () => [], setActiveTools: () => {} });
    async function call(toolName, toolCallId, args) {
      hooks.get('tool_execution_start')({ toolName, toolCallId, args });
      const result = await tools.get(toolName).execute(toolCallId, args);
      hooks.get('tool_execution_end')({ toolName, toolCallId, result });
      return result.details;
    }

    try {
      writeFileSync(join(root, 'fixture.json'), JSON.stringify({
        session: 'learning-basis', revision: 1, position: 0, destination: 3,
      }));
      const before = exchange(null);
      writeFileSync(clock, JSON.stringify({ run_id: 'a'.repeat(32), observation: before }));
      hooks.get('before_agent_start')();
      const expectedPosition = scenario === 'prefetched' ? 0 : 1;
      if (expectedPosition) {
        const setup = exchange({ id: 'setup', action: 'advance', session: before.session, goal: before.goal,
          revision: before.revision, expires_at: before.observed_at + before.valid_for });
        assert.equal(setup.status, 'completed');
      }
      if (scenario === 'refreshed') {
        assert.equal((await call('game_observe', 'refresh', {})).facts.position, expectedPosition);
      }
      const receipt = await call('game_schedule', 'action', { choice: 1 });
      assert.equal(receipt.status, 'completed');
      assert.equal(receipt.position, expectedPosition + 1);
      hooks.get('agent_end')();

      const evidence = JSON.parse(execFileSync(python, ['-c',
        'import json, sys; from pathlib import Path; from learning.evidence import read_trace; ' +
        'print(json.dumps(read_trace(Path(sys.argv[1]))))', join(traceDir, 'events.sqlite3')],
      { encoding: 'utf8', cwd: project }));
      assert.equal(evidence.commands.length, 1);
      const [command] = evidence.commands;
      assert.equal(command.receipt.id, receipt.id);
      const basis = evidence.observations.find(item => item.event === command.observation_event);
      assert.equal(basis.view.facts.position, expectedPosition, 'evidence must describe the world before dispatch');
      assert.equal(basis.view.revision, String(expectedPosition + 1));
      assert.equal(evidence.observations.length, expectedPosition + 1);
    } finally {
      hooks.get('session_shutdown')();
      rmSync(root, { recursive: true, force: true });
    }
  });
}
