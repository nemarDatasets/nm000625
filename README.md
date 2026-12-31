[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000625-blue)](https://doi.org/10.82901/nemar.nm000625)

# PRJ_Stroop Data: intracranial EEG (ECoG and SEEG) of 23 patients with epilepsy during a Stroop task

## Overview

This is a derivative BIDS dataset of preprocessed human intracranial EEG (iEEG). It holds 23 continuous recordings, one from
each of 23 patients with epilepsy who performed a color-word Stroop task (`task-stroop`). There are 1,768 channels (331
ECoG and 1,437 SEEG) and 7.097 hours of signal. The data accompany Khan, Hoy et al. (2025), "Neural dynamics of proactive
and reactive cognitive control in medial and lateral prefrontal cortex", iScience.

## Source

- Data: Zenodo record 15795023, "PRJ_Stroop Data", by Colin W. Hoy and Anas Khan.
  https://zenodo.org/records/15795023 (doi:10.5281/zenodo.15795023), licence CC-BY-4.0.
- Paper: https://doi.org/10.1016/j.isci.2025.113375
- Authors' analysis code: https://github.com/bentleylab/PRJ_Stroop

All 23 files of the Zenodo record were converted, one per participant. The original MATLAB files are not copied here.

## Participants and task

The paper reports 31 patients recorded at the University of California Irvine Medical Center and California Pacific Medical
Center, of whom 23 were available for analysis. Patients named the ink color of the words "BLUE", "RED" and "GREEN" or of
"XXXX". Trials were congruent, neutral or incongruent, and the proportion of congruent trials varied between blocks.
Electrode placement was decided on clinical grounds only.

Seven of the 23 participants also took part in a different task that the authors released as Zenodo record 10023443 (Hoy et
al., 2023). Do not count the participants of the two Zenodo records as distinct people.

## Recording and preprocessing

The paper describes acquisition with a 256-channel Nihon Kohden Neurofax EEG-1200 system, sampled at 500, 1000 or 5000 Hz.
The released files are sampled at 1000 Hz (21 recordings) or 500 Hz (2 recordings).

The signals were preprocessed by the authors before release; unprocessed recordings are not available. The settings below
come from the paper and from the authors' `main_ft` pipeline, whose output file name matches the released files:

- high-pass filter at 0.5 Hz; the paper gives a 0.5-250 Hz band, and the pipeline sets the low-pass at 300 Hz;
- re-referencing: neighbouring bipolar pairs for SEEG, common average for ECoG;
- band-stop filters, 2 Hz wide, at 60 Hz and its harmonics. The exact bands are in `SoftwareFilters` of each `_ieeg.json`,
  which lists only this step because it is the one stored in the released files;
- resampling. The paper reports analysis at 500 Hz, but most released files are at 1000 Hz.

The conversion (`code/convert_hoy.py`) stored the released values as 32-bit floats and applied no further processing.

## Files

- `sub-01/ieeg/` to `sub-23/ieeg/`: the BrainVision recording (`.vhdr`, `.eeg`, `.vmrk`), `_ieeg.json`, `_channels.tsv`,
  `_electrodes.tsv` and `_coordsystem.json`.
- `derivatives/neuralreport/`: automated signal quality report.
- `code/`: conversion scripts and check notes.

The number of channels differs between recordings. `participants.tsv` gives the channel count and duration of each one; the count is
the number of rows in its `_channels.tsv`.

## Limitations

- **Events:** the release has no event markers or trial timing, so there are no `events.tsv` files. The `.vmrk` files hold
  only the start-of-recording marker.
- **Coordinates:** the release has no contact positions, so the coordinates in `_electrodes.tsv` are `n/a`.
- **Regions:** the paper analyzes electrodes in dorsomedial and dorsolateral prefrontal cortex. The tables here do not mark which
  channels these are.
- **Units:** the release does not state a unit, so `_channels.tsv` and the `.vhdr` headers both give `n/a`. The values are
  not on one scale: in sub-16, sub-21 and sub-22 they are about a million times smaller than in the other 20 recordings.
  Normalise each recording before comparing amplitudes.
- **Channel types:** the release does not state them. They come from the probe types in the authors' code. All channels of
  sub-01, sub-05 and sub-10 and most channels of sub-07 are ECoG; the rest are SEEG. `_channels.tsv` gives the type of each channel.

## Privacy

Participants are identified only by `sub-` labels. The `[Comment]` section of all 23 `.vhdr` headers is empty. Earlier versions
of these headers carried a source note with the surnames of the dataset authors, Hoy and Khan; those are not participant names.

## Ethics

The approval statement for this Stroop study is in Colin W. Hoy's dissertation (University of California, Berkeley, 2021,
page 69, https://escholarship.org/uc/item/9132c4dr), written when the study had 17 patients:

"Patients were observed in the hospital for approximately a week, and those willing to participate performed a color-word Stroop behavioral task during breaks in their clinical treatment and after informed consent was obtained according to experimental protocols approved by the University of California, Berkeley, University of California, Irvine, and California Pacific Medical Center Committees on Human Research."

## Licence and citation

The data are shared under CC-BY-4.0, the licence of the Zenodo record. Please cite the dataset
(https://doi.org/10.5281/zenodo.15795023) and the paper (https://doi.org/10.1016/j.isci.2025.113375).
