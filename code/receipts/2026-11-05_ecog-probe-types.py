"""nm000625: channels.tsv type vs probe_type in the authors' SBJ_vars (bentleylab/PRJ_Stroop at a pinned commit).

Usage: python 2026-11-05_ecog-probe-types.py <nm000625 root at origin/main> <checkout of this branch>
Fetches the PRJ_Stroop files from raw.githubusercontent.com at SHA. Prints BIDS labels, counts and hashes only.
"""
# Archived check: it reads the release-file column that participants.tsv had at the commit named in the receipt.

import ast
import collections
import csv
import difflib
import hashlib
import io
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

SHA = "6314e21c60ae1f8ccefce6ebaf70ddd29156a4a5"
RAW = f"https://raw.githubusercontent.com/bentleylab/PRJ_Stroop/{SHA}/"
COUNTS = ("SEEGChannelCount", "ECOGChannelCount")


def fetch(path: str) -> str:
    with urllib.request.urlopen(RAW + path, timeout=60) as r:
        return r.read().decode("utf-8")


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=True).stdout


def rows(text: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(text), delimiter="\t"))


def cell(text: str, field: str) -> list[str]:
    m = re.search(rf"^SBJ_vars\.ch_lab\.{field}\s*=\s*\{{(.*?)\}}", text, re.S | re.M)
    return re.findall(r"'([^']*)'", re.sub(r"\.\.\.[^\n]*\n", " ", m.group(1)))  # MATLAB continuation lines


def probe(name: str) -> str:
    return re.sub(r"\d+$", "", name.split("-")[0])


