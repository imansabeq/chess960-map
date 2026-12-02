"""
Re-evaluates all 960 Chess960 starting positions at a higher depth.

- Saves progress every 10 positions, so you can stop it with Ctrl+C
  and run it again later: it continues where it stopped.
- Backs up your old results.json as results_depth14.json (once),
  then writes the new results to results.json when all 960 are done.

Run (venv activated, same folder as results.json):
    python evaluate960_deep.py
"""
import json
import os
import shutil
import time

import chess
import chess.engine

STOCKFISH_PATH = "./stockfish-linux-x86-64-universal"
DEPTH = 22                      # use 20 if it is too slow
THREADS = os.cpu_count() or 1
HASH_MB = 512
PARTIAL = "results_partial_deep.json"
BACKUP = "results_depth14.json"

# Back up the old results once
if os.path.exists("results.json") and not os.path.exists(BACKUP):
    shutil.copy("results.json", BACKUP)
    print(f"Backed up old results to {BACKUP}")

# Load progress from a previous (interrupted) run
done = {}
if os.path.exists(PARTIAL):
    with open(PARTIAL, encoding="utf-8") as f:
        done = {d["id"]: d for d in json.load(f)}
    print(f"Resuming: {len(done)}/960 already done")


def save_partial():
    with open(PARTIAL, "w", encoding="utf-8") as f:
        json.dump(list(done.values()), f, ensure_ascii=False)


engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
engine.configure({"Threads": THREADS, "Hash": HASH_MB})

start = time.time()
started_with = len(done)
try:
    for pos_id in range(960):
        if pos_id in done:
            continue
        board = chess.Board.from_chess960_pos(pos_id)
        board.chess960 = True
        info = engine.analyse(board, chess.engine.Limit(depth=DEPTH))
        score = info["score"].white().score(mate_score=10000)
        done[pos_id] = {
            "id": pos_id,
            "back_rank": board.fen().split("/")[-1].split(" ")[0],
            "fen": board.fen(),
            "eval": score / 100,
            "best_move": board.san(info["pv"][0]),
        }
        n_new = len(done) - started_with
        if n_new % 10 == 0:
            save_partial()
            per_pos = (time.time() - start) / n_new
            left = (960 - len(done)) * per_pos
            print(f"{len(done)}/960 done, about {left / 3600:.1f} hours left")
finally:
    save_partial()
    engine.quit()

if len(done) == 960:
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump([done[i] for i in range(960)], f, ensure_ascii=False)
    print("Finished! results.json now holds the depth", DEPTH, "results.")
else:
    print(f"Stopped at {len(done)}/960. Run the script again to continue.")
