from typing import Literal

import chess


def legal_moves(board: chess.Board) -> list[str]:
    """List the legal moves for the side to move in UCI notation."""
    return [move.uci() for move in board.legal_moves]


def apply_move(board: chess.Board, notation: str) -> chess.Move:
    """Play a legal UCI or SAN move in place, or raise ValueError."""
    try:
        move = board.parse_uci(notation)
    except chess.InvalidMoveError:
        move = board.parse_san(notation)

    if not move:
        raise ValueError("Null moves are not legal.")

    board.push(move)
    return move


def position_status(
    board: chess.Board,
) -> Literal["checkmate", "stalemate", "check", "normal"]:
    """Report check, checkmate, or stalemate for the side to move."""
    if board.is_checkmate():
        return "checkmate"
    if board.is_stalemate():
        return "stalemate"
    if board.is_check():
        return "check"
    return "normal"
