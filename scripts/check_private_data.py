"""Refuse a commit or push that would publish private data (DECISIONS 2026-12-21).

For a public code repo whose private data sits in a separate private repo, cloned
at a gitignored folder. Off unless the project has `private-data-check.json`:

    {"private_dir": "data/raw/private", "private_repo": "owner/name-data"}

Run by the hooks through `.githooks/private-data`:

    --staged            the staged files (pre-commit)
    --message FILE      a commit message (commit-msg)
    --push REMOTE       everything a push would send; ref lines on stdin (pre-push)
    --tracked           the files in HEAD (CI, which has no private clone)
    --history           every object on every ref; run once when switching it on

Three layers, compared with the private clone at run time:

    file     a path under private_dir, or a file identical to a private one
    name     a line of `leak_terms.txt` in the private clone (`#` starts a comment).
             Whole words, any case, any mix of spaces, `-` and `_` between them; a
             term of 3 characters or fewer matches its exact case (TD, not <td>).
             Account numbers written with dashes belong here too.
    amount   a number in a private text file with 5+ digits, or 4+ including cents.
             Also caught without its trailing zeros (8642 for 8,642.00, 97.5 for
             97.50), unless that leaves a round number, a year or under 3 digits

`leak_allow.txt` in the private clone clears a false alarm: `<value>  # <reason>`,
where the value is one amount, a term, or a private file's path in the clone.

It prints path, line and layer, NEVER a private value, the line it is on or the
file it came from, and withholds a path that matches. Whole files are checked, not
only the changed lines. Not caught: rounded or reworded figures, and anything
inside a binary file unless the whole file is identical.

Exit codes: 0 clean, off, or skipped (says so); 1 private data found; 2 could not
check, which refuses too. A missing clone is 2 for --push and --history, and a
printed SKIPPED for the rest: a commit is local, a push is public.

Python 3.6+, standard library only: hooks run the system `python3`.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CONFIG = "private-data-check.json"
TERMS, ALLOW = "leak_terms.txt", "leak_allow.txt"
# Boilerplate two repos can share, and files too small to be evidence of a copy.
SHARED_NAMES = (".gitignore", ".gitattributes", ".gitkeep", "LICENSE", "LICENSE.md")
MIN_IDENTICAL = 32
MAX_SHOWN = 20
WITHHELD = "(path withheld: it matches too)"

# Not part of a word (a hash, `v12345`), except beside CAD or USD. Thousands may be
# split by a comma, underscore, space or no-break space.
_BEFORE = r"(?:(?<![^\W_])|(?<=CAD)|(?<=USD))(?<!\d\.)"
_AFTER = r"(?:\.\d+)?(?:(?=CAD|USD)|(?![^\W_]|\.\d))"
GROUPED = r"\d{1,3}([,_ \u00a0\u202f])\d{3}(?:\1\d{3})*(?!\d)"
NUMBER = re.compile(_BEFORE + "(?:" + GROUPED + r"|\d+)" + _AFTER)
PLAIN = re.compile(_BEFORE + r"\d+" + _AFTER)


class CannotCheck(Exception):
    """The check couldn't run. The message must hold no private value."""


def git(*args, **kw):
    r = subprocess.run(["git"] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL, **kw)
    if r.returncode:
        raise CannotCheck("`git {}` failed".format(args[0]))
    return r.stdout


def split0(out):
    return [os.fsdecode(p) for p in out.split(b"\0") if p]


