"""Unit tests for the Number Guessing Game module."""

import pytest

from modules.guessing_game import DIFFICULTY_RANGES, NumberGuessingGame


def test_difficulty_ranges_and_random_generation():
    for diff, (low, high) in DIFFICULTY_RANGES.items():
        game = NumberGuessingGame(difficulty=diff)
        assert game.min_num == low
        assert game.max_num == high
        assert low <= game.secret_number <= high


def test_correct_guess_wins_and_preserves_score():
    game = NumberGuessingGame(difficulty="Medium")
    game.secret_number = 42

    res = game.make_guess("42")
    assert res.status == "won"
    assert res.is_game_over is True
    assert res.attempts == 1
    assert res.score == 100


def test_incorrect_guesses_and_score_deduction():
    game = NumberGuessingGame(difficulty="Medium")
    game.secret_number = 50

    r1 = game.make_guess("25")
    assert r1.status == "low"
    assert r1.attempts == 1
    assert r1.score == 90

    r2 = game.make_guess("75")
    assert r2.status == "high"
    assert r2.attempts == 2
    assert r2.score == 80


def test_invalid_inputs_do_not_consume_attempts():
    game = NumberGuessingGame(difficulty="Easy")
    for bad in ["", "   ", "abc", "0", "51"]:
        res = game.make_guess(bad)
        assert res.status == "invalid"
        assert res.attempts == 0
        assert res.score == 100


def test_max_attempts_loss_and_no_extra_guesses():
    game = NumberGuessingGame(difficulty="Medium")
    game.secret_number = 99

    for i in range(10):
        res = game.make_guess("1")
        if i < 9:
            assert res.status == "low"
            assert not res.is_game_over
        else:
            assert res.status == "lost"
            assert res.is_game_over
            assert res.score == 0
            assert res.secret_number == 99

    after = game.make_guess("99")
    assert after.status == "finished"
    assert after.attempts == 10
