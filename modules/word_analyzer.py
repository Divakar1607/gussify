"""Text File Word Analyzer business logic for GUESSIFY."""

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import csv
import re
from typing import Optional


@dataclass
class WordAnalysisResult:
    """Structured results from analyzing a text."""

    total_words: int
    total_characters: int
    characters_no_spaces: int
    total_lines: int
    unique_words: int
    word_frequencies: list[tuple[str, int, float]]  # (word, count, percentage)
    top_10: list[tuple[str, int, float]]
    source_name: str = "Pasted Text"


def extract_words(text: str) -> list[str]:
    """Extract lowercase words from text, stripping punctuation."""
    if not text:
        return []
    # Match alphanumeric word tokens (supports apostrophes inside words like don't)
    tokens = re.findall(r"[a-zA-Z0-9]+(?:'[a-zA-Z0-9]+)?", text.lower())
    return [token for token in tokens if token]


def analyze_text(text: str, source_name: str = "Pasted Text") -> WordAnalysisResult:
    """Analyze raw text and return word counts, character counts, and frequencies."""
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    total_characters = len(text)
    characters_no_spaces = len(re.sub(r"\s+", "", text))
    total_lines = len(text.splitlines()) if text else 0

    words = extract_words(text)
    total_words = len(words)
    counts = Counter(words)
    unique_words = len(counts)

    word_frequencies: list[tuple[str, int, float]] = []
    for word, count in counts.most_common():
        percentage = round((count / total_words) * 100, 2) if total_words > 0 else 0.0
        word_frequencies.append((word, count, percentage))

    return WordAnalysisResult(
        total_words=total_words,
        total_characters=total_characters,
        characters_no_spaces=characters_no_spaces,
        total_lines=total_lines,
        unique_words=unique_words,
        word_frequencies=word_frequencies,
        top_10=word_frequencies[:10],
        source_name=source_name,
    )


def read_text_file(file_path: str | Path) -> str:
    """Read and validate a .txt file, raising clear errors for invalid inputs."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")
    if path.suffix.lower() != ".txt":
        raise ValueError(f"Unsupported file type '{path.suffix}'. Please select a .txt file.")

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        content = path.read_text(encoding="latin-1")
    except OSError as exc:
        raise OSError(f"Unable to read file '{path.name}': {exc}") from exc

    if not content.strip():
        raise ValueError(f"The file '{path.name}' is empty.")

    return content


def analyze_file(file_path: str | Path) -> WordAnalysisResult:
    """Read a .txt file and return its WordAnalysisResult."""
    path = Path(file_path)
    content = read_text_file(path)
    return analyze_text(content, source_name=path.name)


def export_report(
    result: WordAnalysisResult,
    output_path: str | Path,
    file_format: Optional[str] = None,
) -> Path:
    """Export a WordAnalysisResult to a .txt or .csv file."""
    path = Path(output_path)
    fmt = (file_format or path.suffix.lstrip(".")).lower()

    if fmt == "csv":
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Source", result.source_name])
            writer.writerow(["Total Words", result.total_words])
            writer.writerow(["Total Characters", result.total_characters])
            writer.writerow(["Characters (No Spaces)", result.characters_no_spaces])
            writer.writerow(["Total Lines", result.total_lines])
            writer.writerow(["Unique Words", result.unique_words])
            writer.writerow([])
            writer.writerow(["Word", "Frequency", "Percentage (%)"])
            for word, count, pct in result.word_frequencies:
                writer.writerow([word, count, f"{pct:.2f}%"])
    elif fmt == "txt":
        lines = [
            "==================================================",
            "         GUESSIFY - WORD ANALYSIS REPORT",
            "==================================================",
            f"Source                 : {result.source_name}",
            f"Total Words            : {result.total_words}",
            f"Total Characters       : {result.total_characters}",
            f"Characters (No Spaces) : {result.characters_no_spaces}",
            f"Total Lines            : {result.total_lines}",
            f"Unique Words           : {result.unique_words}",
            "",
            "TOP WORDS FREQUENCY",
            "--------------------------------------------------",
            f"{'WORD':<22} {'FREQ':<10} {'PERCENTAGE'}",
            "--------------------------------------------------",
        ]
        for word, count, pct in result.word_frequencies:
            lines.append(f"{word:<22} {count:<10} {pct:.2f}%")
        path.write_text("\n".join(lines), encoding="utf-8")
    else:
        raise ValueError(f"Unsupported export format '{fmt}'. Use 'txt' or 'csv'.")

    return path