def decode(data):
    """Text, or None for a binary file."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace")
    return None if b"\0" in data[:8000] else data.decode("utf-8", "replace")


def normalise(number):
    """(value, distinctive as written, distinctive with its trailing zeros gone)"""
    whole, _, frac = re.sub(r"[^\d.]", "", number).partition(".")
    whole = whole.lstrip("0")
    written = len(whole) + len(frac) >= (4 if len(frac) == 2 else 5)
    frac = frac.rstrip("0")
    if frac:
        bare = len(whole) + len(frac) >= 3
    else:
        bare = len(whole) >= 4 and int(whole) % 100 != 0 and not 1900 <= int(whole) <= 2100
    return whole + ("." + frac if frac else ""), written, written or bare


def amounts(text, cells=False):
    """Yield (offset, value, distinctive as written, distinctive at all). In a CSV
    (`cells`) an unquoted `7,219.36` is also read as two cells."""
    for m in NUMBER.finditer(text):
        yield (m.start(),) + normalise(m.group())
        if cells and "," in m.group() and text[max(m.start() - 1, 0)] not in "\"$":
            for part in PLAIN.finditer(m.group()):
                yield (m.start() + part.start(),) + normalise(part.group())


def term_regex(term):
    words = [re.escape(w) for w in re.split(r"[\s_\-]+", term) if w]
    flags = "" if len(term) <= 3 else "(?i)"
    return re.compile(flags + r"(?<![^\W_])" + r"[\s_\-]*".join(words) + r"(?![^\W_])")


def is_csv(name):
    return name.lower().endswith(".csv")


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class Private:
    """What the private clone holds. Nothing here is ever printed or saved."""

    def __init__(self, root):
        allowed = set()
        for n, line in enumerate(self._lines(root / ALLOW), 1):
            if not line.strip() or line.startswith("#"):
                continue
            value, reason = (re.split(r"\s+#", line, 1) + [""])[:2]
            if not value.strip() or not reason.strip():
                raise CannotCheck("{} line {} needs `<value>  # <reason>`".format(ALLOW, n))
            allowed.add(value.strip().lower())
        # Only an entry that is one number clears an amount, not one that holds one.
        ok_amounts = {normalise(v)[0] for v in allowed if NUMBER.fullmatch(v.lstrip("$"))}

        terms = [re.split(r"\s+#", l, 1)[0].strip() for l in self._lines(root / TERMS)
                 if not l.startswith("#")]
        terms = [t for t in terms if t]
        if not terms:
            raise CannotCheck("{} in the private clone is missing or empty".format(TERMS))
        if any(not re.search(r"[^\W_]", t) for t in terms):
            raise CannotCheck("{} has a line with no letter or digit".format(TERMS))
        self.terms = [term_regex(t) for t in terms if t.lower() not in allowed]

        self.blobs, self.amounts, self.unread = set(), set(), 0
        files, seen = 0, set()
        for base, dirs, names in os.walk(str(root), onerror=self._unreadable,
                                       followlinks=True):
            if os.path.realpath(base) in seen:  # a link back into a folder already read
                dirs[:] = []
                continue
            seen.add(os.path.realpath(base))
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in names:
                p = Path(base) / name
                rel = p.relative_to(root).as_posix()
                if rel in (TERMS, ALLOW) or name == ".git" or not p.is_file():
                    continue
                data = p.read_bytes()
                if name in SHARED_NAMES:
                    continue
                files += 1
                if len(data) >= MIN_IDENTICAL and rel.lower() not in allowed:
                    self.blobs.add(blob_sha(data))
                text = decode(data)
                if text is None:
                    self.unread += 1
                else:
                    self.amounts.update(
                        value for _, value, written, _ in amounts(text, is_csv(name)) if written)
        if not files:
            raise CannotCheck("the private clone holds no files to compare with")
        self.amounts -= ok_amounts

    @staticmethod
    def _unreadable(err):
        raise CannotCheck("a folder in the private clone can't be read")

    @staticmethod
    def _lines(path):
        return path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else []

    def find(self, text, cells=False):
        """Yield (offset, layer) for each match in `text`."""
        for rx in self.terms:
            for m in rx.finditer(text):
                yield m.start(), "name"
        for at, value, _, distinctive in amounts(text, cells):
            if distinctive and value in self.amounts:
                yield at, "amount"


class Check:
    def __init__(self, private_dir, private):
        self.dir, self.private, self.found = private_dir, private, set()

    def path(self, path):
        """Check a path; returns how it may be shown."""
        shown = path
        if self.private:
            layers = {layer for _, layer in self.private.find(path)}
            if layers:
                shown = WITHHELD
            self.found.update((shown, 0, layer) for layer in layers)
        if path == self.dir or path.startswith(self.dir + "/"):
            self.found.add((shown, 0, "file"))
        return shown

    def data(self, path, data, sha=None):
        shown = self.path(path)
        if not self.private:
            return
        if (sha or blob_sha(data)) in self.private.blobs:
            self.found.add((shown, 0, "file"))
        text = decode(data)
        if text is not None:
            self.text(shown, text, is_csv(path))

    def text(self, where, text, cells=False):
        if self.private:
            for at, layer in self.private.find(text, cells):
                self.found.add((where, text.count("\n", 0, at) + 1, layer))


def objects(shas):
    """Yield (sha, type, data) for each object, one at a time."""
    p = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE)
    try:
        for sha in shas:
            p.stdin.write(sha.encode() + b"\n")
            p.stdin.flush()
            head = p.stdout.readline().split()
            if len(head) != 3:
                raise CannotCheck("git couldn't read an object")
            data = p.stdout.read(int(head[2]))
            p.stdout.read(1)
            yield sha, head[1].decode(), data
    finally:
        p.stdin.close()
        p.stdout.close()
        p.wait()


def check_tree(check, raw):
    """`raw` is `git diff --cached --raw -z` output: every added or changed file."""
    fields = split0(raw)
    paths = {}
    for meta, path in zip(fields[::2], fields[1::2]):
        mode, sha = meta.split()[1], meta.split()[3]
        if mode == "160000":  # a submodule: a pointer, no content
            check.path(path)
        elif mode != "000000":
            paths.setdefault(sha, []).append(path)
    for sha, _, data in objects(paths):
        for path in paths[sha]:
            check.data(path, data, sha)


def check_commits(check, revs):
    """Every commit message, tag, path and file that `revs` adds."""
    # Names first: a rename adds no new file object, so only this sees it.
    for path in sorted(set(split0(git("log", "-c", "--root", "--no-renames", "--format=",
                                      "--name-only", "-z", *revs)))):
        check.path(path.lstrip("\n"))
    paths = {}
    for line in git("rev-list", "--objects", *revs).split(b"\n"):
        if line:
            sha, _, path = line.partition(b" ")
            paths[sha.decode()] = os.fsdecode(path)
    for sha, kind, data in objects(paths):
        if kind == "blob":
            check.data(paths[sha], data, sha)
        elif kind != "tree":
            check.text("{} {} message".format(kind, sha[:10]),
                       data.partition(b"\n\n")[2].decode("utf-8", "replace"))


def ref_line(line):
    """git's four fields. The first is copied as typed and may hold spaces."""
    fields = line.rsplit(" ", 3)
    if len(fields) != 4:
        raise CannotCheck("unexpected input from git push")
    return fields