def main(root: Path, pr: Path) -> None:
    base = git(root, "rev-parse", "HEAD").strip()
    head = git(pr, "rev-parse", "HEAD").strip()
    print(f"python {sys.version.split()[0]}; data root HEAD `{base}`; PR checkout HEAD `{head}`; PRJ_Stroop `{SHA}`\n")

    pre = fetch("SBJ04_preproc.m").splitlines()
    print("PRJ_Stroop `SBJ04_preproc.m`:\n")
    for i, line in enumerate(pre, 1):
        if re.search(r"^function SBJ04_preproc|ref_type\{d\},'BP'|fn_create_ref_scheme_bipolar|ref_type,'CARall'|ref_type\{d\},\{'CAR'|output_filename = ", line):
            print(f"- line {i}: `{line.strip()}`")
    print(f"\nPRJ_Stroop `proc_vars/main_ft_vars.m` line 1: `{fetch('proc_vars/main_ft_vars.m').splitlines()[0].strip()}`")

    parts = rows((root / "participants.tsv").read_text(encoding="utf-8"))
    conv = (pr / "code/convert_hoy.py").read_text(encoding="utf-8")
    node = next(n for n in ast.parse(conv).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "ECOG_PROBES")
    table = ast.literal_eval(node.value)  # read as a literal, not executed

    print("\n| participant | SBJ_vars sha256 | probes ecog/seeg | rows on ecog probes | rows on seeg probes | labels: monopolar on CAR/CARall probes, bipolar on BP probes | rows without a probe | type on main | type on branch | branch type = probe_type | converter ECOG_PROBES = ecog probes | converter rule = branch type | ieeg.json SEEG/ECOG count = branch rows |")
    print("|---|---|---|---:|---:|---|---:|---|---|---|---|---|---|")
    changed_expected = set()
    tot = collections.Counter()
    sidecars_ok = converter_ok = True
    for p in parts:
        sub, code = p["participant_id"], p["source_code"]
        text = fetch(f"SBJ_vars/{code}_vars.m")
        probes, ptype, rtype = cell(text, "probes"), cell(text, "probe_type"), cell(text, "ref_type")
        rtype = rtype * len(probes) if len(rtype) == 1 else rtype
        kind = {pr_: (t, r) for pr_, t, r in zip(probes, ptype, rtype, strict=True)}
        ecog = {k for k, (t, _) in kind.items() if t == "ecog"}
        stem = f"{sub}/ieeg/{sub}_task-stroop"
        old = rows((root / f"{stem}_channels.tsv").read_text(encoding="utf-8"))
        new = rows((pr / f"{stem}_channels.tsv").read_text(encoding="utf-8"))
        assert [r["name"] for r in old] == [r["name"] for r in new], f"{sub}: channel names/order differ"
        for o, n in zip(old, new):
            assert {k: v for k, v in o.items() if k != "type"} == {k: v for k, v in n.items() if k != "type"}, f"{sub} {o['name']}"
        missing = sum(probe(r["name"]) not in kind for r in new)
        expected = ["ECOG" if kind.get(probe(r["name"]), ("", ""))[0] == "ecog" else "SEEG" for r in new]
        form_ok = all(("-" in r["name"]) == (kind[probe(r["name"])][1] == "BP") for r in new if probe(r["name"]) in kind)
        rule = ["ECOG" if probe(r["name"]) in table.get(code, ()) else "SEEG" for r in new]
        j_old = json.loads((root / f"{stem}_ieeg.json").read_text(encoding="utf-8"))
        j_new = json.loads((pr / f"{stem}_ieeg.json").read_text(encoding="utf-8"))
        assert {k: v for k, v in j_old.items() if k not in COUNTS} == {k: v for k, v in j_new.items() if k not in COUNTS}, sub
        types = [r["type"] for r in new]
        counts_ok = (j_new["SEEGChannelCount"], j_new["ECOGChannelCount"]) == (types.count("SEEG"), types.count("ECOG"))
        if types != [r["type"] for r in old]:
            changed_expected |= {f"{stem}_channels.tsv"}
        if (j_new["SEEGChannelCount"], j_new["ECOGChannelCount"]) != (j_old["SEEGChannelCount"], j_old["ECOGChannelCount"]):
            changed_expected |= {f"{stem}_ieeg.json"}
        sidecars_ok &= types == expected and counts_ok and missing == 0 and form_ok
        converter_ok &= set(table.get(code, ())) == ecog and rule == types
        n_ecog = expected.count("ECOG")
        tot.update(rows=len(new), ecog=n_ecog, seeg=len(new) - n_ecog, changed=sum(a != b for a, b in zip(old, new)))
        fmt = lambda c: ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(c).items()))
        print(f"| {sub} | {hashlib.sha256(text.encode()).hexdigest()[:12]} | {len(ecog)}/{len(kind) - len(ecog)} | {n_ecog} | "
              f"{len(new) - n_ecog} | {form_ok} | {missing} | {fmt(r['type'] for r in old)} | {fmt(types)} | {types == expected} | "
              f"{set(table.get(code, ())) == ecog} | {rule == types} | {counts_ok} |")
    print(f"\nTotal: {tot['rows']} rows, {tot['ecog']} on ecog probes, {tot['seeg']} on seeg probes; "
          f"{tot['changed']} rows changed (type only); converter ECOG_PROBES entries for {len(table)} participants")

    print("\n| file changed on the branch (git diff --name-only, code/receipts/ excluded) | check | result |")
    print("|---|---|---|")
    files = [f for f in git(pr, "diff", "--name-only", f"{base}..HEAD").split() if not f.startswith("code/receipts/")]
    show = lambda rev, f: git(pr, "show", f"{rev}:{f}")
    ok_all = True
    for f in files:
        old, new = show(base, f), show("HEAD", f)
        diff = [d for d in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0) if d[:3] not in ("---", "+++")]
        added, removed = sum(d.startswith("+") for d in diff), sum(d.startswith("-") for d in diff)
        if f in changed_expected:
            check, ok = "type cells and SEEG/ECOG counts as in the table above (other cells and keys identical)", sidecars_ok
        elif f == "README":
            check, ok = f"added lines only: {added} added, {removed} removed", removed == 0
        elif f == "CHANGES":
            check, ok = f"one new entry on top ('{new.splitlines()[0]}'), rest unchanged", new.endswith(old) and new.splitlines()[0] == "1.0.1 2026-11-05"
        elif f == "dataset_description.json":
            a, b = json.loads(old), json.loads(new)
            ok = {k: v for k, v in a.items() if k != "Version"} == {k: v for k, v in b.items() if k != "Version"}
            check = f"only Version differs: {a.get('Version')} -> {b.get('Version')}"
            ok &= (a.get("Version"), b.get("Version")) == ("1.0.0", "1.0.1")
        elif f == "code/convert_hoy.py":
            check, ok = f"ECOG_PROBES + type rule ({added} lines added, {removed} replaced/removed); rule = branch types in all files (table)", converter_ok
        else:
            check, ok = "NOT ACCOUNTED FOR", False
        ok_all &= ok
        print(f"| {f} | {check} | {'ok' if ok else 'FAIL'} |")
    print(f"\nfiles changed: {len(files)}; channels.tsv/ieeg.json changed: {len(changed_expected)}; all accounted for: {ok_all}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
