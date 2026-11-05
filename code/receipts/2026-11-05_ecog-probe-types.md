# Receipt: channels on ecog probes typed ECOG

**Claim**: the 331 channels of sub-01 (59), sub-05 (110), sub-07 (83 of 91) and sub-10 (79) are on probes with
`probe_type` `ecog` in the authors' `SBJ_vars`; this branch types exactly these rows ECOG and sets
`SEEGChannelCount`/`ECOGChannelCount` to the branch counts. The other 1437 channels are on `seeg` probes and stay SEEG.

**PR**: nemarDatasets/nm000625, branch `fix/ecog-probe-types`, receipt run on the change commit
6f2480bdb61c9b8defe0d3e9f4e5e7da8d2fed5d.

## Source
- NEMAR nm000625 `origin/main` 91b2354dcdc8ab8f803cf39c7721069e9a33b7c7: `participants.tsv` (`source_code` -> SBJ_vars
  file), the 23 `sub-*/ieeg/*_channels.tsv` and `*_ieeg.json`, and `README`, `CHANGES`, `dataset_description.json`,
  `code/convert_hoy.py`; all plain git files, read at `origin/main` and at the branch. No annexed file is read or changed.
- Authors' pipeline: https://github.com/bentleylab/PRJ_Stroop at commit 6314e21c60ae1f8ccefce6ebaf70ddd29156a4a5
  (2025-05-31), fetched from raw.githubusercontent.com at that commit: the 23 `SBJ_vars/<source_code>_vars.m`
  (sha256 below), `SBJ04_preproc.m` and `proc_vars/main_ft_vars.m`.
- Link to the release: `SBJ04_preproc.m` writes `<SBJ>_preproc_<proc_id>.mat` (line 198), and `main_ft` is a pipeline of
  the repository (`proc_vars/main_ft_vars.m`), so its output name is `<SBJ>_preproc_main_ft.mat`, the name of the 23
  files of zenodo 15795023 "PRJ_Stroop Data" (README). For `BP` probes it builds bipolar pairs (lines 102-104); `CAR`/`CMR`
  (line 105) and `CARall` (line 74) probes keep monopolar labels.

## Method
- `SBJ_vars.ch_lab.probes`, `.probe_type` and `.ref_type` parsed from each file (MATLAB continuation lines joined; a
  single `ref_type` applies to every probe).
- Probe of a channel: the label before any `-`, without its trailing digits (`FG12` -> `FG`, `LAH1-2` -> `LAH`).
- Expected type: ECOG if the probe's `probe_type` is `ecog`, else SEEG. Checked against the branch `channels.tsv`;
  every other cell must equal `origin/main`. Label form checked against `ref_type` (bipolar label exactly on BP probes).
- `_ieeg.json`: `SEEGChannelCount`/`ECOGChannelCount` must equal the branch type counts; every other key must equal
  `origin/main`.
- Converter: `ECOG_PROBES` in `code/convert_hoy.py` read with `ast.literal_eval` (not executed) and compared with the
  `ecog` probes per `source_code`; its rule (same probe rule, ECOG if in `ECOG_PROBES[code]`) applied to every label of the
  23 files must reproduce the branch types, so a re-run changes no other row.
- Every file of `git diff --name-only origin/main..HEAD` (code/receipts/ excluded) is accounted for.

## Result

python 3.12.15; data root HEAD `91b2354dcdc8ab8f803cf39c7721069e9a33b7c7`; PR checkout HEAD `6f2480bdb61c9b8defe0d3e9f4e5e7da8d2fed5d`; PRJ_Stroop `6314e21c60ae1f8ccefce6ebaf70ddd29156a4a5`

PRJ_Stroop `SBJ04_preproc.m`:

- line 1: `function SBJ04_preproc(SBJ,proc_id)`
- line 74: `if all(strcmp(SBJ_vars.ch_lab.ref_type,'CARall'))`
- line 102: `if strcmp(SBJ_vars.ch_lab.ref_type{d},'BP')`
- line 104: `[cfg.montage.labelnew, cfg.montage.tra, left_out_ch{d}] = fn_create_ref_scheme_bipolar(cfg.channel);`
- line 105: `elseif any(strcmp(SBJ_vars.ch_lab.ref_type{d},{'CAR','CMR'}))`
- line 198: `output_filename = strcat(SBJ_vars.dirs.preproc,SBJ,'_preproc_',proc_id,'.mat');`

PRJ_Stroop `proc_vars/main_ft_vars.m` line 1: `%% Pipeline Processing Variables: "main_ft"`

