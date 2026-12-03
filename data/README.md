# Data

The PEER data are not stored in this repository. Download them from the original sources:

```bash
python src/download_data.py --only beta_lactamase fold subcellular_localization binary_localization
```

This writes one folder per task under `data/` and a `data/manifest.json` with the checksums.
The script checks each archive against its MD5 (listed below for the four main tasks).

Notebook 01 also uses two auxiliary tasks (residue contacts and secondary structure):

```bash
python src/download_data.py --only proteinnet secondary_structure
```

| Task | Archive | MD5 | Original source |
|---|---|---|---|
| β-lactamase activity (regression, Spearman ρ) | https://miladeepgraphlearningproteindata.s3.us-east-2.amazonaws.com/peerdata/beta_lactamase.tar.gz | `65766a3969cc0e94b101d4063d204ba4` | Envision mutational scan |
| Fold classification (1,195 classes, accuracy) | http://s3.amazonaws.com/songlabdata/proteindata/data_pytorch/remote_homology.tar.gz | `1d687bdeb9e3866f77504d6079eed00a` | DeepSF / SCOP 1.75 (TAPE) |
| Subcellular localization (10 classes, accuracy) | https://miladeepgraphlearningproteindata.s3.us-east-2.amazonaws.com/peerdata/subcellular_localization.tar.gz | `37cb6138b8d4603512530458b7c8a77d` | DeepLoc |
| Binary localization (2 classes, accuracy) | https://miladeepgraphlearningproteindata.s3.us-east-2.amazonaws.com/peerdata/subcellular_localization_2.tar.gz | `5d2309bf1c0c2aed450102578e434f4e` | DeepLoc |

| Task | Train | Valid | Test |
|---|---|---|---|
| β-lactamase | 4,158 | 520 | 520 |
| Fold (test = `test_fold_holdout`) | 12,312 | 736 | 718 |
| Subcellular localization | 8,420 | 2,811 | 2,773 |
| Binary localization | 5,184 | 1,729 | 1,749 |

Each LMDB record is a pickled dictionary. The sequence is in `primary` and the label is in
`scaled_effect1` (β-lactamase), `fold_label` (Fold) or `localization` (both localization tasks).

For the Kaggle notebooks (04 to 07), upload the four task folders as one Kaggle dataset.
The notebooks find it under `/kaggle/input` by themselves.
