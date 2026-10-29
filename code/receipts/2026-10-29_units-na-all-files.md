# Receipt: channels.tsv units n/a in all 23 files

**Claim**: no release file states the unit of the 23 recordings, so all 1768 channels.tsv rows (23 of 23 files) get
units n/a ("unit not stated"), and `code/convert_hoy.py` writes n/a in channels.tsv and the `.vhdr` headers. The stored
numbers are not on one scale: in IR67, IR82 and IR84 (sub-16, sub-21, sub-22) they are about 10^6 smaller than in the
other 20 files. V is not claimed: the only V found is the `chanunit` of the Hoy et al. (2023) electrode files, which is
V for all 10 of that release's participants, whatever the scale of their signals.

**PR**: nemarDatasets/nm000625#1, data commit c08659b9670089ffc76ff79a93390885867fd215 (this receipt is the next
commit). It replaces the receipt for IR67, IR82 and IR84 only (`2026-10-29_units-na-ir67-ir82-ir84`, commit a08ffbe).

## Source

- NEMAR nm000625 `origin/main` 65aed2515ef17e70b49e960e83bcb1c4df315d1c: all 23 `sub-NN/ieeg/*_ieeg.{vhdr,eeg}` and
  `*_channels.tsv`, and `participants.tsv` (subject -> release code). Each `.vhdr`/`.eeg` sha256 equals its git-annex
  key and each channels.tsv equals its git blob (column `vhdr+eeg+tsv == main`).
- Release: Zenodo 15795023 "PRJ_Stroop Data" (doi:10.5281/zenodo.15795023; Khan, Hoy et al. 2025, iScience,
  doi:10.1016/j.isci.2025.113375), the 23 `<code>_preproc_main_ft.mat` (FieldTrip raw structures, MATLAB 7.3),
  downloaded 2026-10-28; sha256 below. Each NEMAR `.eeg` equals float32 of its file's `data.trial{1}` sample for
  sample, and the labels equal channels.tsv, so these are the files NEMAR converted. The Zenodo record text and the
  paper were not re-read for this receipt.
- Related release: Zenodo 10023443 (Hoy et al. 2023, Nat Commun, doi:10.1038/s41467-023-44248-1),
  `asymmetric_RPE_paper_data/<code>/05_recon/<code>_elec_main_ft_mni_v_Dx_final.mat` and
  `02_preproc/<code>_preproc_main_ft.mat` for its 10 participants; sha256 below. 7 of its participants are also in
  nm000625 (README).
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

