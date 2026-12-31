from scripts.site.run_gates import parse, run


def test_warning_lines_are_marked_and_comments_ignored():
    assert parse("# x\n\nnpm a\n~ npm b\n") == [("npm a", False), ("npm b", True)]


def test_a_real_failure_fails_and_a_warning_does_not(tmp_path):
    assert run([("true", False), ("false", True)], 2) == 0
    assert run([("true", False), ("false", False)], 2) == 1
    assert run([], 2) == 2


def test_interference_is_repeated_once_alone(tmp_path):
    flag = tmp_path / "second"
    assert run([(f"test -e {flag} || {{ touch {flag}; exit 1; }}", False)], 2) == 0
