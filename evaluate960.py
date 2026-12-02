"""
Evaluates all 960 Chess960 starting positions with Stockfish
and saves the results to results.json.

Setup (once):
    pip install chess
    Download Stockfish from https://stockfishchess.org/download/
    and put its path in STOCKFISH_PATH below.

Run:
    python evaluate960.py
"""
import json
import chess
import chess.engine

STOCKFISH_PATH = "./stockfish-linux-x86-64-universal"  # change this to your path
DEPTH = 14  # higher = more accurate but slower

results = []
engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)

try:
    for pos_id in range(960):
        board = chess.Board.from_chess960_pos(pos_id)
        board.chess960 = True

        info = engine.analyse(board, chess.engine.Limit(depth=DEPTH))
        score = info["score"].white().score(mate_score=10000)  # centipawns, + = White better
        best = info["pv"][0]

        results.append({
            "id": pos_id,
            "back_rank": board.fen().split("/")[-1].split(" ")[0],  # white pieces, e.g. RNBQKBNR
            "fen": board.fen(),
            "eval": score / 100,  # in pawns
            "best_move": board.san(best),
        })

        if pos_id % 20 == 0:
            print(f"{pos_id}/960 done")
finally:
    engine.quit()

with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False)

print("Finished! results.json saved.")
