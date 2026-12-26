# Conversion code

## Shipped helpers and provenance (close-out, 3 Nov 2026)

Conversion scripts: `code/convert_hoy.py`.

Files added in this commit, copied from the campaign harness (origin paths: `W` = `<PATH_TO_DATA>` on Voyager, `P` = `projects/ieeg-nemar-handoff` in the campaign workspace):

| file | origin | sha256 | why |
|---|---|---|---|
| `code/bv.py` | `P/harness/unlock400/bv.py` | `40ee433c415267d39a69f4a99f032431d5c40d9c5c24fe06791de55144ef515b` | imported by `code/convert_hoy.py` |

The helper copies are the harness versions as of 3 Nov 2026. A helper may have been edited after this dataset was converted; the dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `h5py`, `numpy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

`PATHS.md` lists the path placeholder in `convert_hoy.py` and what to use instead. After the conversion, `convert_hoy.py` was edited to replace those paths, to key the ECoG probe table by `sub-` label, to leave header comments empty and to write the current title and dataset type.
