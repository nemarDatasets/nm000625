"""Receipt: channels.tsv units n/a in all 23 files (nm000625).

Usage: python 2026-10-29_units-na-all-files.py <nm000625 root> <nm000625 git clone> <Zenodo 15795023 dir> <Hoy 2023 dir>

<nm000625 root> holds origin/main with the annexed .vhdr/.eeg fetched, <nm000625 git clone> has origin/main and the
PR branch checked out, <Zenodo 15795023 dir> holds the 23 <code>_preproc_main_ft.mat files, <Hoy 2023 dir> is the
extracted asymmetric_RPE_paper_data/ folder of Zenodo 10023443 (<code>/02_preproc, <code>/05_recon).
"""
# Archived check: it reads the release-file column that participants.tsv had at the commit named in the receipt.

import csv
import hashlib
import io
import re
import subprocess
import sys
from pathlib import Path

import h5py
import numpy as np

REF = "origin/main"
UNIT_FIELD = re.compile(r"unit|scale|gain|calib|resolution|amplif|^hdr$", re.IGNORECASE)
UNIT_STRING = re.compile(r"µV|uV|mV|nV|V|volts?|microvolts?|millivolts?", re.IGNORECASE)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 24):
            h.update(chunk)
    return h.hexdigest()


def git(clone: Path, *args: str) -> bytes:
    out = subprocess.run(["git", "-C", clone, *args], capture_output=True)
    assert out.returncode == 0, out.stderr.decode()
    return out.stdout


def same_as_main(root: Path, clone: Path, rel: str) -> bool:
    """File equals origin/main: sha256 = git-annex key, or bytes = git blob."""
    blob = git(clone, "show", f"{REF}:{rel}")
    if blob.startswith(b"/annex/objects/SHA256E-"):
        return blob.decode().split("--")[1].split(".")[0] == digest(root / rel)
    return blob == (root / rel).read_bytes()


def tsv(text: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(text), delimiter="\t"))


def header(path: Path) -> tuple[list[str], list[str], int]:
    units, names, nch, section = [], [], 0, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            section = line.strip()
        elif line.startswith("NumberOfChannels="):
            nch = int(line.split("=")[1])
        elif section == "[Channel Infos]" and re.match(r"Ch\d+=", line):
            fields = line.split("=", 1)[1].split(",")
            names.append(fields[0])
            units.append(fields[3] if len(fields) > 3 else "")
    return names, units, nch


def text(f: h5py.File, ds: h5py.Dataset) -> str:
    return "".join(map(chr, np.asarray(ds[()]).T.ravel()))


def cellstr(f: h5py.File, ds: h5py.Dataset) -> list[str]:
    return [text(f, f[ref]) for ref in ds[()].ravel()]


def mat_scan(f: h5py.File) -> tuple[list[str], list[str]]:
    """Field names matching UNIT_FIELD and char values matching UNIT_STRING, anywhere in the file."""
    fields, strings = set(), set()

    def visit(name: str, obj: h5py.HLObject) -> None:
        key = name.rsplit("/", 1)[-1]
        if not name.startswith("#refs#/") or "/" in name[len("#refs#/"):]:
            if UNIT_FIELD.search(key):
                fields.add(key)
        if isinstance(obj, h5py.Dataset) and obj.attrs.get("MATLAB_class") == b"char" and obj.size < 1000:
            value = text(f, obj)
            if UNIT_STRING.fullmatch(value.strip()):
                strings.add(value)

    f.visititems(visit)
    return sorted(fields), sorted(strings)


def counts(values: list[str]) -> str:
    return ", ".join(f"{v} ({values.count(v)})" for v in sorted(set(values)))


def hdr_units(f: h5py.File, labels: list[str]) -> str:
    """chanunit of the released channels in the file's raw-recording header, if it has one."""
    if "hdr" not in f["data"]:
        return "no hdr"
    hdr = f["data/hdr"]
    by_label = dict(zip(cellstr(f, hdr["label"]), cellstr(f, hdr["chanunit"])))
    other = sorted(f"{k}: {v}" for k, v in by_label.items() if k not in labels and v != "unknown")
    return counts([by_label.get(k, "absent") for k in labels]) + (f"; not released: {', '.join(other)}" if other else "")


def channel_sd(f: h5py.File) -> np.ndarray:
    """Per-channel standard deviation over all FieldTrip trials (stored numbers, no unit)."""
    trials = [f[ref][()] for ref in f["data/trial"][()].ravel()]  # each (n_times, n_channels)
    return np.concatenate(trials, axis=0).std(axis=0)


