#!/usr/bin/env python3
"""road/test_attack_3845_r2_a7c8cfa3_v1.py: independent adversarial witness for PR #3845 Round 2
(`a7c8cfa31afae6e918639c458e8dcb2516957fe7`, speculative 1x2 merge queue hardening).

Fictional data only (repository `o/r`, pull requests #6/#7, logins `the-maker`, `reviewer-bot`,
`approver-bot`, emails at `example.edu`); zero network, zero database, zero wall-clock sleeps;
standard library only (Python 3.12 and 3.14).

Witnesses a blocking behavioral defect (`road/decide.py:183-184, 632-637` + `.github/workflows/road.yml:65, 74-78`):
  Because `road.yml` now checks out the moving branch ref `refs/heads/main` (Step 1) and then runs
  `git fetch ... origin +refs/heads/main:refs/remotes/origin/main` (Step 2), any normal advance of
  `origin/main` (`M1 -> M2`) between Step 1 and Step 2 causes `HEAD != refs/remotes/origin/main`
  (`M1 != M2`) in `decide.py group`. `bind()` fails closed (rightly refusing to run `M1`'s programs
  against `M2`), but unconditionally emits `SAY["programs"]`:
    "Refused: the road's programs were read at <M1>, not at main's tip <M2>. The workflow is not
     what the road expects: report it on #435 with this run; do not enqueue again."
  This directly hits two supported merge-queue states:
    1. Speculative 1x2 steady-state: Position 1 (`P`) merges onto `main` (`M1 -> P`) while Position 2
       (`C`, `base_sha = P`) is between Step 1 checkout and Step 2 fetch. GitHub does not rebuild `C`
       because `C`'s `base_sha` already equals the new `main`; `road` fails and evicts PR #7, while
       falsely blaming the workflow and instructing "do not enqueue again".
    2. Position-1 regression from `main`: on `main` (which checked out fixed `merge_group.base_sha`),
       `origin/main` advancing between Step 1 and Step 2 hit `SAY["base"]` ("If main moved ... enqueue
       it again"), never `SAY["programs"]` ("do not enqueue again").
"""
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.isfile(os.path.join(HERE, "decide.py")) and HERE not in sys.path:
    sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402


def _harness(test):
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


def _checkout_step1_then_advance_main_then_step2_group(g, *, label, origin, m1, new_main, base_sha, cand_sha, head_sha):
    """Hold the exact race window open by construction:
    1. Run `road.yml` Step 1 checkout (`ref: refs/heads/main`) while `origin/main` is at `m1`.
    2. Advance `origin`'s `refs/heads/main` to `new_main` (if `new_main != m1`).
    3. Run `road.yml` Step 2 `git fetch ... +refs/heads/main:refs/remotes/origin/main "$CHANGE_SHA" "$BASE_SHA"`.
    4. Run `road.yml` Step 6 `python3 road/decide.py group ...` in that checkout.
    """
    tag = re.sub(r"[^A-Za-z0-9_]+", "_", label)
    here = os.path.join(g.dir, f"checkout_{tag}")
    T.git(g.dir, "init", "-q", here)
    T.git(here, "remote", "add", "origin", "file://" + origin)
    T.git(here, "config", "--unset-all", "remote.origin.fetch")
    T.git(here, "fetch", "-q", "--no-tags", "--filter=blob:none", "origin", "refs/heads/main")
    T.git(here, "checkout", "-q", "--detach", "FETCH_HEAD")
    # Advance origin/main mid-run (between Step 1 checkout and Step 2 fetch)
    if new_main != m1:
        T.git(origin, "update-ref", "refs/heads/main", new_main)
    # Exact Step 2 fetch command from .github/workflows/road.yml
    T.git(here, "fetch", "-q", "--no-tags", "--filter=blob:none", "origin",
          "+refs/heads/main:refs/remotes/origin/main", cand_sha, base_sha)
    pull_file = T.put(
        g.dir,
        f"pull_{tag}.json",
        json.dumps({
            "number": g.N,
            "state": "open",
            "draft": False,
            "base": {"ref": "main"},
            "head": {"sha": head_sha},
            "user": {"login": "the-maker"},
        }),
    )
    ref = f"refs/heads/gh-readonly-queue/main/pr-{g.N}-{base_sha}"
    out_file = T.put(g.dir, f"out_{tag}.txt")
    env = dict(T.own_env(), GITHUB_OUTPUT=out_file)
    done = subprocess.run(
        [sys.executable, os.path.join(here, "road", "decide.py"), "group",
         "--ref", ref, "--pull", pull_file, "--base", base_sha, "--head", cand_sha],
        cwd=here,
        capture_output=True,
        text=True,
        env=env,
    )
    return done, out_file


