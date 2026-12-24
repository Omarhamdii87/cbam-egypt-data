#!/usr/bin/env python3
"""plantfault: does your data check notice a wrong number?

Changes one figure at a time in a throwaway copy of your project, runs your own check on the copy,
and counts how many wrong figures the check notices. Your files are never touched.

    python3 plantfault.py --data "data/*.csv" --check "python3 validate.py"

The check is any command that exits 0 when the data is fine and non-zero when it is not:
pytest, dbt test, a Great Expectations run, a script. It runs in the root of the copy.

One file, standard library only, Python 3.9 or later. MIT licence.
"""
import argparse, collections, concurrent.futures, glob, json, os, random, re, shutil, subprocess, sys, tempfile

NUMBER = re.compile(r"-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?")
FAULTS = ("swap", "slip", "nudge", "neighbour", "blank")
MEANING = {
    "swap": "two digits change places",
    "slip": "the decimal point moves one place",
    "nudge": "the figure moves by 1%",
    "neighbour": "the figure from another row",
    "blank": "the figure goes missing",
}
Cell = collections.namedtuple("Cell", "file field start end text")


def csv_cells(text, name):
    """Every figure in a CSV with its exact place in the file, so a fault changes that figure and nothing else."""
    header, row, col, i, n = [], 0, 0, 0, len(text)
    while i < n:
        start = i
        if text[i] == '"':
            i += 1
            while i < n and not (text[i] == '"' and text[i + 1:i + 2] != '"'):
                i += 2 if text[i] == '"' else 1
            i += 1
            value, a, b = text[start + 1:i - 1], start + 1, i - 1
        else:
            while i < n and text[i] not in ",\r\n":
                i += 1
            value, a, b = text[start:i], start, i
        if row == 0:
            header.append(value.lstrip("\ufeff"))
        elif NUMBER.fullmatch(value):
            yield Cell(name, header[col] if col < len(header) else "column %d" % (col + 1), a, b, value)
        if i < n and text[i] == ",":
            col += 1
            i += 1
        else:
            while i < n and text[i] in "\r\n":
                i += 1
            row, col = row + 1, 0


def json_cells(text, name):
    """Every number in a JSON file with its exact place. Items of one list share a field name."""
    stack, key, i = [], None, 0
    token = re.compile(r'\s*("(?:[^"\\]|\\.)*"|-?\d[\d.eE+-]*|true|false|null|[{}\[\]:,])')
    while True:
        m = token.match(text, i)
        if not m:
            return
        t, i = m.group(1), m.end()
        if t in "{[":
            stack.append((t, key))
            key = None if t == "{" else "[]"
        elif t in "}]":
            key = stack.pop()[1]
        elif t[0] == '"' and stack and stack[-1][0] == "{" and re.match(r"\s*:", text[i:i + 20]):
            key = json.loads(t)
        elif NUMBER.fullmatch(t):
            path = [k for _, k in stack if k] + [key or ""]
            yield Cell(name, ".".join(path).replace(".[]", "[]"), m.start(1), m.end(1), t)


def cells_of(root, name):
    with open(os.path.join(root, name), encoding="utf-8", newline="") as f:
        text = f.read()
    return list((json_cells if name.lower().endswith(".json") else csv_cells)(text, name))


def spoil(cell, kind, column, rng):
    """The wrong figure for one cell, or None when this kind of fault cannot change it."""
    old = cell.text
    if kind == "swap":
        d = [i for i, c in enumerate(old) if c.isdigit()]
        pairs = [(a, b) for a, b in zip(d, d[1:]) if old[a] != old[b]]
        if not pairs:
            return None
        a, b = rng.choice(pairs)
        s = list(old)
        s[a], s[b] = s[b], s[a]
        new = "".join(s)
    elif kind == "slip":
        new = shift(old, rng.choice((-1, 1)))
    elif kind == "nudge":
        places = len(old.split(".")[1]) if re.fullmatch(r"-?\d+\.\d+", old) else 0
        new = "%.*f" % (places, float(old) * rng.choice((0.99, 1.01)))
    elif kind == "neighbour":
        others = [t for t in column if float(t) != float(old)]
        new = rng.choice(others) if others else None
    else:
        new = "null" if cell.file.lower().endswith(".json") else ""
    if not new and kind != "blank":
        return None
    if kind == "blank":
        return new
    return new if NUMBER.fullmatch(new) and float(new) != float(old) else None


def shift(old, by):
    if "e" in old.lower():
        return None
    sign, body = ("-", old[1:]) if old[0] == "-" else ("", old)
    whole, _, part = body.partition(".")
    if by > 0:
        whole, part = whole + (part[:1] or "0"), part[1:]
    else:
        whole, part = whole[:-1] or "0", whole[-1] + part
    part = part.rstrip("0")
    return sign + (whole.lstrip("0") or "0") + ("." + part if part else "")


