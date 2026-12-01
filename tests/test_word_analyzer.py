"""Unit tests for the Word Analyzer module."""

from pathlib import Path
import pytest

from modules.word_analyzer import analyze_file, analyze_text, export_report


def test_word_and_character_counts_with_punctuation():
    text = "Python, python! Coding is fun.\nCoding in Python."
    res = analyze_text(text)

    assert res.total_words == 8
    assert res.unique_words == 5
    assert res.total_lines == 2
    assert res.total_characters == len(text)
    assert res.characters_no_spaces == len(text.replace(" ", "").replace("\n", ""))
    assert res.word_frequencies[0][0] == "python"
    assert res.word_frequencies[0][1] == 3


def test_empty_file_raises_value_error(tmp_path: Path):
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("   \n  ", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        analyze_file(empty_file)


def test_missing_file_raises_file_not_found(tmp_path: Path):
    missing = tmp_path / "does_not_exist.txt"
    with pytest.raises(FileNotFoundError):
        analyze_file(missing)


def test_invalid_extension_raises_value_error(tmp_path: Path):
    bad_ext = tmp_path / "data.csv"
    bad_ext.write_text("hello world", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported file type"):
        analyze_file(bad_ext)


def test_export_report_txt_and_csv(tmp_path: Path):
    res = analyze_text("hello world hello", source_name="test.txt")
    txt_out = export_report(res, tmp_path / "report.txt")
    csv_out = export_report(res, tmp_path / "report.csv")

    assert txt_out.exists()
    assert "hello" in txt_out.read_text(encoding="utf-8")
    assert csv_out.exists()
    assert "hello,2" in csv_out.read_text(encoding="utf-8")
