# Receipt: channels.tsv units n/a in all 23 files

**Claim**: no release file states the unit of the 23 recordings, so all 1768 channels.tsv rows (23 of 23 files) get
units n/a ("unit not stated"), and `code/convert_hoy.py` writes n/a in channels.tsv and the `.vhdr` headers. The stored
numbers are not on one scale: in sub-16, sub-21 and sub-22 they are about 10^6 smaller than in the
other 20 files. V is not claimed: the only V found is the `chanunit` of the Hoy et al. (2023) electrode files, which is
V for all 10 of that release's participants, whatever the scale of their signals.

**PR**: nemarDatasets/nm000625#1, data commit c08659b9670089ffc76ff79a93390885867fd215 (this receipt is the next
commit). It replaces the receipt for sub-16, sub-21 and sub-22 only (commit a08ffbe).

## Source

- NEMAR nm000625 `origin/main` 65aed2515ef17e70b49e960e83bcb1c4df315d1c: all 23 `sub-NN/ieeg/*_ieeg.{vhdr,eeg}` and
  `*_channels.tsv`, and `participants.tsv` (subject -> release code). Each `.vhdr`/`.eeg` sha256 equals its git-annex
  key and each channels.tsv equals its git blob (column `vhdr+eeg+tsv == main`).
- Release: Zenodo 15795023 "PRJ_Stroop Data" (doi:10.5281/zenodo.15795023; Khan, Hoy et al. 2025, iScience,
  doi:10.1016/j.isci.2025.113375), the 23 `<code>_preproc_main_ft.mat` (FieldTrip raw structures, MATLAB 7.3),
  downloaded 2026-10-28. Each NEMAR `.eeg` equals float32 of its file's `data.trial{1}` sample for
  sample, and the labels equal channels.tsv, so these are the files NEMAR converted. The Zenodo record text and the
  paper were not re-read for this receipt.
- Related release: Zenodo 10023443 (Hoy et al. 2023, Nat Commun, doi:10.1038/s41467-023-44248-1),
  `asymmetric_RPE_paper_data/<code>/05_recon/<code>_elec_main_ft_mni_v_Dx_final.mat` and
  `02_preproc/<code>_preproc_main_ft.mat` for its 10 participants. 7 of its participants are also in
  nm000625.
- Converter: at main, `code/convert_hoy.py` writes header unit `uV` and channels.tsv `uV` ("units assumed uV") for every
  file; at the data commit it writes `unit="n/a"` once and `"uV"` nowhere (counted by the script).

## Method

- h5py 3.16.0 reads the FieldTrip files; the `.eeg` is read as little-endian float32, multiplexed.
- Per recording: header unit (`[Channel Infos]`), channels.tsv `units` at main and at the data commit, rows that differ,
  and all other columns compared (only `units` and `description` may differ); float32(`data.trial{1}`) == stored;
  `data.label` == channels.tsv names == header names; median over channels of each channel's standard deviation of the
  stored numbers (no unit applied).
- Every group/dataset name anywhere in each file (all `cfg.previous` levels and `#refs#`) checked against
  `unit|scale|gain|calib|resolution|amplif|^hdr$`, and every char value against
  `µV|uV|mV|nV|V|volts?|microvolts?|millivolts?` (whole value, case-insensitive). Where a file has `data.hdr`, the
  `chanunit` of its released channels (matched by label).
- Hoy et al. (2023): per participant, `elec.unit`, `elec.chanunit`, `elec.chantype`, and the median channel standard
  deviation of its preprocessed signal (all trials).

## Result

