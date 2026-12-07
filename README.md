# NEXO Research campaigns

Code and data products for the analyses listed at [nexoresearch.org](https://nexoresearch.org). One folder per analysis.

| Folder | Subject | Status | DOI |
|---|---|---|---|
| [`cmb-hawking`](campaigns/cmb-hawking/CAMPAIGN.md) | Large-angle anomalies and Hawking points in the Planck PR3 maps | Finished | [10.5281/zenodo.24908847](https://doi.org/10.5281/zenodo.24908847) |
| [`m31-gaia-dr4`](campaigns/m31-gaia-dr4/CAMPAIGN.md) | The proper motion of M31 from Gaia DR4 blue supergiants | Finished | [10.5281/zenodo.24914787](https://doi.org/10.5281/zenodo.24914787) |
| [`camb-next`](campaigns/camb-next/CAMPAIGN.md) | CAMB Next 0.3.1.dev1: verifiable CAMB runs, checked against CLASS | Finished | [10.5281/zenodo.24914948](https://doi.org/10.5281/zenodo.24914948) |

## Inside each folder

- `CAMPAIGN.md` is the place to start: what was tested, with which data, how to run it and what came out.
- `REPRODUCTION.md` lists what I reran on a clean install, with software versions.
- `README.md` describes the files one by one.
- `MANIFEST.sha256` has the checksum of every file.

The analysis plan of each campaign was written before the run. The plan and its SHA-256 are in the folder.

Planck maps and other large public data sets are not copied here. The scripts read their location from an environment variable, and `CAMPAIGN.md` says where to download them.

## Licence

Code is under MIT. Derived data, figures and text are under CC BY 4.0. Third-party products keep their own terms. To cite a campaign, use its DOI and the `CITATION.cff` in its folder.

Dener Pereira, NEXO Research Institute  
phys@denerpereira.com.br · ORCID [0009-0005-0076-9797](https://orcid.org/0009-0005-0076-9797)
