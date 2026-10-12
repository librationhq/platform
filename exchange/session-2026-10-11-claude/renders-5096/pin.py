"""Maker 5096 — pin every render page to its branch's bytes.

Per page: (1) each expected sentence is in the page's rendered text AND in the
branch's Holds.tsx (string concatenations joined, `\\'` unescaped, whitespace
collapsed — so a sentence split across `+` or JSX lines still matches);
(2) each sentence of the other states is absent; (3) "DRAFT, not locked"
appears exactly once; (4) each inlined sheet is byte-identical to the branch's
file; (5) the page loads nothing external. Read-only: `git show` only.
Run: python3 -I pin.py   (exit 0 = every page OK)
"""
import html.parser
import pathlib
import re
import subprocess
import sys

H = '/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211'
TIP = {'em1': 'a947eb41512b0e1892e9c627da6f20132fcda539',
       'term1': 'a9e3f53636f3c0815b9ae0a668d24699b189927f'}
PAGES = pathlib.Path(__file__).resolve().parent / 'pages'
CAP = pathlib.Path(__file__).resolve().parent / 'capture'


def show(sha, rel):
    return subprocess.run(['git', '-C', H, 'show', f'{sha}:{rel}'],
                          check=True, capture_output=True, text=True).stdout


def norm_source(src):
    src = re.sub(r"'\s*\+\s*'", '', src)        # 'a ' + 'b' -> 'a b'
    return re.sub(r'\s+', ' ', src.replace("\\'", "'"))


MARK = 'DRAFT, not locked'
# (rendered text, [fragments that must be in the normalized source])
W1 = ("This person reported by text. This panel shows no number for them, and "
      "nothing on this console can call or text them. If you try to reach them "
      "by your campus's own means, record here what you tried and what "
      "happened. Then the handoff can be confirmed.")
W2 = ("A named human recorded an attempt to reach this person. A named human "
      "confirms the person reached the emergency channel — or records another "
      "attempt.")
W3 = ("What was tried, by what means, and what happened — in your words. Not "
      "their number or name.")
W4 = 'Hold to record your attempt'
W6 = 'Your attempt is sealed in your name.'
W7 = ("your record of what was tried — never a claim that anyone was reached. "
      "The emergency hold stays until a named human confirms the handoff")
SMALL_SRC = '`${small} by ${seat.display_name} · reason required · sealed`'
UNSIGNED_SRC = 'Asking is free; acting signs your name. Sign in to {act}.'
E = lambda t: (t, [t])                                     # noqa: E731
W5 = ('recorded by Dean Rivera · reason required · sealed',
      ['small="recorded"', SMALL_SRC])
W8 = ('Asking is free; acting signs your name. Sign in to record a contact '
      'attempt.', [UNSIGNED_SRC, 'act="record a contact attempt"'])
OVERLAY_CHROME = [E('emergency hold · blocks every terminal'),
                  E('emergency overlay · the hold is live'),
                  E('The hold is the weight.')]
CONFIRM = [E('How you know the person was handed off, in your words'),
           E('Hold to confirm the handoff'),
           ('confirmed by Dean Rivera · reason required · sealed',
            ['small="confirmed"', SMALL_SRC]),
           E('The emergency hold releases.'),
           E('your acknowledgment that the person reached the channel — never '
             'a claim that anyone answered them')]
L_CONF = 'A harm correction on this card waits for its confession.'
L_REACH = 'A harm correction on this card waits for a person to be reached.'
L_NEUT = 'A harm correction on this card is not yet made right.'
CALM, REFUSED = 'Nothing holds this card open', 'could not be read'

SPEC = {  # page: (branch, must show, must not show)
    'em1-engaged-with-seat': ('em1', [E(W1), E(W3), E(W4), W5, E(W6), E(W7)]
        + OVERLAY_CHROME,
        [W2, 'Hold to confirm the handoff', 'Sign in to',
         'member surface records the attempt', 'the deflection', CALM]),
    'em1-engaged-no-seat': ('em1', [E(W1), W8] + OVERLAY_CHROME[:2],
        [W2, W3, W4, 'Hold to confirm the handoff',
         'Sign in to confirm this handoff', 'member surface', CALM]),
    'em1-contact-attempted-with-seat': ('em1', [E(W2), E(W3), E(W4), W5, E(W6),
        E(W7)] + OVERLAY_CHROME + CONFIRM,
        [W1, 'the deflection was rendered', 'Sign in to', CALM]),
    'term1-confession': ('term1', [E(L_CONF)], [L_REACH, L_NEUT, CALM, REFUSED]),
    'term1-reach': ('term1', [E(L_REACH)], [L_CONF, L_NEUT, CALM, REFUSED]),
    'term1-neutral': ('term1', [E(L_NEUT)], [L_CONF, L_REACH, CALM, REFUSED]),
    'term1-all-three': ('term1', [E(L_CONF), E(L_REACH), E(L_NEUT)],
        [CALM, REFUSED]),
}
SHEETS = ['web/src/tokens.css', 'web/src/console/console-tokens.css',
          'web/src/console/console-shell.css']


class Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.body, self.parts = False, []

    def handle_starttag(self, tag, attrs):
        self.body |= tag == 'body'

    def handle_data(self, data):
        if self.body:
            self.parts.append(data)


def check(page):
    branch, want, never = SPEC[page]
    raw = (PAGES / f'{page}.html').read_text()
    p = Text()
    p.feed(raw)
    text = re.sub(r'\s+', ' ', ''.join(p.parts))
    src = norm_source(show(TIP[branch], 'web/src/console/Holds.tsx'))
    bad = []
    for rendered, frags in want:
        if rendered not in text:
            bad.append(f'not on page: {rendered!r}')
        bad += [f'not in source: {f!r}' for f in frags if f not in src]
    bad += [f'should be absent: {n!r}' for n in never if n in text]
    if text.count(MARK) != 1:
        bad.append(f'mark count {text.count(MARK)} != 1')
    if MARK not in src:
        bad.append('mark not in source')
    for sheet in SHEETS:
        m = re.search(rf'<style data-sheet="{re.escape(sheet)}">\n(.*?)</style>',
                      raw, re.S)
        if not m or m.group(1) != show(TIP[branch], sheet):
            bad.append(f'sheet differs from branch: {sheet}')
    cap = (CAP / f'{page}.section.html').read_text()
    if cap not in raw:
        bad.append('captured section not in page')
    for ext in ('http://', 'https://', ' src=', ' href=', 'url(', '@import'):
        if ext in raw:
            bad.append(f'external reference: {ext!r}')
    print(f'{"OK  " if not bad else "FAIL"} {page}.html  ({branch} @ '
          f'{TIP[branch][:9]}; {len(want)} shown, {len(never)} absent, '
          f'mark x{text.count(MARK)}, 3 sheets)')
    for b in bad:
        print('     ' + b)
    return not bad


if __name__ == '__main__':
    sys.exit(0 if all([check(p) for p in SPEC]) else 1)
