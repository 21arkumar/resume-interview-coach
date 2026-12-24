from app.modules.matching.service import is_in_resume


def test_alias_matches():
    assert is_in_resume("PostgreSQL", "Used Postgres daily")


def test_java_is_not_javascript():
    assert not is_in_resume("Java", "Built apps in JavaScript")