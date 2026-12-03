"""Compatibility entry point for the MiniGrid learning experiment."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from learning.lavagap import (DATA, EVAL_SEEDS, GAME, PROBE_ACTIONS, PROJECT, TRAIN_IDS,
                              TRAIN_SEED, VERSION, collect_experience, derive_experience,
                              evaluate, main, training_steps)

if __name__ == "__main__":
    main()