| participant | SBJ_vars sha256 | probes ecog/seeg | rows on ecog probes | rows on seeg probes | labels: monopolar on CAR/CARall probes, bipolar on BP probes | rows without a probe | type on main | type on branch | branch type = probe_type | converter ECOG_PROBES = ecog probes | converter rule = branch type | ieeg.json SEEG/ECOG count = branch rows |
|---|---|---|---:|---:|---|---:|---|---|---|---|---|---|
| sub-01 | 7f99fa78c5da | 11/0 | 59 | 0 | True | 0 | SEEG 59 | ECOG 59 | True | True | True | True |
| sub-02 | f24be975beeb | 0/5 | 0 | 58 | True | 0 | SEEG 58 | SEEG 58 | True | True | True | True |
| sub-03 | a1e32fc0edd3 | 0/10 | 0 | 62 | True | 0 | SEEG 62 | SEEG 62 | True | True | True | True |
| sub-04 | 89b8a7f113c0 | 0/10 | 0 | 50 | True | 0 | SEEG 50 | SEEG 50 | True | True | True | True |
| sub-05 | a6a4cf7f74f7 | 4/0 | 110 | 0 | True | 0 | SEEG 110 | ECOG 110 | True | True | True | True |
| sub-06 | eb094eee1845 | 0/12 | 0 | 59 | True | 0 | SEEG 59 | SEEG 59 | True | True | True | True |
| sub-07 | 393f2c1517f5 | 4/1 | 83 | 8 | True | 0 | SEEG 91 | ECOG 83, SEEG 8 | True | True | True | True |
| sub-08 | a40aab3eb9a3 | 0/10 | 0 | 47 | True | 0 | SEEG 47 | SEEG 47 | True | True | True | True |
| sub-09 | 92a7c1681f59 | 0/13 | 0 | 84 | True | 0 | SEEG 84 | SEEG 84 | True | True | True | True |
| sub-10 | 01ed1020b2dc | 3/0 | 79 | 0 | True | 0 | SEEG 79 | ECOG 79 | True | True | True | True |
| sub-11 | 7d8f99af8be6 | 0/14 | 0 | 81 | True | 0 | SEEG 81 | SEEG 81 | True | True | True | True |
| sub-12 | 2ee4cfd43958 | 0/10 | 0 | 54 | True | 0 | SEEG 54 | SEEG 54 | True | True | True | True |
| sub-13 | 80e4d2676b1a | 0/12 | 0 | 79 | True | 0 | SEEG 79 | SEEG 79 | True | True | True | True |
| sub-14 | 100fcdba34e1 | 0/5 | 0 | 32 | True | 0 | SEEG 32 | SEEG 32 | True | True | True | True |
| sub-15 | 5bae91b0cfa0 | 0/9 | 0 | 59 | True | 0 | SEEG 59 | SEEG 59 | True | True | True | True |
| sub-16 | 44e534215bbb | 0/15 | 0 | 105 | True | 0 | SEEG 105 | SEEG 105 | True | True | True | True |
| sub-17 | 61307ae96196 | 0/9 | 0 | 62 | True | 0 | SEEG 62 | SEEG 62 | True | True | True | True |
| sub-18 | edb2feb66c8c | 0/18 | 0 | 133 | True | 0 | SEEG 133 | SEEG 133 | True | True | True | True |
| sub-19 | 1ad46086259a | 0/14 | 0 | 94 | True | 0 | SEEG 94 | SEEG 94 | True | True | True | True |
| sub-20 | 55177f5cb60e | 0/17 | 0 | 137 | True | 0 | SEEG 137 | SEEG 137 | True | True | True | True |
| sub-21 | d76b4aed6dc0 | 0/6 | 0 | 36 | True | 0 | SEEG 36 | SEEG 36 | True | True | True | True |
| sub-22 | 4165577e35b1 | 0/15 | 0 | 112 | True | 0 | SEEG 112 | SEEG 112 | True | True | True | True |
| sub-23 | 364910ed6a74 | 0/12 | 0 | 85 | True | 0 | SEEG 85 | SEEG 85 | True | True | True | True |

Total: 1768 rows, 331 on ecog probes, 1437 on seeg probes; 331 rows changed (type only); converter ECOG_PROBES entries for 4 participants

| file changed on the branch (git diff --name-only, code/receipts/ excluded) | check | result |
|---|---|---|
| CHANGES | one new entry on top ('1.0.1 2026-11-05'), rest unchanged | ok |
| README | added lines only: 9 added, 0 removed | ok |
| code/convert_hoy.py | ECOG_PROBES + type rule (7 lines added, 3 replaced/removed); rule = branch types in all files (table) | ok |
| dataset_description.json | only Version differs: 1.0.0 -> 1.0.1 | ok |
| sub-01/ieeg/sub-01_task-stroop_channels.tsv | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-01/ieeg/sub-01_task-stroop_ieeg.json | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-05/ieeg/sub-05_task-stroop_channels.tsv | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-05/ieeg/sub-05_task-stroop_ieeg.json | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-07/ieeg/sub-07_task-stroop_channels.tsv | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-07/ieeg/sub-07_task-stroop_ieeg.json | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-10/ieeg/sub-10_task-stroop_channels.tsv | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |
| sub-10/ieeg/sub-10_task-stroop_ieeg.json | type cells and SEEG/ECOG counts as in the table above (other cells and keys identical) | ok |

files changed: 12; channels.tsv/ieeg.json changed: 8; all accounted for: True

## Coverage
23 of 23 participants and SBJ_vars files, 1768 of 1768 `channels.tsv` rows, 23 of 23 `_ieeg.json`, 12 of 12 changed
files.

## Reproduce
`uv run --no-project --python 3.12 python code/receipts/2026-11-05_ecog-probe-types.py <nm000625 root at origin/main> <checkout of this branch>`
(login node, 2026-11-05, python 3.12.15, standard library only; root = shallow clone at `origin/main` 91b2354,
checkout = 6f2480b; needs HTTPS access to raw.githubusercontent.com.)
