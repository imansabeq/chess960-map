"""
Generates a complete README.md from the real results, so every number in it
comes from your data. Run it AFTER evaluate960_deep.py has finished.

Needs in the same folder:
    results.json           (depth 22 results)
    results_depth14.json   (the backup of the first run; optional, used for the comparison)

Run:
    python generate_readme.py
"""
import json
import os
import statistics as st

DEPTH_NEW = 22
DEPTH_OLD = 14
STOCKFISH_VERSION = "19"
DEMO_LINK = "<YOUR GITHUB PAGES LINK>"   # replace after publishing (or edit README.md by hand)

with open("results.json", encoding="utf-8") as f:
    data = json.load(f)
by_id = {d["id"]: d for d in data}
evals = [d["eval"] for d in data]
n = len(data)

mean, median, std = st.mean(evals), st.median(evals), st.pstdev(evals)
lo, hi = min(evals), max(evals)
pct = lambda lim: sum(1 for e in evals if abs(e) <= lim) / n * 100

by_balance = sorted(data, key=lambda d: abs(d["eval"]))
std_pos = by_id[518]
std_rank = by_balance.index(std_pos) + 1
most_balanced = by_balance[0]
best_white = max(data, key=lambda d: d["eval"])

# Black-favoring positions
black_fav = sum(1 for e in evals if e < -0.1)
if black_fav == 0:
    black_line = f"No starting position meaningfully favors Black (minimum {lo:+.2f}); the maximum is {hi:+.2f}."
else:
    black_line = f"{black_fav} positions favor Black by more than 0.1 pawns (minimum {lo:+.2f}); the maximum is {hi:+.2f}."


def placement_line(piece, name):
    avgs = {}
    for i in range(8):
        g = [d["eval"] for d in data if d["back_rank"][i] == piece]
        if g:
            avgs["abcdefgh"[i]] = st.mean(g)
    low_f = min(avgs, key=avgs.get)
    high_f = max(avgs, key=avgs.get)
    spread = avgs[high_f] - avgs[low_f]
    return (f"{name} placement: average evaluation ranges from {avgs[low_f]:+.2f} (file {low_f}) "
            f"to {avgs[high_f]:+.2f} (file {high_f}), a spread of {spread:.2f} pawns.")


counts = {}
for d in data:
    counts[d["best_move"]] = counts.get(d["best_move"], 0) + 1
top = sorted(counts.items(), key=lambda x: -x[1])[:3]
top_text = ", ".join(f"{m} ({c})" for m, c in top)
knight_best = sum(1 for d in data if d["best_move"].startswith("N"))

# Depth comparison
comparison = ""
if os.path.exists("results_depth14.json"):
    with open("results_depth14.json", encoding="utf-8") as f:
        old = {d["id"]: d for d in json.load(f)}
    ids = sorted(set(old) & set(by_id))
    a = [old[i]["eval"] for i in ids]
    b = [by_id[i]["eval"] for i in ids]
    diffs = [abs(x - y) for x, y in zip(a, b)]
    same_move = sum(1 for i in ids if old[i]["best_move"] == by_id[i]["best_move"])
    comparison = (
        f"- Comparing all {len(ids)} positions between depth {DEPTH_OLD} and depth {DEPTH_NEW}: "
        f"mean absolute difference {st.mean(diffs):.2f} pawns (max {max(diffs):.2f}), "
        f"correlation {st.correlation(a, b):.2f}, and the same best first move in {same_move} of {len(ids)} positions.\n"
        f"- The overall average was {st.mean(a):+.2f} at depth {DEPTH_OLD} and {st.mean(b):+.2f} at depth {DEPTH_NEW}, "
        f"so aggregate results are stable even though individual evaluations shift."
    )

readme = f"""# Chess960 Map

An interactive map of all 960 Chess960 starting positions, colored by Stockfish's evaluation.
Click a square to see the position, its evaluation, and the engine's best opening move.

**Live demo:** {DEMO_LINK}

## What it does

- Analyzes every Chess960 starting position with Stockfish {STOCKFISH_VERSION}.
- Shows the results as a 960-square grid (green = balanced, red = better for White).
- Filters: most balanced, most imbalanced, and a random balanced position to play with a friend.
- Opens any position in Lichess for analysis.
- English / Arabic interface.

## How it works

1. `evaluate960.py` and `evaluate960_deep.py` generate each position with `python-chess` (`Board.from_chess960_pos`), analyze it with Stockfish at a fixed depth, and save the results to `results.json`. The first run used depth {DEPTH_OLD}; the final results use depth {DEPTH_NEW}.
2. `analyze960.py` computes summary statistics from the results.
3. `generate_readme.py` builds the findings below directly from the data.
4. `index.html` is a static page (plain HTML/CSS/JS, no framework) that loads `results.json` and renders the grid and board.

## Findings

- Average evaluation across all {n} positions: **{mean:+.2f}** (median {median:+.2f}, standard deviation {std:.2f}), which reflects White's first-move advantage.
- {black_line}
- {pct(0.3):.0f}% of positions are within 0.3 pawns of equality and {pct(0.5):.0f}% within 0.5, so most Chess960 starts are close to equally balanced.
- Standard chess (position 518) evaluates at **{std_pos['eval']:+.2f}** and ranks {std_rank} of {n} for balance (1 = most balanced).
- The most balanced position is **#{most_balanced['id']} ({most_balanced['back_rank']}, {most_balanced['eval']:+.2f})**; the most favorable for White is **#{best_white['id']} ({best_white['back_rank']}, {best_white['eval']:+.2f})**.
- {placement_line('Q', 'Queen')}
- {placement_line('N', 'Knight')}
- The most frequent best first moves are {top_text}. Knight moves are the engine's choice in {knight_best} positions.

## Limitations

- Evaluations use a fixed search depth of {DEPTH_NEW}, so they are approximations, not ground truth.
{comparison}
- Because of this, small differences between two positions (a few hundredths of a pawn) are within the noise. The map is reliable for telling "roughly balanced" from "clearly favors White", not for ranking positions precisely.
- Only the starting position is evaluated, not how the game actually unfolds.
- A single engine and version (Stockfish {STOCKFISH_VERSION}) was used, and evaluation is not the same as practical difficulty for human players.

## Run it yourself

```bash
python3 -m venv venv
source venv/bin/activate
pip install chess

# 1. Edit STOCKFISH_PATH in the script, then run the analysis
python evaluate960_deep.py   # resumable; saves progress as it goes

# 2. Optional: stats and README generation
python analyze960.py
python generate_readme.py

# 3. View the site
python3 -m http.server 8000
# open http://localhost:8000
```

## Tech

Python, python-chess, Stockfish, HTML/CSS/JavaScript, GitHub Pages.
"""

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
print("README.md written.")
if "<YOUR" in readme:
    print("Remember to replace the demo link placeholder in README.md after publishing.")