class TestMidRunMainAdvanceRefusalGuidance(unittest.TestCase):
    """When `origin/main` advances between `road.yml` Step 1 (`ref: refs/heads/main`) and Step 2
    (`git fetch origin +refs/heads/main:refs/remotes/origin/main`), `decide.py group` must fail closed
    AND tell the operator the truth: name `main` moving as a cause, instruct re-enqueuing if the entry
    does not reappear, and only tell the reader `do not enqueue again` conditioned on `main` not moving."""

    def test_mid_run_main_advance_names_main_moving_and_does_not_forbid_reenqueue(self):
        g = _harness(self)
        m1 = g.base
        head = g.pull(files={"packages/spine/pr7.py": "pr7 = 1\n"})
        cand_pos1 = g.squash(m1, head)

        # Position 1 speculative predecessor P (PR #6), and Position 2 candidate C (PR #7) built on P.
        pred = g.plumbed(m1, {"packages/spine/pr6.py": "pr6 = 1\n"}, "predecessor pr (#6)")
        g.group(m1, pred, n=6)
        cand_pos2 = g.squash(pred, head)
        g.group(pred, cand_pos2, n=g.N)
        g.group(m1, cand_pos1, n=g.N + 1)

        origin = os.path.join(g.dir, "origin.git")
        T.git(g.dir, "clone", "-q", "--mirror", g.work, origin)
        T.git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")

        # Negative control 1: when origin/main does NOT move mid-run, speculative pos-2 binds cleanly (exit 0).
        done_ok, out_ok = _checkout_step1_then_advance_main_then_step2_group(
            g, label="control_steady", origin=origin, m1=m1, new_main=m1,
            base_sha=pred, cand_sha=cand_pos2, head_sha=head,
        )
        self.assertEqual(done_ok.returncode, 0, done_ok.stdout + done_ok.stderr)
        with open(out_ok, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), f"head={head}\nauthor=the-maker\n")

        # Attack cases: origin/main advances mid-run (between Step 1 checkout and Step 2 fetch).
        cases = (
            ("pos2_predecessor_lands_on_main", pred, cand_pos2, pred),
            ("pos1_main_advances_mid_run", m1, cand_pos1, pred),
        )
        for label, base_sha, cand_sha, new_main in cases:
            with self.subTest(case=label):
                T.git(origin, "update-ref", "refs/heads/main", m1)
                done, out_file = _checkout_step1_then_advance_main_then_step2_group(
                    g, label=label, origin=origin, m1=m1, new_main=new_main,
                    base_sha=base_sha, cand_sha=cand_sha, head_sha=head,
                )
                said = done.stdout + done.stderr
                # Must still fail closed (never execute m1's road/ programs against new_main).
                self.assertEqual(done.returncode, 1, said)
                with open(out_file, encoding="utf-8") as fh:
                    self.assertEqual(fh.read(), "")
                # Must name main moving/advancing as a cause.
                self.assertRegex(
                    said,
                    r"(?i)\bmain\b[^\n.]*\b(mov|advanc|chang|updat)",
                    f"refusal for {label} fails to name main moving between checkout and fetch:\n{said}",
                )
                # Must mention enqueuing again as recovery when main moved.
                self.assertRegex(
                    said,
                    r"(?i)\benqueue\b[^\n.]*\bagain\b",
                    f"refusal for {label} gives no re-enqueue recovery when main moved:\n{said}",
                )
                # Must NEVER tell the reader "do not enqueue again" unconditionally.
                for line in said.splitlines():
                    for match in re.finditer(r"(?i)do not enqueue again", line):
                        self.assertRegex(
                            line[:match.start()],
                            r"(?i)main\s+did\s+not\s+(?:move|advance|change)|not\s+(?:been\s+)?(?:moved|advanced|changed)",
                            f"refusal for {label} unconditionally says 'do not enqueue again':\n{line}",
                        )

        # Negative control 2: when a misconfigured workflow checks out an unmerged speculative commit P
        # ahead of origin/main (M1), decide.py group MUST still fail closed and flag the workflow (#435).
        T.git(origin, "update-ref", "refs/heads/main", m1)
        bad_here = os.path.join(g.dir, "checkout_bad_workflow")
        T.git(g.dir, "init", "-q", bad_here)
        T.git(bad_here, "remote", "add", "origin", "file://" + origin)
        T.git(bad_here, "config", "--unset-all", "remote.origin.fetch")
        T.git(bad_here, "fetch", "-q", "--no-tags", "--filter=blob:none", "origin",
              "+refs/heads/main:refs/remotes/origin/main", cand_pos2, pred)
        T.git(bad_here, "checkout", "-q", "--detach", pred)  # wrong checkout: speculative P != origin/main
        pull_bad = T.put(
            g.dir,
            "pull_bad_workflow.json",
            json.dumps({
                "number": g.N,
                "state": "open",
                "draft": False,
                "base": {"ref": "main"},
                "head": {"sha": head},
                "user": {"login": "the-maker"},
            }),
        )
        done_bad = subprocess.run(
            [sys.executable, os.path.join(bad_here, "road", "decide.py"), "group",
             "--ref", f"refs/heads/gh-readonly-queue/main/pr-{g.N}-{pred}",
             "--pull", pull_bad, "--base", pred, "--head", cand_pos2],
            cwd=bad_here,
            capture_output=True,
            text=True,
            env=T.own_env(),
        )
        self.assertEqual(done_bad.returncode, 1, done_bad.stdout + done_bad.stderr)
        self.assertIn("workflow", done_bad.stdout.lower())
        self.assertIn("#435", done_bad.stdout)


if __name__ == "__main__":
    unittest.main()