| subject | channels | .vhdr unit (main) | channels.tsv units main | channels.tsv units head | rows changed | other columns head == main | vhdr+eeg+tsv == main | float32(source) == stored | labels == channels.tsv | median channel SD (stored numbers) | unit-like fields in .mat | unit strings in .mat | hdr chanunit (released channels) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sub-01 | 59 | uV | uV | n/a | 59 | True | True | True | True | 42 | chanunit, hdr | uV | unknown (59); not released: EEG Mark1: uV, EEG Mark2: uV |
| sub-02 | 58 | uV | uV | n/a | 58 | True | True | True | True | 13 | none | none | no hdr |
| sub-03 | 62 | uV | uV | n/a | 62 | True | True | True | True | 19 | none | none | no hdr |
| sub-04 | 50 | uV | uV | n/a | 50 | True | True | True | True | 25 | none | none | no hdr |
| sub-05 | 110 | uV | uV | n/a | 110 | True | True | True | True | 38 | none | none | no hdr |
| sub-06 | 59 | uV | uV | n/a | 59 | True | True | True | True | 29 | none | none | no hdr |
| sub-07 | 91 | uV | uV | n/a | 91 | True | True | True | True | 27 | none | none | no hdr |
| sub-08 | 47 | uV | uV | n/a | 47 | True | True | True | True | 24 | none | none | no hdr |
| sub-09 | 84 | uV | uV | n/a | 84 | True | True | True | True | 43 | none | none | no hdr |
| sub-10 | 79 | uV | uV | n/a | 79 | True | True | True | True | 28 | none | none | no hdr |
| sub-11 | 81 | uV | uV | n/a | 81 | True | True | True | True | 25 | none | none | no hdr |
| sub-12 | 54 | uV | uV | n/a | 54 | True | True | True | True | 36 | none | none | no hdr |
| sub-13 | 79 | uV | uV | n/a | 79 | True | True | True | True | 29 | none | none | no hdr |
| sub-14 | 32 | uV | uV | n/a | 32 | True | True | True | True | 21 | none | none | no hdr |
| sub-15 | 59 | uV | uV | n/a | 59 | True | True | True | True | 14 | none | none | no hdr |
| sub-16 | 105 | uV | uV | n/a | 105 | True | True | True | True | 1.7e-05 | none | none | no hdr |
| sub-17 | 62 | uV | uV | n/a | 62 | True | True | True | True | 24 | none | none | no hdr |
| sub-18 | 133 | uV | uV | n/a | 133 | True | True | True | True | 21 | none | none | no hdr |
| sub-19 | 94 | uV | uV | n/a | 94 | True | True | True | True | 28 | none | none | no hdr |
| sub-20 | 137 | uV | uV | n/a | 137 | True | True | True | True | 23 | none | none | no hdr |
| sub-21 | 36 | uV | uV | n/a | 36 | True | True | True | True | 1.8e-05 | none | none | no hdr |
| sub-22 | 112 | uV | uV | n/a | 112 | True | True | True | True | 1.3e-05 | none | none | no hdr |
| sub-23 | 85 | uV | uV | n/a | 85 | True | True | True | True | 19 | none | none | no hdr |

channels.tsv rows changed head vs main: 1768 of 1768; head code/convert_hoy.py: unit="n/a" x1, "uV" x0

No file has a unit, scale or gain field, except sub-01's `data.hdr` (header of its raw 89-channel recording): `chanunit`
`unknown` for all 59 released channels, `uV` only for two channels not in the release (`EEG Mark1`, `EEG Mark2`).
Median channel standard deviation of the stored numbers: 1.3e-05 to 1.8e-05 in sub-16, sub-21 and sub-22; 13 to 43 in the
other 20 files.

Hoy et al. 2023 release (Zenodo 10023443): `elec.chanunit` is V for all 10 participants, both for the 5 whose signals are
on the larger scale and for the 5 on the smaller one. That field therefore does not document V, and n/a is used.

The per-participant rows of that release and the per-file checksums are omitted here; Zenodo lists a checksum for every
file of record 15795023.

**Coverage**: 23 of 23 recordings (1768 of 1768 channels.tsv rows, all changed), 23 of 23 release files, 10 of 10
participants of the related release (elec and preprocessed files).

Reproduce: `python code/receipts/2026-10-29_units-na-all-files.py <nm000625 root> <nm000625 git clone>
<Zenodo 15795023 dir> <asymmetric_RPE_paper_data dir>`, with the clone at the data commit (Slurm job 14043436,
Python 3.12.15, numpy 2.5.4, h5py 3.16.0).