def main() -> None:
    root, clone, zen, hoy = map(Path, sys.argv[1:5])
    print(f"origin/main {git(clone, 'rev-parse', REF).decode().strip()}, "
          f"PR head {git(clone, 'rev-parse', 'HEAD').decode().strip()}\n")
    codes = {r["participant_id"]: r["source_code"]
             for r in tsv(git(clone, "show", f"{REF}:participants.tsv").decode())}
    cols = ["subject", "source file", "channels", ".vhdr unit (main)", "channels.tsv units main", "channels.tsv units head",
            "rows changed", "other columns head == main", "vhdr+eeg+tsv == main", "float32(source) == stored", "labels == channels.tsv",
            "median channel SD (stored numbers)", "unit-like fields in .mat", "unit strings in .mat",
            "hdr chanunit (released channels)"]
    print("| " + " | ".join(cols) + " |")
    print("|---" * len(cols) + "|")
    sums, sd_by_code, n_rows, n_changed = [], {}, 0, 0
    for sub, code in codes.items():
        stem = f"{sub}/ieeg/{sub}_task-stroop"
        names, units, nch = header(root / f"{stem}_ieeg.vhdr")
        main_tsv = tsv(git(clone, "show", f"{REF}:{stem}_channels.tsv").decode())
        head_tsv = tsv(git(clone, "show", f"HEAD:{stem}_channels.tsv").decode())
        others = all({k: v for k, v in a.items() if k not in ("units", "description")}
                     == {k: v for k, v in b.items() if k not in ("units", "description")}
                     for a, b in zip(main_tsv, head_tsv)) and len(main_tsv) == len(head_tsv)
        changed = sum(a != b for a, b in zip(main_tsv, head_tsv))
        n_rows, n_changed = n_rows + len(head_tsv), n_changed + changed
        files_main = all(same_as_main(root, clone, f"{stem}{s}") for s in ("_ieeg.vhdr", "_ieeg.eeg", "_channels.tsv"))
        src = zen / f"{code}_preproc_main_ft.mat"
        sums.append((src.name, digest(src)))
        stored = np.fromfile(root / f"{stem}_ieeg.eeg", dtype="<f4").reshape(-1, nch)  # multiplexed
        with h5py.File(src, "r") as f:
            refs = f["data/trial"][()].ravel()
            assert refs.size == 1, f"{src}: {refs.size} trials"
            data = f[refs[0]][()]  # (n_times, n_channels)
            identical = data.shape == stored.shape and np.array_equal(data.astype(np.float32), stored)
            labels = cellstr(f, f["data/label"])
            sd = float(np.median(data.std(axis=0)))
            fields, strings = mat_scan(f)
            units_hdr = hdr_units(f, labels)
        del data
        sd_by_code[code] = sd
        row = [sub, src.name, nch, ", ".join(sorted(set(units))),
               ", ".join(sorted({r["units"] for r in main_tsv})), ", ".join(sorted({r["units"] for r in head_tsv})),
               changed, others, files_main, identical, labels == [r["name"] for r in main_tsv] == names,
               f"{sd:.2g}", ", ".join(fields) or "none", ", ".join(strings) or "none", units_hdr]
        print("| " + " | ".join(map(str, row)) + " |", flush=True)

    converter = git(clone, "show", "HEAD:code/convert_hoy.py").decode()
    na, uv = 'unit="n/a"', '"uV"'
    print(f"\nchannels.tsv rows changed head vs main: {n_changed} of {n_rows}; "
          f"head code/convert_hoy.py: {na} x{converter.count(na)}, {uv} x{converter.count(uv)}")
    print("\nHoy et al. 2023 release (Zenodo 10023443): FieldTrip elec files and preprocessed signals\n")
    cols = ["participant", "elec unit", "elec chanunit", "elec chantype", "Hoy preproc median channel SD (stored numbers)",
            "nm000625 median channel SD (stored numbers)"]
    print("| " + " | ".join(cols) + " |")
    print("|---" * len(cols) + "|")
    for folder in sorted(p for p in hoy.iterdir() if (p / "05_recon").is_dir()):
        code = folder.name
        elec_path = folder / "05_recon" / f"{code}_elec_main_ft_mni_v_Dx_final.mat"
        pre_path = folder / "02_preproc" / f"{code}_preproc_main_ft.mat"
        sums += [(f"{code}/05_recon/{elec_path.name}", digest(elec_path)), (f"{code}/02_preproc/{pre_path.name}", digest(pre_path))]
        with h5py.File(elec_path, "r") as f:
            e = f["elec"]
            unit, chanunit, chantype = text(f, e["unit"]), cellstr(f, e["chanunit"]), cellstr(f, e["chantype"])
        with h5py.File(pre_path, "r") as f:
            sd = float(np.median(channel_sd(f)))
        ours = f"{sd_by_code[code]:.2g}" if code in sd_by_code else "not in nm000625"
        print(f"| {code} | {unit} | {counts(chanunit)} | {counts(chantype)} | {sd:.2g} | {ours} |", flush=True)

    print("\nsha256 of the source files read:")
    for name, sha in sums:
        print(f"- {name} {sha}")
    print(f"\nPython {sys.version.split()[0]}, numpy {np.__version__}, h5py {h5py.__version__}")


if __name__ == "__main__":
    main()
