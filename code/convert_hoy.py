#!/usr/bin/env python3
"""find9 lit lane: Khan, Hoy et al. 2025 iScience (doi:10.1016/j.isci.2025.113375) "Neural dynamics of proactive and reactive
cognitive control in medial and lateral prefrontal cortex" - zenodo 15795023 "PRJ_Stroop Data" (CC-BY-4.0), 23 files
<patient>_preproc_main_ft.mat (FieldTrip raw struct, v7.3): one continuous trial (samples x channels), fsample, label.
-> private BIDS-iEEG draft, one continuous run per patient. Run INSIDE a Voyager Job (downloads first). NO upload.
No event markers are part of the release (continuous task-session data only)."""
import glob, json, os, re, shutil, sys, time, urllib.request
import numpy as np, h5py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bv import wtsv, wjson, write_brainvision, signal_test

R = "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261001"
D = f"{R}/work/find9/lit/hoy-stroop"; F = f"{D}/files"; OUT = f"{D}/bids_draft"; TASK = "stroop"
REC = "15795023"
# probes with probe_type 'ecog' in bentleylab/PRJ_Stroop SBJ_vars/<code>_vars.m at 6314e21; all other probes 'seeg'
ECOG_PROBES = {"CP24": {"RMT", "RTO", "RIHA", "RIHP", "ROF", "RLF", "LMT", "LTO", "LIHA", "LIHP", "LOF"},
               "IR32": {"FPG", "IHL", "IHR", "AG"}, "IR37": {"FG", "OF", "PT", "AT"}, "IR48": {"FG", "AF", "MF"}}


def fetch_all():
    d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://zenodo.org/api/records/{REC}", headers={"User-Agent": "find9-lit"}), timeout=60))
    for f in d["files"]:
        p = f"{F}/{f['key']}"
        if os.path.exists(p) and os.path.getsize(p) == f["size"]:
            continue
        u = f"https://zenodo.org/api/records/{d['id']}/files/{f['key']}/content"
        for i in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "find9-lit"}), timeout=600) as r, open(p + ".part", "wb") as o:
                    shutil.copyfileobj(r, o, 16 << 20)
                os.replace(p + ".part", p)
                if os.path.getsize(p) == f["size"]: break
            except Exception as e:
                print("retry", f["key"], e, flush=True); time.sleep(30 * (i + 1))
        print("FETCHED", f["key"], os.path.getsize(p), f["checksum"], flush=True)
    return d


def s(f, ds):
    a = f[ds][()] if not isinstance(ds, h5py.Reference) else f[ds][()]
    return "".join(chr(c) for c in np.asarray(a).ravel())


def cfgval(f, path):
    try:
        o = f[path]
        if o.attrs.get("MATLAB_class", b"") == b"char":
            return "".join(chr(c) for c in o[()].ravel())
        return np.asarray(o[()]).tolist()
    except Exception:
        return None