| subject | source file | channels | .vhdr unit (main) | channels.tsv units main | channels.tsv units head | rows changed | other columns head == main | vhdr+eeg+tsv == main | float32(source) == stored | labels == channels.tsv | median channel SD (stored numbers) | unit-like fields in .mat | unit strings in .mat | hdr chanunit (released channels) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sub-01 | CP24_preproc_main_ft.mat | 59 | uV | uV | n/a | 59 | True | True | True | True | 42 | chanunit, hdr | uV | unknown (59); not released: EEG Mark1: uV, EEG Mark2: uV |
| sub-02 | IR21_preproc_main_ft.mat | 58 | uV | uV | n/a | 58 | True | True | True | True | 13 | none | none | no hdr |
| sub-03 | IR27_preproc_main_ft.mat | 62 | uV | uV | n/a | 62 | True | True | True | True | 19 | none | none | no hdr |
| sub-04 | IR31_preproc_main_ft.mat | 50 | uV | uV | n/a | 50 | True | True | True | True | 25 | none | none | no hdr |
| sub-05 | IR32_preproc_main_ft.mat | 110 | uV | uV | n/a | 110 | True | True | True | True | 38 | none | none | no hdr |
| sub-06 | IR35_preproc_main_ft.mat | 59 | uV | uV | n/a | 59 | True | True | True | True | 29 | none | none | no hdr |
| sub-07 | IR37_preproc_main_ft.mat | 91 | uV | uV | n/a | 91 | True | True | True | True | 27 | none | none | no hdr |
| sub-08 | IR39_preproc_main_ft.mat | 47 | uV | uV | n/a | 47 | True | True | True | True | 24 | none | none | no hdr |
| sub-09 | IR41_preproc_main_ft.mat | 84 | uV | uV | n/a | 84 | True | True | True | True | 43 | none | none | no hdr |
| sub-10 | IR48_preproc_main_ft.mat | 79 | uV | uV | n/a | 79 | True | True | True | True | 28 | none | none | no hdr |
| sub-11 | IR52_preproc_main_ft.mat | 81 | uV | uV | n/a | 81 | True | True | True | True | 25 | none | none | no hdr |
| sub-12 | IR54_preproc_main_ft.mat | 54 | uV | uV | n/a | 54 | True | True | True | True | 36 | none | none | no hdr |
| sub-13 | IR57_preproc_main_ft.mat | 79 | uV | uV | n/a | 79 | True | True | True | True | 29 | none | none | no hdr |
| sub-14 | IR61_preproc_main_ft.mat | 32 | uV | uV | n/a | 32 | True | True | True | True | 21 | none | none | no hdr |
| sub-15 | IR65_preproc_main_ft.mat | 59 | uV | uV | n/a | 59 | True | True | True | True | 14 | none | none | no hdr |
| sub-16 | IR67_preproc_main_ft.mat | 105 | uV | uV | n/a | 105 | True | True | True | True | 1.7e-05 | none | none | no hdr |
| sub-17 | IR68_preproc_main_ft.mat | 62 | uV | uV | n/a | 62 | True | True | True | True | 24 | none | none | no hdr |
| sub-18 | IR72_preproc_main_ft.mat | 133 | uV | uV | n/a | 133 | True | True | True | True | 21 | none | none | no hdr |
| sub-19 | IR74_preproc_main_ft.mat | 94 | uV | uV | n/a | 94 | True | True | True | True | 28 | none | none | no hdr |
| sub-20 | IR79_preproc_main_ft.mat | 137 | uV | uV | n/a | 137 | True | True | True | True | 23 | none | none | no hdr |
| sub-21 | IR82_preproc_main_ft.mat | 36 | uV | uV | n/a | 36 | True | True | True | True | 1.8e-05 | none | none | no hdr |
| sub-22 | IR84_preproc_main_ft.mat | 112 | uV | uV | n/a | 112 | True | True | True | True | 1.3e-05 | none | none | no hdr |
| sub-23 | IR85_preproc_main_ft.mat | 85 | uV | uV | n/a | 85 | True | True | True | True | 19 | none | none | no hdr |

channels.tsv rows changed head vs main: 1768 of 1768; head code/convert_hoy.py: unit="n/a" x1, "uV" x0

No file has a unit, scale or gain field, except CP24's `data.hdr` (header of its raw 89-channel recording): `chanunit`
`unknown` for all 59 released channels, `uV` only for two channels not in the release (`EEG Mark1`, `EEG Mark2`).
Median channel standard deviation of the stored numbers: 1.3e-05 to 1.8e-05 in IR67, IR82 and IR84; 13 to 43 in the
other 20 files.

Hoy et al. 2023 release (Zenodo 10023443):

| participant | elec unit | elec chanunit | elec chantype | Hoy preproc median channel SD (stored numbers) | nm000625 median channel SD (stored numbers) |
|---|---|---|---|---|---|
| CP24 | mm | V (60) | ecog (60) | 42 | 42 |
| IR57 | mm | V (108) | seeg (108) | 31 | 29 |
| IR66 | mm | V (84) | seeg (84) | 20 | not in nm000625 |
| IR67 | mm | V (114) | seeg (114) | 1.8e-05 | 1.7e-05 |
| IR68 | mm | V (65) | seeg (65) | 24 | 24 |
| IR74 | mm | V (73) | seeg (73) | 29 | 28 |
| IR84 | mm | V (112) | seeg (112) | 1.5e-05 | 1.3e-05 |
| IR85 | mm | V (86) | seeg (86) | 2.3e-05 | 19 |
| IR87 | mm | V (80) | seeg (80) | 3.1e-05 | not in nm000625 |
| IR94 | mm | V (66) | seeg (66) | 2.8e-05 | not in nm000625 |

