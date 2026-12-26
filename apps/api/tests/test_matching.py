from app.modules.matching.service import is_in_resume, Suggestion, ground, merge_wrapped
from app.modules.interviews.service import signals


def test_alias_matches():
    assert is_in_resume("PostgreSQL", "Used Postgres daily")


def test_java_is_not_javascript():
    assert not is_in_resume("Java", "Built apps in JavaScript")


def test_rejects_unknown_line():
    s = Suggestion(lineIds=[9], problem="", isWeak=True, rewrite="Built APIs", reason="", question="")
    assert ground(s, ["Built APIs"], []) is None


def test_rejects_invented_number():
    s = Suggestion(lineIds=[1], problem="", isWeak=True, rewrite="Built 20 APIs", reason="", question="")
    assert ground(s, ["Built APIs"], []) is None


def test_joins_wrapped_bullet():
    assert merge_wrapped(["Served 100 monthly", "active users."]) == ["Served 100 monthly active users."]


def test_counts_hedging():
    result = signals("I think maybe it works. I think so.")
    assert result.wordCount == 8
    assert len(result.hedgingPhrases) == 3