"""
Reads results.json and prints summary statistics about the 960 positions.
Saves the same text to analysis.txt so you can copy numbers into the README.

Run (in the same folder as results.json):
    python analyze960.py
"""
import json
import statistics as st

with open("results.json", encoding="utf-8") as f:
    data = json.load(f)

evals = [d["eval"] for d in data]
by_id = {d["id"]: d for d in data}
lines = []


def out(s=""):
    print(s)
    lines.append(s)


out("=== Overall ===")
out(f"Positions: {len(data)}")
out(f"Mean eval: {st.mean(evals):+.3f}")
out(f"Median eval: {st.median(evals):+.3f}")
out(f"Std deviation: {st.pstdev(evals):.3f}")
out(f"Min / Max: {min(evals):+.2f} / {max(evals):+.2f}")

out()
out("=== How many positions are balanced? ===")
for limit in (0.2, 0.3, 0.5, 1.0):
    n = sum(1 for e in evals if abs(e) <= limit)
    out(f"|eval| <= {limit}: {n} positions ({n / len(data) * 100:.1f}%)")

out()
out("=== Standard chess (position 518) ===")
std = by_id[518]
rank = sorted(data, key=lambda d: abs(d["eval"])).index(std) + 1
out(f"{std['back_rank']}  eval {std['eval']:+.2f}  best move {std['best_move']}")
out(f"Balance rank: {rank} of 960 (1 = most balanced)")

out()
out("=== 5 most balanced ===")
for d in sorted(data, key=lambda d: abs(d["eval"]))[:5]:
    out(f"#{d['id']:>3}  {d['back_rank']}  {d['eval']:+.2f}")

out()
out("=== 5 best for White ===")
for d in sorted(data, key=lambda d: -d["eval"])[:5]:
    out(f"#{d['id']:>3}  {d['back_rank']}  {d['eval']:+.2f}")

out()
out("=== 5 best for Black ===")
for d in sorted(data, key=lambda d: d["eval"])[:5]:
    out(f"#{d['id']:>3}  {d['back_rank']}  {d['eval']:+.2f}")

out()
out("=== Average eval by piece placement (files a-h) ===")
for piece, name in (("Q", "Queen"), ("K", "King"), ("N", "Knight")):
    out(f"{name}:")
    for file_idx in range(8):
        group = [d["eval"] for d in data if d["back_rank"][file_idx] == piece]
        if group:
            out(f"  file {'abcdefgh'[file_idx]}: {st.mean(group):+.3f}  ({len(group)} positions)")

out()
out("=== Most common best opening moves ===")
counts = {}
for d in data:
    counts[d["best_move"]] = counts.get(d["best_move"], 0) + 1
for move, n in sorted(counts.items(), key=lambda x: -x[1])[:8]:
    out(f"{move}: {n}")

with open("analysis.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("\nSaved to analysis.txt")
