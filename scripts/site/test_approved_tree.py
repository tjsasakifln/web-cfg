import pytest

from scripts.site.approved_tree import approved

SHA, HEAD = "a" * 40, "b" * 40


def world(tree="t", head_tree="t", conclusion="success", app="github-actions", merge=SHA, names=("site-ci", "pSEO quality gates")):
    def fetch(path):
        if path.endswith("/pulls"):
            return [{"number": 1, "merged_at": "x", "merge_commit_sha": merge, "base": {"ref": "main"}, "head": {"sha": HEAD}}]
        if "check-runs" in path:
            return {"check_runs": [{"name": n, "conclusion": conclusion, "app": {"slug": app}} for n in names]}
        return {"commit": {"tree": {"sha": tree if path.endswith(SHA) else head_tree}}}
    return fetch


def test_same_tree_with_green_checks_is_approved():
    assert approved("o/r", SHA, world())[0] is True


@pytest.mark.parametrize("change", [
    {"head_tree": "other"}, {"conclusion": "failure"}, {"conclusion": None},
    {"app": "someone-else"}, {"merge": "c" * 40}, {"names": ("site-ci",)},
])
def test_any_doubt_runs_the_full_suite(change):
    assert approved("o/r", SHA, world(**change))[0] is False
