from src.services.clean import clean_transcript_file
from src.utils import clean_json_response, sample_text


def clean(tmp_path, text):
    raw = tmp_path / "raw.txt"
    raw.write_text(text, encoding="utf-8")
    return clean_transcript_file("test", raw).read_text(encoding="utf-8")


def test_removes_sponsors_links_and_fillers(tmp_path):
    text = "Tests save time. This show is sponsored by Acme. Um. Visit www.example.com today. Start small."
    assert clean(tmp_path, text) == "Tests save time. Start small."


def test_keeps_a_normal_transcript(tmp_path):
    text = "Good tests are fast. They are also easy to read!"
    assert clean(tmp_path, text) == text


def test_reads_json_wrapped_in_markdown():
    assert clean_json_response('```json\n["Testing", " APIs "]\n```') == ["Testing", "APIs"]


def test_ignores_answers_that_are_not_a_json_list():
    assert clean_json_response("Here are the topics: testing") == []
    assert clean_json_response('{"topic": "testing"}') == []


def test_short_text_is_not_changed():
    assert sample_text("short", max_chars=100) == "short"


def test_long_text_keeps_the_start_and_the_end():
    sample = sample_text("START" + "x" * 50_000 + "END", max_chars=600)
    assert sample.startswith("START")
    assert sample.endswith("END")
    assert len(sample) < 700