def plan(cells, kinds, count, rng):
    """Pick figures at random, the same number for each kind of fault, never the same fault twice."""
    columns = collections.defaultdict(list)
    for c in cells:
        columns[c.file, c.field].append(c.text)
    faults, seen = [], set()
    for i in range(count):
        kind = kinds[i % len(kinds)]
        for _ in range(500):
            c = rng.choice(cells)
            new = spoil(c, kind, columns[c.file, c.field], rng)
            if new is not None and (c.file, c.start, new) not in seen:
                seen.add((c.file, c.start, new))
                faults.append((kind, c, new))
                break
    return faults


def run(check, folder, timeout):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run(check, shell=True, cwd=folder, env=env, timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        return "timeout", ""


def main():
    p = argparse.ArgumentParser(description="Plant wrong figures in a copy of your data and count how many your check notices.")
    p.add_argument("--data", required=True, nargs="+", help='CSV or JSON files, globs allowed: "data/*.csv"')
    p.add_argument("--check", required=True, help="the command that says whether the data is fine (exit code 0 means fine)")
    p.add_argument("--root", default=".", help="the project folder that is copied (default: here)")
    p.add_argument("-n", type=int, default=100, help="how many wrong figures to plant (default 100)")
    p.add_argument("--faults", default=",".join(FAULTS), help="kinds of fault, comma separated: " + ", ".join(FAULTS))
    p.add_argument("--seed", type=int, default=1, help="same seed, same faults")
    p.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    p.add_argument("--timeout", type=float, default=300, help="seconds allowed for one run of the check")
    p.add_argument("--min", type=float, default=0, help="exit 1 when fewer than this %% are caught, for use in CI")
    p.add_argument("--out", help="write every fault and its result to this CSV")
    a = p.parse_args()

    root = os.path.abspath(a.root)
    names = sorted({os.path.relpath(f, root) for g in a.data for f in glob.glob(os.path.join(root, g), recursive=True)
                    if f.lower().endswith((".csv", ".json"))})
    if not names:
        sys.exit("No CSV or JSON file matches " + " ".join(a.data))
    if any(n.startswith("..") for n in names):
        sys.exit("The data has to sit inside --root, so that only a copy is changed.")
    kinds = a.faults.split(",")
    if set(kinds) - set(FAULTS):
        sys.exit("Kinds of fault: " + ", ".join(FAULTS))
    cells = [c for n in names for c in cells_of(root, n)]
    if not cells:
        sys.exit("No figures found in " + ", ".join(names))
    faults = plan(cells, kinds, a.n, random.Random(a.seed))
    skip = shutil.ignore_patterns(".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache")

    with tempfile.TemporaryDirectory(prefix="plantfault_") as tmp:
        clean = os.path.join(tmp, "clean")
        shutil.copytree(root, clean, ignore=skip)
        code, output = run(a.check, clean, a.timeout)
        if code != 0:
            sys.exit("The check fails before any fault is planted (exit %s). Fix that first.\n\n%s" % (code, output[-2000:]))
        print("%d figures in %d files. The check passes on the clean copy. Planting %d faults.\n" % (len(cells), len(names), len(faults)))

        def one(job):
            i, (kind, c, new) = job
            box = os.path.join(tmp, "w%d" % i)
            shutil.copytree(clean, box, ignore=skip)
            path = os.path.join(box, c.file)
            with open(path, encoding="utf-8", newline="") as f:
                text = f.read()
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text[:c.start] + new + text[c.end:])
            code, _ = run(a.check, box, a.timeout)
            shutil.rmtree(box, ignore_errors=True)
            return code != 0

        with concurrent.futures.ThreadPoolExecutor(max(1, a.jobs)) as pool:
            caught = list(pool.map(one, enumerate(faults)))

    total = collections.OrderedDict((k, [0, 0]) for k in kinds)
    missed = collections.Counter()
    for (kind, c, _), hit in zip(faults, caught):
        total[kind][0] += hit
        total[kind][1] += 1
        if not hit:
            missed[c.file, c.field] += 1
    for kind, (hit, of) in total.items():
        if of:
            print("  %-10s %4d of %-4d %4.0f%%   %s" % (kind, hit, of, 100 * hit / of, MEANING[kind]))
    share = 100 * sum(caught) / len(faults)
    print("\nCaught %d of %d planted faults (%.0f%%)." % (sum(caught), len(faults), share))
    if missed:
        print("\nWhere wrong figures got through:")
        for (name, field), k in missed.most_common(10):
            print("  %4d  %s  %s" % (k, name, field))
        print("\nFor example:")
        for (kind, c, new), hit in [x for x in zip(faults, caught) if not x[1]][:5]:
            print("  %s  %s: %s became %s" % (c.file, c.field, c.text, new or "blank"))
    if a.out:
        import csv
        with open(a.out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["fault", "file", "field", "right", "wrong", "caught"])
            w.writerows([k, c.file, c.field, c.text, new, int(hit)] for (k, c, new), hit in zip(faults, caught))
    sys.exit(1 if share < a.min else 0)


if __name__ == "__main__":
    main()
