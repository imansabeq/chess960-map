# Chess960 Map

An interactive map of all 960 Chess960 starting positions, colored by Stockfish's evaluation.
Click a square to see the position, its evaluation, and the engine's best opening move.

**Live demo:** <https://imansabeq.github.io/chess960-map/>

## What it does

- Analyzes every Chess960 starting position with Stockfish 19.
- Shows the results as a 960-square grid (green = balanced, red = better for White).
- Filters: most balanced, most imbalanced, and a random balanced position to play with a friend.
- Opens any position in Lichess for analysis.
- English / Arabic interface.

## How it works

1. `evaluate960.py` and `evaluate960_deep.py` generate each position with `python-chess` (`Board.from_chess960_pos`), analyze it with Stockfish at a fixed depth, and save the results to `results.json`. The first run used depth 14; the final results use depth 22.
2. `analyze960.py` computes summary statistics from the results.
3. `generate_readme.py` builds the findings below directly from the data.
4. `index.html` is a static page (plain HTML/CSS/JS, no framework) that loads `results.json` and renders the grid and board.

## Findings

- Average evaluation across all 960 positions: **+0.25** (median +0.23, standard deviation 0.12), which reflects White's first-move advantage.
- No starting position meaningfully favors Black (minimum -0.03); the maximum is +0.88.
- 74% of positions are within 0.3 pawns of equality and 98% within 0.5, so most Chess960 starts are close to equally balanced.
- Standard chess (position 518) evaluates at **+0.29** and ranks 676 of 960 for balance (1 = most balanced).
- Among the most balanced positions is **#210 (BNQRKBNR, +0.00)**; among the most favorable for White is **#80 (BBNNRKRQ, +0.88)**.
- Queen placement: average evaluation ranges from +0.23 (file b) to +0.28 (file h), a spread of 0.05 pawns.
- Knight placement: average evaluation ranges from +0.22 (file e) to +0.27 (file h), a spread of 0.04 pawns.
- The most frequent best first moves are e4 (172), d4 (164), c4 (126). Knight moves are the engine's choice in 47 positions.

## Limitations

- Evaluations use a fixed search depth of 22, so they are approximations, not ground truth.
- Comparing all 960 positions between depth 14 and depth 22: mean absolute difference 0.10 pawns (max 0.71), correlation 0.44, and the same best first move in 443 of 960 positions.
- The overall average was +0.27 at depth 14 and +0.25 at depth 22, so aggregate results are stable even though individual evaluations shift.
- Individual evaluations shift by about 0.1 pawns between depths, which is comparable to the whole spread across positions (standard deviation 0.12), so most positions cannot be reliably ranked against each other. The largest single change between depths was 0.71 pawns. Only large gaps are likely to be meaningful.
- Only the starting position is evaluated, not how the game actually unfolds.
- A single engine and version (Stockfish 19) was used, and evaluation is not the same as practical difficulty for human players.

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
## Related work

All 960 starting positions have been evaluated before, including by Sesse (Stockfish 9, depth ~40) and in
Marc Barthelemy's "Not all Chess960 positions are equally complex" (arXiv:2512.14319, Stockfish 17.1, depth 30).
This project reproduces that kind of analysis at a lower depth and focuses on an interactive visualization
and on quantifying how much the results move with search depth.


## Tech

Python, python-chess, Stockfish, HTML/CSS/JavaScript, GitHub Pages.
