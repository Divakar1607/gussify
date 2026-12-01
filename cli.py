"""Terminal-based CLI version of GUESSIFY."""

from modules.guessing_game import NumberGuessingGame
from modules.history_manager import HistoryManager
from modules.word_analyzer import analyze_file


def print_banner() -> None:
    """Display the GUESSIFY terminal banner."""
    print("\n====================================")
    print("              GUESSIFY")
    print("     GUESS SMART. COUNT SMARTER.")
    print("====================================")


def run_guessing_game(history: HistoryManager) -> None:
    """Run an interactive terminal Number Guessing Game."""
    print("\n--- NUMBER GUESSING GAME ---")
    print("Select Difficulty: 1. Easy (1-50)  2. Medium (1-100)  3. Hard (1-500)")
    diff_choice = input("Difficulty [default 2]: ").strip() or "2"
    diff_map = {"1": "Easy", "2": "Medium", "3": "Hard"}
    difficulty = diff_map.get(diff_choice, "Medium")

    game = NumberGuessingGame(difficulty=difficulty)
    print(f"\nI picked a number between {game.min_num} and {game.max_num}.")
    print(f"You have {game.max_attempts} attempts. Starting score: {game.score}\n")

    while not game.is_over:
        raw = input(f"Attempt {game.attempts + 1}/{game.max_attempts} - Enter your guess: ")
        result = game.make_guess(raw)
        print(f"-> {result.message}")
        if not result.is_game_over and result.status != "invalid":
            print(f"   Attempts: {result.attempts} | Current Score: {result.score}\n")

    print(f"\nFinal Result -> Attempts: {game.attempts} | Score: {game.score}")
    history.add_game(
        difficulty=game.difficulty,
        attempts=game.attempts,
        score=game.score,
        won=game.won,
    )


def run_word_counter(history: HistoryManager) -> None:
    """Run the terminal Word Counter on a user-provided .txt file."""
    print("\n--- WORD COUNTER ---")
    file_path = input("Enter path to a .txt file (e.g. sample_files/sample.txt): ").strip()
    if not file_path:
        print("Error: File path cannot be empty.")
        return

    try:
        result = analyze_file(file_path)
    except Exception as exc:
        print(f"Error: {exc}")
        return

    history.record_analysis(result.source_name, result.total_words)

    print(f"\nAnalysis for: {result.source_name}")
    print("-" * 40)
    print(f"Total Words            : {result.total_words}")
    print(f"Total Characters       : {result.total_characters}")
    print(f"Characters (No Spaces) : {result.characters_no_spaces}")
    print(f"Total Lines            : {result.total_lines}")
    print(f"Unique Words           : {result.unique_words}")
    print("\nTop 10 Most Frequent Words:")
    print(f"{'WORD':<20} {'FREQ':<8} {'PERCENTAGE'}")
    print("-" * 40)
    for word, count, pct in result.top_10:
        print(f"{word:<20} {count:<8} {pct:.2f}%")


def main() -> None:
    """Main terminal menu loop."""
    history = HistoryManager()
    while True:
        print_banner()
        print("1. Number Guessing Game")
        print("2. Word Counter")
        print("3. Exit\n")

        try:
            choice = input("Enter your choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nThank you for using GUESSIFY. Goodbye!")
            break

        if choice == "1":
            run_guessing_game(history)
        elif choice == "2":
            run_word_counter(history)
        elif choice == "3":
            print("\nThank you for using GUESSIFY – Guess Smart. Count Smarter. Goodbye!")
            break
        else:
            print("\nInvalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
