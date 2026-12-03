# Compact protein language model adaptation on PEER

Code and executed notebooks for an ablation study of side networks on a compact protein language model.
ESM-2 (150M) is adapted with LoRA, and a small side network reads the hidden states after layers 1, 10, 20 and 30.
Four side networks are compared on four tasks from the PEER benchmark: β-lactamase activity (mutation effect),
fold classification, subcellular localization and binary localization.

## Models

| Model | Wiring | Operator | Notebook | Name used inside the notebook |
|---|---|---|---|---|
| **Ladder-BiLSTM** (reference) | two chains, gated and normalized | BiLSTM, 2 × 32 units | `05_ladder_bilstm.ipynb` | `ladderlstm` |
| Ladder-CNN | two chains, gated and normalized | convolution over 5 residues | `04_ladder_cnn.ipynb` | `ladderconv` |
| Stream-BiLSTM | one stream | BiLSTM, 2 × 32 units | `07_stream_bilstm.ipynb` | `stream-lstm` |
| Stream-CNN | one stream | convolution over 5 residues | `06_stream_cnn.ipynb` | `stream-cnn` |

All four use ESM-2 150M with LoRA (r = 8, α = 16, on the query, key and value projections of all 30 layers)
and project each tapped layer from 640 to 64 features.

## Results

Test scores, seed 0, copied from the saved output of each notebook.
β-lactamase is Spearman ρ; Fold, Subcellular and Binary are accuracy (%).

| Notebook | Model | β-lactamase | Fold | Subcellular | Binary |
|---|---|---|---|---|---|
| 02 | ESM-2 150M + LoRA, 2 epochs | 0.7737 | 29.81 | 78.72 | 92.74 |
| 03 | ESM-2 650M + LoRA, 2 epochs | 0.8157 | 32.17 | – | – |
| 04 | Ladder-CNN | 0.8633 | 33.43 | 80.60 | 90.79 |
| 05 | **Ladder-BiLSTM** | 0.8549 | 31.06 | 80.20 | 92.74 |
| 06 | Stream-CNN | 0.7898 | 31.62 | 79.48 | 92.68 |
| 07 | Stream-BiLSTM | 0.8291 | 35.10 | 78.72 | 92.40 |

- Notebook 03 was stopped by hand after β-lactamase and Fold.
- Ladder-CNN ran with emulated bfloat16 arithmetic, while 05 to 07 used float16 with loss scaling.
  A difference between Ladder-CNN and another model therefore mixes architecture with numeric precision.

### Controls (notebook 08, β-lactamase, 6 epochs, seed 0)

| Control | Trainable parameters | Test ρ | Result file |
|---|---|---|---|
| LoRA on the backbone, final layer averaged, wider head | 1,332,481 | 0.8330 | `results/controls/lora-beta_lactamase-s0.json` |
| Frozen backbone, side network on layers 5, 10, 15, 20, 25, 30 | 324,871 | 0.4897 | `results/controls/lst-beta_lactamase-s0.json` |

### Preliminary study (notebook 01)

ESM-2 8M and 35M with LoRA, each task trained alone and with residue-contact and/or secondary-structure
prediction as auxiliary tasks: 2 backbones × 4 settings × 4 tasks × 3 seeds = 96 runs.
Every run is saved in `results/preliminary/`. Mean test scores of the single-task runs (3 seeds):

| Backbone | β-lactamase | Fold | Subcellular | Binary |
|---|---|---|---|---|
| ESM-2 8M | 0.3131 | 22.89 | 67.04 | 89.02 |
| ESM-2 35M | 0.4350 | 25.63 | 73.37 | 90.68 |

## Repository layout

```
notebooks/   executed notebooks; code and outputs are kept as they ran
src/         download_data.py (PEER data with checksums), run_track.py (runs notebook 01 as a script)
results/     per-run result files for the preliminary study and the controls
data/        README only; the data are downloaded, not stored
```

## Running

1. Install the environment with [uv](https://docs.astral.sh/uv/): `uv sync`
2. Download the data: see [data/README.md](data/README.md).
3. Run a notebook.
   - **01 to 03 and 08** ran on a local RTX 3060 Ti (8 GB). They read `data/` one folder above `notebooks/`.
     Notebook 01 can also be run as a script: `python src/run_track.py esm8m` (or `esm35m`).
   - **04 to 07** ran on Kaggle (one T4 GPU). Upload the notebook, attach the PEER data as a Kaggle dataset,
     select a T4 GPU and run all cells.

## References

- M. Xu et al., "PEER: A Comprehensive and Multi-Task Benchmark for Protein Sequence Understanding," NeurIPS Datasets and Benchmarks, 2022. https://github.com/DeepGraphLearning/PEER_Benchmark
- Z. Lin et al., "Evolutionary-scale prediction of atomic-level protein structure with a language model," Science, 2023 (ESM-2). https://github.com/facebookresearch/esm
- E. J. Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models," ICLR, 2022.
