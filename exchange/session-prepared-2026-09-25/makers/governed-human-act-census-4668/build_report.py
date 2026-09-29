# Assembles REPORT.md from the captured run files, so every pasted block is
# copied from its source rather than retyped (THE_HANDOFF §3.18).
import pathlib

S = pathlib.Path(__file__).resolve().parent


def read(name):
    return (S / name).read_text(encoding="utf-8")


def block(name, start=None, end=None):
    lines = read(name).splitlines()
    return "\n".join(lines[start:end])


red = read("red.txt").splitlines()
red_blocks = "\n".join(red[20:])  # from the first "=====" to the summary
mid = read("mid-no-setup-change.txt").splitlines()
mid_first = "\n".join(mid[21:39])
sigma_a = read("sigma_a_final.txt").splitlines()
sigma_b = read("sigma_b_final.txt")

parts = [read("report_head.md"),
         "## 3 · Red — the whole module on the untouched worktree (f5c4a84d)\n\n"
         "Command: `env -C \"<WT>\" SPINE_TEST_WORKER=4668 python3 -B -m "
         "unittest -v packages.spine.tests.test_human_act_actor` → exit 1. "
         "Both failure blocks and the summary, verbatim "
         "(`scratchpad/4668/red.txt`):\n\n```\n" + red_blocks + "\n```\n",
         read("report_mid.md"),
         "```\n" + mid_first + "\n```\n\nand its summary line: `" +
         [l for l in mid if l.startswith("Ran ")][0] + "` / `" +
         [l for l in mid if l.startswith("FAILED")][0] + "`.\n",
         "\n## 6 · The hunks (the commit's whole diff, "
         "`git diff f5c4a84d 2373b9a6`)\n\n```diff\n" + read("hunks.diff") +
         "```\n",
         read("report_runs.md"),
         "### σ(a) output, verbatim excerpt (`sigma_a_final.txt`)\n\n```\n" +
         "\n".join(sigma_a[0:5] + ["…"] + sigma_a[23:24] + ["…"] +
                   sigma_a[41:42] + ["…"] + sigma_a[44:65]) + "\n```\n",
         "\n### σ(b) output, verbatim (`sigma_b_final.txt`)\n\n```\n" +
         sigma_b + "```\n",
         read("report_tail.md")]
(S / "REPORT.md").write_text("\n".join(parts), encoding="utf-8")
print("REPORT.md written:", len((S / "REPORT.md").read_text().splitlines()),
      "lines")
