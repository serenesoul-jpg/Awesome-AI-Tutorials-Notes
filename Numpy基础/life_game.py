"""Conway's Game of Life implemented with NumPy.

Run:
    python Numpy基础/life_game.py

Optional examples:
    python Numpy基础/life_game.py --size 30 --steps 80 --density 0.25
    python Numpy基础/life_game.py --pattern glider
"""

from __future__ import annotations

import argparse
import time

import numpy as np


def random_board(size: int, density: float, seed: int | None = None) -> np.ndarray:
    """Create a random board where 1 means alive and 0 means dead."""
    rng = np.random.default_rng(seed)
    return (rng.random((size, size)) < density).astype(np.uint8)


def glider_board(size: int) -> np.ndarray:
    """Create a board with a classic moving glider pattern."""
    board = np.zeros((size, size), dtype=np.uint8)
    glider = np.array(
        [
            [0, 1, 0],
            [0, 0, 1],
            [1, 1, 1],
        ],
        dtype=np.uint8,
    )

    row = max(0, size // 2 - 1)
    col = max(0, size // 2 - 1)
    board[row : row + 3, col : col + 3] = glider
    return board


def count_neighbors(board: np.ndarray) -> np.ndarray:
    """Count alive neighbors for each cell.

    np.roll makes the board wrap around at edges, so the top edge connects to
    the bottom edge and the left edge connects to the right edge.
    """
    neighbors = np.zeros_like(board, dtype=np.uint8)
    for row_shift in (-1, 0, 1):
        for col_shift in (-1, 0, 1):
            if row_shift == 0 and col_shift == 0:
                continue
            neighbors += np.roll(np.roll(board, row_shift, axis=0), col_shift, axis=1)
    return neighbors


def next_generation(board: np.ndarray) -> np.ndarray:
    """Advance the board by one generation using Conway's rules."""
    neighbors = count_neighbors(board)
    survives = (board == 1) & ((neighbors == 2) | (neighbors == 3))
    born = (board == 0) & (neighbors == 3)
    return (survives | born).astype(np.uint8)


def render(board: np.ndarray) -> str:
    """Render the board as terminal-friendly text."""
    lines = ["".join("#" if cell else "." for cell in row) for row in board]
    return "\n".join(lines)


def run(board: np.ndarray, steps: int, interval: float) -> None:
    """Print each generation as a simple terminal animation."""
    for step in range(steps):
        print("\033[H\033[J", end="")
        print(f"Conway's Game of Life | generation {step}")
        print(render(board))
        board = next_generation(board)
        time.sleep(interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Play Conway's Game of Life.")
    parser.add_argument("--size", type=int, default=25, help="Board width and height.")
    parser.add_argument("--steps", type=int, default=100, help="Number of generations.")
    parser.add_argument("--density", type=float, default=0.22, help="Initial alive ratio.")
    parser.add_argument("--seed", type=int, default=7, help="Random seed.")
    parser.add_argument(
        "--pattern",
        choices=("random", "glider"),
        default="random",
        help="Initial board pattern.",
    )
    parser.add_argument("--interval", type=float, default=0.12, help="Seconds per frame.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.size < 3:
        raise ValueError("--size must be at least 3")
    if not 0 <= args.density <= 1:
        raise ValueError("--density must be between 0 and 1")

    if args.pattern == "glider":
        board = glider_board(args.size)
    else:
        board = random_board(args.size, args.density, args.seed)

    run(board, args.steps, args.interval)


if __name__ == "__main__":
    main()