def check_push(check, remote, lines):
    revs = []
    for line in lines:
        _, sha, ref, _ = ref_line(line)
        if not sha.strip("0"):
            continue  # a delete publishes nothing
        check.path(ref)
        revs.append(sha)
    if revs:
        check_commits(check, revs + ["--not"] + on_remote(remote))


def on_remote(remote):
    """The commits the remote has now, of those this clone holds. Asked, not read from
    `refs/remotes/`: a stale one would pass a leak since removed from the remote. If
    the remote doesn't answer, nothing counts as public and everything is checked."""
    try:
        listed = git("ls-remote", remote, timeout=30)
    except (CannotCheck, subprocess.TimeoutExpired):
        return []
    shas = {line.split(b"\t")[0] for line in listed.splitlines()}
    known = git("cat-file", "--batch-check", input=b"\n".join(sorted(shas)) + b"\n")
    return [l.split()[0].decode() for l in known.splitlines() if l.split()[1:2] == [b"commit"]]


def strip_message(text):
    """The message git will keep: no comment lines, no `commit -v` diff."""
    text = re.split(r"(?m)^# -+ >8 -+$", text)[0]
    return "\n".join("" if l.startswith("#") else l for l in text.split("\n"))


def load_config(root):
    """The project's settings, or None when the check is off. Read from the trunk
    too, so a branch older than the switch-on doesn't turn it off."""
    text = None
    if (root / CONFIG).is_file():
        text = (root / CONFIG).read_text(encoding="utf-8")
    else:
        for trunk in ("origin/master", "origin/main"):
            r = subprocess.run(["git", "show", trunk + ":" + CONFIG],
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            if r.returncode == 0:
                text = r.stdout.decode("utf-8")
                break
    if text is None:
        return None
    try:
        cfg = json.loads(text)
        private_dir = cfg["private_dir"].strip("/")
        cfg["private_repo"] + ""
    except (ValueError, KeyError, TypeError, AttributeError):
        private_dir = ""
    if not private_dir:
        raise CannotCheck("{} needs `private_dir` and `private_repo`".format(CONFIG))
    return private_dir, cfg["private_repo"]


def find_clone(root, private_dir):
    """The private clone here, or in the main clone when this is a worktree."""
    common = Path(os.fsdecode(git("rev-parse", "--git-common-dir").rstrip(b"\n")))
    for base in (root, (root / common).resolve().parent):
        if (base / private_dir).is_dir():
            return base / private_dir
    return None


def report(check):
    found = sorted(check.found)
    print("\nBLOCKED: this would publish private data.\n", file=sys.stderr)
    for where, line, layer in found[:MAX_SHOWN]:
        print("  {}{}: matches a private {}".format(
            where, ":{}".format(line) if line else "", layer), file=sys.stderr)
    if len(found) > MAX_SHOWN:
        print("  and {} more".format(len(found) - MAX_SHOWN), file=sys.stderr)
    print("""
  The value isn't shown on purpose; open the line to see it. Remove it. If it is
  already in a commit, amend or rebase that commit: a later one that deletes it
  still publishes it.

  A false alarm? Ask the owner. If they agree, add the value to {} in the
  private clone as `<value>  # <reason>`. Don't use --no-verify.
""".format(ALLOW), file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--message", metavar="FILE")
    mode.add_argument("--push", metavar="REMOTE")
    mode.add_argument("--tracked", action="store_true")
    mode.add_argument("--history", action="store_true")
    args = ap.parse_args(argv)

    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    cfg = load_config(root)
    if cfg is None:
        return 0
    private_dir, private_repo = cfg
    clone = find_clone(root, private_dir)
    lines = [l for l in sys.stdin.read().splitlines() if l.strip()] if args.push else []
    publishes = args.history or any(ref_line(l)[1].strip("0") for l in lines)
    if clone is None:
        if publishes:
            raise CannotCheck("the private clone is missing, so names and amounts can't "
                              "be compared. Clone {} into {}".format(private_repo, private_dir))
        if not args.push:
            print("private-data check SKIPPED: private clone not found; names and amounts "
                  "were NOT checked", file=sys.stderr)
    private = Private(clone) if clone else None
    check = Check(private_dir, private)

    if args.staged:
        check_tree(check, git("diff", "--cached", "--raw", "-z", "--no-renames",
                              "--no-abbrev", "--diff-filter=d"))
    elif args.message:
        check.text("commit message", strip_message(
            Path(args.message).read_text(encoding="utf-8", errors="replace")))
    elif args.push:
        check_push(check, args.push, lines)
    elif args.tracked:
        for sha_path in split0(git("ls-tree", "-r", "-z", "HEAD")):
            meta, _, path = sha_path.partition("\t")
            check.path(path)
            if private and meta.split()[1] == "blob":
                check.data(path, git("cat-file", "blob", meta.split()[2]), meta.split()[2])
    else:
        if git("rev-parse", "--is-shallow-repository").strip() == b"true":
            raise CannotCheck("this clone holds only recent commits. Run `git fetch --unshallow`")
        for ref in git("for-each-ref", "--format=%(refname)").splitlines():
            check.path(os.fsdecode(ref))
        check_commits(check, ["--all"])

    if publishes and private and private.unread:
        print("private-data check: {} private file(s) aren't text, so amounts inside them "
              "were NOT compared".format(private.unread), file=sys.stderr)
    if check.found:
        report(check)
        return 1
    return 0


if __name__ == "__main__":
    # An unexpected error refuses too, and names only its type: a message or a
    # traceback could hold the private text being read.
    try:
        code = main()
    except CannotCheck as e:
        print("\nBLOCKED: the private-data check couldn't run: {}.\n".format(e), file=sys.stderr)
        code = 2
    except Exception as e:
        tb = e.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        print("\nBLOCKED: the private-data check crashed ({} at line {} of {}).\n".format(
            type(e).__name__, tb.tb_lineno, os.path.basename(tb.tb_frame.f_code.co_filename)),
            file=sys.stderr)
        code = 2
    sys.exit(code)
