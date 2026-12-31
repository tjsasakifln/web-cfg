from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pytest
from git_history import History

SCRIPT = Path(__file__).resolve().parents[1] / "promotion_order.py"


@pytest.fixture
def history(tmp_path: Path) -> History:
    return History(tmp_path)


def decide(history: History, candidate: str, live: str, main: str) -> subprocess.CompletedProcess[str]:
    history.set_main(main)
    checkout = history.checkout(candidate, f"runner-{len(list(history.directory.iterdir()))}")
    command = [sys.executable, str(SCRIPT), "--candidate", candidate, "--live", live,
               "--repository", str(checkout)]
    first = subprocess.run(command, capture_output=True, text=True)
    # The workflow asks three times from the same checkout.
    second = subprocess.run(command, capture_output=True, text=True)
    assert (first.returncode, first.stdout, first.stderr) == (second.returncode, second.stdout, second.stderr)
    return first


def allowed(result: subprocess.CompletedProcess[str]) -> None:
    assert result.returncode == 0, result.stderr
    assert "NETCUP_PROMOTE_ORDER_OK" in result.stdout


def blocked(result: subprocess.CompletedProcess[str], reason: str) -> None:
    assert result.returncode == 1, result.stdout
    assert "NETCUP_PROMOTE_BLOCKED" in result.stderr and reason in result.stderr


def test_a_merge_during_qualification_does_not_discard_the_release(history: History) -> None:
    live, candidate, newer = (history.commit(name) for name in ("live", "candidate", "newer"))
    allowed(decide(history, candidate, live, candidate))
    allowed(decide(history, candidate, live, newer))
    # An idempotent retry of the release that is already live.
    allowed(decide(history, candidate, candidate, newer))


def test_a_release_merged_from_a_branch_is_followed_through_merge_commits(history: History) -> None:
    live = history.commit("live")
    branch = history.commit("branch work", parents=(live,))
    candidate = history.commit("merge branch", parents=(live, branch))
    other = history.commit("other work", parents=(live,))
    newer = history.commit("merge other", parents=(candidate, other))
    allowed(decide(history, candidate, live, newer))


def test_production_never_moves_back_to_an_older_release(history: History) -> None:
    older, live, tip = (history.commit(name) for name in ("older", "live", "tip"))
    blocked(decide(history, older, live, tip), "does not descend from the live release")


def test_a_release_outside_main_is_refused(history: History) -> None:
    live = history.commit("live")
    diverged = history.commit("rewritten away", parents=(live,))
    tip = history.commit("main", parents=(live,))
    blocked(decide(history, diverged, live, tip), "is not in the history of main")


def test_the_tip_recovers_production_from_a_release_outside_main(history: History) -> None:
    base = history.commit("base")
    emergency = history.commit("emergency", parents=(base,))
    candidate = history.commit("candidate", parents=(base,))
    tip = history.commit("tip", parents=(candidate,))
    allowed(decide(history, tip, emergency, tip))
    # Anything but the tip has to prove that it moves production forward.
    blocked(decide(history, candidate, emergency, tip), "does not descend from the live release")


def test_a_change_already_reverted_on_main_is_not_published(history: History) -> None:
    live, change, candidate = (history.commit(name) for name in ("live", "change", "candidate"))
    revert = history.commit('Revert "change"', f"This reverts commit {change}, reversing\nchanges made to {live}.")
    newer = history.commit("newer")
    blocked(decide(history, candidate, live, newer), revert)
    # The release that carries the revert is publishable.
    allowed(decide(history, revert, live, newer))


def test_a_revert_that_names_nothing_is_treated_as_a_withdrawal(history: History) -> None:
    live, candidate = history.commit("live"), history.commit("candidate")
    revert = history.commit('Revert "something" (#12)', "Reverts fixture/example#11")
    blocked(decide(history, candidate, live, revert), revert)


def test_a_revert_of_something_already_live_does_not_hold_the_release(history: History) -> None:
    old, live, candidate = (history.commit(name) for name in ("old", "live", "candidate"))
    tip = history.commit('Revert "old"', f"This reverts commit {old}.")
    allowed(decide(history, candidate, live, tip))


def test_unknown_identities_and_an_unreachable_main_stop_the_promotion(history: History) -> None:
    live, candidate, tip = (history.commit(name) for name in ("live", "candidate", "tip"))
    blocked(decide(history, candidate, "main", tip), "not a full commit SHA")
    blocked(decide(history, candidate, "f" * 40, tip), "does not descend from the live release")
    checkout = history.checkout(candidate, "offline")
    history.origin.rename(history.directory / "gone.git")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--candidate", candidate, "--live", live, "--repository", str(checkout)],
        capture_output=True, text=True,
    )
    blocked(result, "git fetch failed")


def test_a_passing_network_failure_does_not_withdraw_the_release(history: History) -> None:
    live, candidate, tip = (history.commit(name) for name in ("live", "candidate", "tip"))
    history.set_main(tip)
    checkout = history.checkout(candidate, "flaky")
    away = history.directory / "away.git"
    history.origin.rename(away)
    process = subprocess.Popen(
        [sys.executable, str(SCRIPT), "--candidate", candidate, "--live", live, "--repository", str(checkout)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    time.sleep(1)
    assert process.poll() is None, "the first failure must be retried"
    away.rename(history.origin)
    stdout, stderr = process.communicate(timeout=60)
    assert process.returncode == 0, stderr
    assert "NETCUP_PROMOTE_ORDER_OK" in stdout


def test_a_leftover_in_the_temporary_folder_does_not_stop_the_release(history: History, monkeypatch) -> None:
    """31/12/2026: git was still writing to the folder while it was being removed."""
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import promotion_order

    live, candidate = (history.commit(name) for name in ("live", "candidate"))
    history.set_main(candidate)
    checkout = history.checkout(candidate, "leftover")

    def busy(*args, **kwargs):
        raise OSError(39, "Directory not empty")

    with monkeypatch.context() as patch:
        patch.setattr("os.rmdir", busy)
        assert promotion_order.check_order(checkout, candidate, live) == "candidate is the tip of main"