`chanunit` is V for all 10 participants: for the 5 on the larger scale (CP24, IR57, IR66, IR68, IR74) as for the 5 on
the smaller one (IR67, IR84, IR85, IR87, IR94). IR85 is on the smaller scale there and on the larger one in nm000625.
IR82 is not in that release. So that field does not document V, and n/a is used.

sha256 of the source files read:
- CP24_preproc_main_ft.mat 5d66b5b131d5cb29bf19683518d24510e58e48ce9eda1a934d63ff981c3bf142
- IR21_preproc_main_ft.mat 6df5aa22b0840a622ba1013a71f44de9118f4be48dd2fa83044566f01bf91199
- IR27_preproc_main_ft.mat 7714e41d470f102e27109e1b086f7d34b2f92b77120cb7e9654285c8ee49332b
- IR31_preproc_main_ft.mat c7aaac07edcbd562201fa5ff423e34ce4cdacfacb6d410f064f862f8d84bc0c5
- IR32_preproc_main_ft.mat 555f17de7bab64427cf1e2df667e4aa9b9377e2d217da3200adc9f52bab01c66
- IR35_preproc_main_ft.mat beb6c2dbea9a12ceeeaea0c2c1d9d92d626456923887026590b71f2aa43baa00
- IR37_preproc_main_ft.mat c37e71d43387a1be7f7ad2954f469272b960a1e40a1816255eb7337e570f006f
- IR39_preproc_main_ft.mat 0ab0d9b28e0b8d50ea5d773c80d64e4c988d50fece05a3de70b6ae05431823f1
- IR41_preproc_main_ft.mat ec3cce7ed373ca77e63b9cb550611ed342210c3b8576be6a0e139f8120b275d5
- IR48_preproc_main_ft.mat 718eaeb747e885eae0aee49db852074d8e9b2a72a70d26ab410c34f84e6bd7a9
- IR52_preproc_main_ft.mat 3eb5a71fd9d2a29640d6e0e9384cfb40209e40fb67317e99f56c460eb34904e0
- IR54_preproc_main_ft.mat d7a4431f43bc950b66ee120452fec1050326a041e3039cb0d027a4a977371df9
- IR57_preproc_main_ft.mat 18f030f2b4bca70ccb6170ca1744e6388625e8da0a08b914de8b2c646482ed29
- IR61_preproc_main_ft.mat eb4fb8198416c57cb391f41232655dcf1ed9325dcce89f23283138281a853f67
- IR65_preproc_main_ft.mat 56e3c6a5fdadb0a7329a966b10bcf8ff22d669952070b1a444a78f296de83f5a
- IR67_preproc_main_ft.mat 079df4dc30c405a037bbf732ddad6377dfd2d2aff325535505e7a327229f7c86
- IR68_preproc_main_ft.mat e2ff31b8aeac3353d575737f15a80ed60a6424bd96e58ed3bb03545eb36e5fde
- IR72_preproc_main_ft.mat 33e93ec11fc7442b4cb5bd1c1970258b4035878a0fd7d3881906619293158540
- IR74_preproc_main_ft.mat 2758e0c55b04b53d848a95e3e4eb3e1ddaf76936d05c364d4d4d4e65f468ef05
- IR79_preproc_main_ft.mat 805c9a2a1a7cd36ec4a677b3c8c60a3a7a2753ed409ef9b477b33a50530c37a0
- IR82_preproc_main_ft.mat 8755d99f4b2fa035cfef9d2e16ea1ed094a76dd0c0d83dc5007ae1c3c8cc4e92
- IR84_preproc_main_ft.mat 2f500ef805d3c197f9ef7edc7621e64aee10bffe151821229d1c9258fa9292d7
- IR85_preproc_main_ft.mat 1d5626f8686da1d868e458ddfcf51456633a876d2b9501c8d89ff8ca6c236905
- CP24/05_recon/CP24_elec_main_ft_mni_v_Dx_final.mat 1dc90bbd8296520443eaf1900311c889fe9a6371ab2926fea6667f726d57ddf3
- CP24/02_preproc/CP24_preproc_main_ft.mat fb7161b1046d1f6324db3c8250b69bb416f72bb5021e0fa3f1f94c8350d0a8d6
- IR57/05_recon/IR57_elec_main_ft_mni_v_Dx_final.mat 48371fc9b33c556138bc4cc560490dfb3ff42e7c135cb4c38fa44867b6b88876
- IR57/02_preproc/IR57_preproc_main_ft.mat 6189c89d0982a9036cec1c14e4d64cc549b24f0eaeb56c2e1732f1fc8df83975
- IR66/05_recon/IR66_elec_main_ft_mni_v_Dx_final.mat cdf1dd4526e46d68b96deff02475e6f2214acf6e70e3a4c79302aec0c83c02bb
- IR66/02_preproc/IR66_preproc_main_ft.mat a697e39965f43330ae9bc9b532d18351c7afb43ba074582e50c424e07f4342b5
- IR67/05_recon/IR67_elec_main_ft_mni_v_Dx_final.mat cd6edacef98752f700f61a5d3da67e55853efa2dce64dbe1f9d35ec00f33b536
- IR67/02_preproc/IR67_preproc_main_ft.mat d782e5f20482a4c8890e6d74c2f3f43cc5719be97aee785ebe8f617f40ad019d
- IR68/05_recon/IR68_elec_main_ft_mni_v_Dx_final.mat 67d9f33350cb1c4c259d6513b898db62b4d8cd301ba1578d461b86cf8a1c46c0
- IR68/02_preproc/IR68_preproc_main_ft.mat 9bb5a7513b902b9411999714fafc20250553f93679fc5aa4259eb33329f75305
- IR74/05_recon/IR74_elec_main_ft_mni_v_Dx_final.mat 9f641a0e559a73e8fe3e6a0df7aff947a6eb6cae551354b3fa366807bd2cfe07
- IR74/02_preproc/IR74_preproc_main_ft.mat 587c9a380da130096248a6f5962ad2ef2a0d05937394099e1b53ea2dc70d8e01
- IR84/05_recon/IR84_elec_main_ft_mni_v_Dx_final.mat 51e5d14bccc426e7a9ee7d3b6d0bed004e39481099178b61c2685cdd09404909
- IR84/02_preproc/IR84_preproc_main_ft.mat 032aff75962a8311a5a227742cd85d4da5b2a1f908ec90b38d6b1c01d8fb0c43
- IR85/05_recon/IR85_elec_main_ft_mni_v_Dx_final.mat 4ad13c13c4ee523053bb5457b21493232aed844f0a1eb884bc47384fd4b55a0c
- IR85/02_preproc/IR85_preproc_main_ft.mat 2df5a4f80edfe06297740763f960e49845d48b32f44981c4874a30f7e3677f7e
- IR87/05_recon/IR87_elec_main_ft_mni_v_Dx_final.mat c57c73f76471209efeba06e051edf992f16d0f958e199184c9e45770cb4cf910
- IR87/02_preproc/IR87_preproc_main_ft.mat f5b75252a77b195b09dc5a1f86d3bd5a7c168156cb974e5948324eb9389dcbe9
- IR94/05_recon/IR94_elec_main_ft_mni_v_Dx_final.mat e082727d2043033ac50f8b9395623cf1cf97e22d4919a3f4135a353230928517
- IR94/02_preproc/IR94_preproc_main_ft.mat bfa0b3216923fe55c6aa73ff055cf67ed6be88405e3379a80ed329b904f871b2

**Coverage**: 23 of 23 recordings (1768 of 1768 channels.tsv rows, all changed), 23 of 23 release files, 10 of 10
participants of the related release (elec and preprocessed files).

Reproduce: `python code/receipts/2026-10-29_units-na-all-files.py <nm000625 root> <nm000625 git clone>
<Zenodo 15795023 dir> <asymmetric_RPE_paper_data dir>`, with the clone at the data commit (Slurm job 14043436,
Python 3.12.15, numpy 2.5.4, h5py 3.16.0).
