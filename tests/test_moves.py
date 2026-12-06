import chess
import pytest

from moves import apply_move, legal_moves, position_status


def test_starting_position_lists_legal_moves_without_changing_board():
    board = chess.Board()
    original_fen = board.fen()

    moves = legal_moves(board)

    assert len(set(moves)) == len(moves) == 20
    assert {"e2e4", "g1f3"} <= set(moves)
    assert "e2e5" not in moves
    assert board.fen() == original_fen
    assert not board.move_stack


@pytest.mark.parametrize("notation", ["e2e4", "e4"])
def test_apply_move_accepts_uci_and_san(notation):
    board = chess.Board()

    move = apply_move(board, notation)

    assert move.uci() == "e2e4"
    assert board.piece_at(chess.E4) == chess.Piece(chess.PAWN, chess.WHITE)
    assert board.piece_at(chess.E2) is None
    assert board.turn == chess.BLACK
    assert board.move_stack == [move]


@pytest.mark.parametrize("notation", ["e2e5", "e5", "invalid", "0000", "--"])
def test_rejected_move_does_not_change_board(notation):
    board = chess.Board()
    apply_move(board, "d4")
    apply_move(board, "a6")
    original_fen = board.fen()
    original_stack = board.move_stack.copy()

    with pytest.raises(ValueError):
        apply_move(board, notation)

    assert board.fen() == original_fen
    assert board.move_stack == original_stack


def test_kingside_castling_moves_king_and_rook():
    board = chess.Board("4k3/8/8/8/8/8/8/R3K2R w KQ - 0 1")

    assert "e1g1" in legal_moves(board)
    apply_move(board, "O-O")

    assert board.king(chess.WHITE) == chess.G1
    assert board.piece_at(chess.F1) == chess.Piece(chess.ROOK, chess.WHITE)
    assert board.piece_at(chess.H1) is None
    assert not board.has_castling_rights(chess.WHITE)


def test_en_passant_removes_the_passed_pawn():
    board = chess.Board()
    for notation in ("e4", "a6", "e5", "d5"):
        apply_move(board, notation)

    assert "e5d6" in legal_moves(board)
    apply_move(board, "exd6")

    assert board.piece_at(chess.D6) == chess.Piece(chess.PAWN, chess.WHITE)
    assert board.piece_at(chess.D5) is None


def test_promotion_replaces_the_pawn_with_the_selected_piece():
    board = chess.Board("7k/P7/8/8/8/8/8/7K w - - 0 1")

    assert "a7a8n" in legal_moves(board)
    apply_move(board, "a7a8n")

    assert board.piece_at(chess.A8) == chess.Piece(chess.KNIGHT, chess.WHITE)
    assert board.piece_at(chess.A7) is None


def test_position_status_distinguishes_check_from_normal_play():
    board = chess.Board("4k3/8/8/8/8/8/8/R3K3 w - - 0 1")

    assert position_status(board) == "normal"
    apply_move(board, "Ra8+")

    assert position_status(board) == "check"
    assert legal_moves(board)


def test_position_status_detects_checkmate():
    board = chess.Board()
    for notation in ("f3", "e5", "g4", "Qh4#"):
        apply_move(board, notation)

    assert position_status(board) == "checkmate"
    assert not legal_moves(board)


def test_position_status_distinguishes_stalemate_from_checkmate():
    board = chess.Board("7k/5K2/6Q1/8/8/8/8/8 b - - 0 1")

    assert position_status(board) == "stalemate"
    assert not legal_moves(board)
