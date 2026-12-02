"""
Re-analyzes a random sample of positions at a higher depth and compares the
results with the ones in results.json. This tells you how reliable the
evaluations from the first run are.

Run (same folder as results.json, venv activated):
    python depth_test.py
"""
import json
import random
import statistics as st

import chess
import chess.engine

STOCKFISH_PATH = "./stockfish-linux-x86-64-universal"
DEPTH_LOW = 14      # the DEPTH you used in evaluate960.py
DEPTH_HIGH = 22     # lower this to 18 if it is too slow
SAMPLE_SIZE = 30

with open("results.json", encoding="utf-8") as f:
    data = {d["id"]: d for d in json.load(f)}

random.seed(960)  # fixed seed so the sample is reproducible
ids = random.sample(sorted(data), SAMPLE_SIZE)

engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
rows = []
try:
    for n, pos_id in enumerate(ids, 1):
        board = chess.Board.from_chess960_pos(pos_id)
        board.chess960 = True
        info = engine.analyse(board, chess.engine.Limit(depth=DEPTH_HIGH))
        high = info["score"].white().score(mate_score=10000) / 100
        best = board.san(info["pv"][0])
        rows.append((pos_id, data[pos_id]["eval"], high, data[pos_id]["best_move"], best))
        print(f"{n}/{SAMPLE_SIZE} done")
finally:
    engine.quit()

low = [r[1] for r in rows]
high = [r[2] for r in rows]
diffs = [abs(h - l) for l, h in zip(low, high)]

lines = [
    f"Sample: {SAMPLE_SIZE} positions, depth {DEPTH_LOW} vs depth {DEPTH_HIGH}",
    f"Mean absolute difference: {st.mean(diffs):.3f} pawns",
    f"Max absolute difference: {max(diffs):.3f} pawns",
    f"Mean eval at depth {DEPTH_LOW}: {st.mean(low):+.3f}",
    f"Mean eval at depth {DEPTH_HIGH}: {st.mean(high):+.3f}",
    f"Correlation between the two: {st.correlation(low, high):.3f}",
    f"Best move changed in {sum(1 for r in rows if r[3] != r[4])} of {SAMPLE_SIZE} positions",
    "",
    "id, eval_low, eval_high, best_low, best_high",
]
lines += [f"{r[0]}, {r[1]:+.2f}, {r[2]:+.2f}, {r[3]}, {r[4]}" for r in rows]

text = "\n".join(lines)
print("\n" + text)
with open("depth_test.txt", "w", encoding="utf-8") as f:
    f.write(text)
print("\nSaved to depth_test.txt")
