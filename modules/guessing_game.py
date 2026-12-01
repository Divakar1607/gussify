"""Number Guessing Game business logic for GUESSIFY."""

from dataclasses import dataclass, field
import random
from typing import Optional


DIFFICULTY_RANGES: dict[str, tuple[int, int]] = {
    "Easy": (1, 50),
    "Medium": (1, 100),
    "Hard": (1, 500),
}

MAX_ATTEMPTS = 10
INITIAL_SCORE = 100
PENALTY_PER_WRONG_GUESS = 10


@dataclass
class GuessResult:
    """Result of a single guess attempt."""

    status: str  # "low", "high", "won", "lost", "invalid", "finished"
    message: str
    attempts: int
    max_attempts: int
    score: int
    is_game_over: bool
    secret_number: Optional[int] = None


@dataclass
class NumberGuessingGame:
    """Manages state and rules for a single Number Guessing Game session."""

    difficulty: str = "Medium"
    max_attempts: int = MAX_ATTEMPTS
    secret_number: int = field(init=False)
    attempts: int = field(default=0, init=False)
    score: int = field(default=INITIAL_SCORE, init=False)
    is_over: bool = field(default=False, init=False)
    won: bool = field(default=False, init=False)
    min_num: int = field(init=False)
    max_num: int = field(init=False)

    def __post_init__(self) -> None:
        self.reset(self.difficulty)

    def reset(self, difficulty: Optional[str] = None) -> None:
        """Reset the game state with an optional new difficulty."""
        if difficulty is not None:
            normalized = difficulty.strip().title()
            if normalized not in DIFFICULTY_RANGES:
                raise ValueError(
                    f"Invalid difficulty '{difficulty}'. Choose from: {', '.join(DIFFICULTY_RANGES)}"
                )
            self.difficulty = normalized

        self.min_num, self.max_num = DIFFICULTY_RANGES[self.difficulty]
        self.secret_number = random.randint(self.min_num, self.max_num)
        self.attempts = 0
        self.score = INITIAL_SCORE
        self.is_over = False
        self.won = False

    def make_guess(self, raw_input: str | int) -> GuessResult:
        """Process a player's guess and return a structured GuessResult."""
        if self.is_over:
            return GuessResult(
                status="finished",
                message="Game is already over. Click RESTART to play again.",
                attempts=self.attempts,
                max_attempts=self.max_attempts,
                score=self.score,
                is_game_over=True,
                secret_number=self.secret_number,
            )

        if isinstance(raw_input, str):
            cleaned = raw_input.strip()
            if not cleaned:
                return GuessResult(
                    status="invalid",
                    message="Please enter a number before guessing.",
                    attempts=self.attempts,
                    max_attempts=self.max_attempts,
                    score=self.score,
                    is_game_over=False,
                )
            try:
                guess = int(cleaned)
            except ValueError:
                return GuessResult(
                    status="invalid",
                    message="Invalid input! Please enter a valid whole number.",
                    attempts=self.attempts,
                    max_attempts=self.max_attempts,
                    score=self.score,
                    is_game_over=False,
                )
        elif isinstance(raw_input, int) and not isinstance(raw_input, bool):
            guess = raw_input
        else:
            return GuessResult(
                status="invalid",
                message="Invalid input! Please enter a valid whole number.",
                attempts=self.attempts,
                max_attempts=self.max_attempts,
                score=self.score,
                is_game_over=False,
            )

        if guess < self.min_num or guess > self.max_num:
            return GuessResult(
                status="invalid",
                message=f"Out of range! Enter a number between {self.min_num} and {self.max_num}.",
                attempts=self.attempts,
                max_attempts=self.max_attempts,
                score=self.score,
                is_game_over=False,
            )

        self.attempts += 1

        if guess == self.secret_number:
            self.is_over = True
            self.won = True
            return GuessResult(
                status="won",
                message=f"CONGRATULATIONS! YOU WON! The number was {self.secret_number}.",
                attempts=self.attempts,
                max_attempts=self.max_attempts,
                score=self.score,
                is_game_over=True,
                secret_number=self.secret_number,
            )

        # Deduct points for incorrect guess, floor at 0
        self.score = max(0, self.score - PENALTY_PER_WRONG_GUESS)

        if self.attempts >= self.max_attempts:
            self.is_over = True
            self.won = False
            return GuessResult(
                status="lost",
                message=f"GAME OVER! You reached {self.max_attempts} attempts. The number was {self.secret_number}.",
                attempts=self.attempts,
                max_attempts=self.max_attempts,
                score=self.score,
                is_game_over=True,
                secret_number=self.secret_number,
            )

        if guess < self.secret_number:
            return GuessResult(
                status="low",
                message="TOO LOW! Try a higher number.",
                attempts=self.attempts,
                max_attempts=self.max_attempts,
                score=self.score,
                is_game_over=False,
            )

        return GuessResult(
            status="high",
            message="TOO HIGH! Try a lower number.",
            attempts=self.attempts,
            max_attempts=self.max_attempts,
            score=self.score,
            is_game_over=False,
        )