def main():
    if os.path.exists(f"{OUT}/.nemar"):
        sys.exit("REFUSE: tree has .nemar")
    os.makedirs(F, exist_ok=True)
    rec = fetch_all()
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT, mode=0o700)
    rep = {"runs": []}; parts = []
    for i, p in enumerate(sorted(glob.glob(f"{F}/*_preproc_main_ft.mat"))):
        code = os.path.basename(p).split("_")[0]
        sub = f"sub-{i + 1:02d}"
        with h5py.File(p, "r") as f:
            fs = float(f["data/fsample"][()].ravel()[0])
            labels = [s(f, r) for r in f["data/label"][()].ravel()]
            trefs = f["data/trial"][()].ravel()
            assert trefs.size == 1, trefs.size
            x = f[trefs[0]][()].T.astype(np.float64)  # ch x time
            filt = {k: cfgval(f, f"data/cfg/{k}") for k in ("bsfilter", "bsfreq", "dftfilter", "dftfreq", "hpfilter", "hpfreq", "lpfilter", "lpfreq", "reref", "refchannel", "refmethod", "demean", "detrend")}
        nch, nt = x.shape
        assert len(labels) == nch
        d = f"{OUT}/{sub}/ieeg"; os.makedirs(d, exist_ok=True)
        ent = f"{sub}_task-{TASK}"
        names = [l.strip() or f"ch{c + 1}" for c, l in enumerate(labels)]
        back = write_brainvision(d, ent + "_ieeg", x, fs, names, nt, 1, unit="n/a", comment=f"Khan/Hoy et al. 2025 zenodo {REC}: patient file {i + 1}, continuous", tool="find9-lit")
        rt = float(np.max(np.abs(back.astype(np.float64) - x.astype(np.float32).astype(np.float64))))
        del back
        bip = sum("-" in n for n in names)
        types = ["ECOG" if re.sub(r"\d+$", "", n.split("-")[0]) in ECOG_PROBES.get(code, ()) else "SEEG" for n in names]
        wtsv(f"{d}/{ent}_channels.tsv", ["name", "type", "units", "low_cutoff", "high_cutoff", "sampling_frequency", "status", "description"],
             [[n, t, "n/a", "n/a", "n/a", fs, "good", "label as released (FieldTrip data.label); unit not stated"] for n, t in zip(names, types)])
        wtsv(f"{d}/{sub}_electrodes.tsv", ["name", "x", "y", "z", "size"], [[n, "n/a", "n/a", "n/a", "n/a"] for n in names])
        wjson(f"{d}/{sub}_coordsystem.json", {"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "n/a",
              "iEEGCoordinateSystemDescription": "No contact coordinates are part of the zenodo release."})
        sf = {}
        if filt.get("bsfilter") == "yes" and filt.get("bsfreq") is not None:
            sf["bandstop"] = {"frequencies_hz": filt["bsfreq"]}
        if filt.get("dftfilter") == "yes":
            sf["dft_line_noise"] = {"frequencies_hz": filt["dftfreq"]}
        wjson(f"{d}/{ent}_ieeg.json", {
            "TaskName": TASK, "TaskDescription": "Stroop-type cognitive control task (proactive/reactive control; Khan, Hoy et al. 2025). Event markers are not part of the public release.",
            "Instructions": "n/a", "SamplingFrequency": fs, "PowerLineFrequency": 60,
            "SoftwareFilters": sf or "n/a", "RecordingType": "continuous", "RecordingDuration": nt / fs,
            "SEEGChannelCount": types.count("SEEG"), "ECOGChannelCount": types.count("ECOG"), "EEGChannelCount": 0, "EOGChannelCount": 0, "ECGChannelCount": 0, "EMGChannelCount": 0,
            "MiscChannelCount": 0, "TriggerChannelCount": 0,
            "iEEGReference": f"as released ({bip} of {nch} labels contain '-', i.e. bipolar pairs)" if bip else "as released (see paper)",
            "iEEGGround": "n/a", "ElectricalStimulation": False})
        st = signal_test(x[:, :300000], fs)
        parts.append([sub, "homo sapiens", code if code.startswith(("IR", "CP")) else "n/a", nch, round(nt / fs, 1)])
        r = dict(sub=sub, n_channels=nch, fs=fs, file_s=nt / fs, n_bipolar_labels=bip, filters=filt, roundtrip_max_abs_err_vs_float32=rt, stats=st,
                 spot=[{"ch": names[c], "sample": int(k), "value": float(x[c, k])} for c, k in ((0, 0), (nch // 2, nt // 2), (nch - 1, nt - 1))])
        rep["runs"].append(r); print("RUN", json.dumps(r, default=str), flush=True)
        del x
    wtsv(f"{OUT}/participants.tsv", ["participant_id", "species", "source_code", "n_channels", "duration_s"], parts)
    wjson(f"{OUT}/participants.json", {"species": {"Description": "species"}, "source_code": {"Description": "site/patient code from the release file name (IR = UC Irvine, CP = CPMC); not an identifier of the person"},
          "n_channels": {"Description": "channels"}, "duration_s": {"Description": "recording length", "Units": "s"}})
    wjson(f"{OUT}/dataset_description.json", {
        "Name": "Stroop task intracranial recordings, medial and lateral prefrontal cortex (Khan, Hoy et al. 2025, zenodo 15795023)",
        "BIDSVersion": "1.10.0", "DatasetType": "raw", "License": "CC-BY-4.0", "Authors": ["Colin W. Hoy", "Anas Khan"],
        "HowToAcknowledge": "Cite the paper doi:10.1016/j.isci.2025.113375 (Neural dynamics of proactive and reactive cognitive control in medial and lateral prefrontal cortex) and the dataset doi:10.5281/zenodo.15795023.",
        "ReferencesAndLinks": ["https://doi.org/10.5281/zenodo.15795023", "https://doi.org/10.1016/j.isci.2025.113375"],
        "SourceDatasets": [{"DOI": "10.5281/zenodo.15795023"}],
        "GeneratedBy": [{"Name": "convert_hoy.py", "Description": "find9 literature lane: FieldTrip raw struct -> continuous BrainVision"}]})
    tot_h = sum(r["file_s"] for r in rep["runs"]) / 3600
    open(f"{OUT}/README", "w").write(f"""# Stroop task iEEG, prefrontal cortex (Khan, Hoy et al. 2025, iScience; zenodo 15795023)

Source: zenodo record 15795023 "PRJ_Stroop Data" (CC-BY-4.0), {len(parts)} files <patient>_preproc_main_ft.mat
(FieldTrip raw structures, one continuous segment each), paper doi:10.1016/j.isci.2025.113375 (Knight lab; patients
from UC Irvine (IR) and CPMC (CP)). Written as one continuous run per patient, channel labels as released.

Preprocessing by the authors (FieldTrip cfg in each file): line-noise band-stop filtering; no other transform. The
signals are zero-mean voltage traces (not envelopes). Units are not stated (n/a). Event markers / trial timing
are not part of the public release, so no events.tsv is provided. No contact coordinates are released.
Total duration {tot_h:.3f} h.
""")
    open(f"{OUT}/.bidsignore", "w").write("code/\n")
    os.makedirs(f"{OUT}/code", exist_ok=True); shutil.copyfile(os.path.abspath(__file__), f"{OUT}/code/convert_hoy.py")
    rep.update(n_subjects=len(parts), n_recordings=len(rep["runs"]), file_hours=tot_h)
    wjson(f"{D}/conversion_report.json", rep)
    print("SUMMARY", json.dumps({k: v for k, v in rep.items() if k != "runs"}))
    print("CONVERT_OK" if all(r["roundtrip_max_abs_err_vs_float32"] < 1e-3 for r in rep["runs"]) else "CONVERT_CHECK_FAIL")


if __name__ == "__main__":
    main()
