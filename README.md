# HRD / WSI Pipelines (CLAM + CellViT Utilities)

This repository contains workflows and utilities for HRD-related experiments on whole-slide images (WSI). Core code and runnable steps live under `src/`, and analysis notebooks live under `docs/`.

## Repository Layout

- `src/CLAM/`: CLAM codebase (training, inference, heatmaps, feature extraction)
- `src/hrd/`: HRD workflows (shell entrypoints) and small utilities
- `src/cellvit/`: CellViT-related utilities (Python entrypoints)
- `docs/`: analysis notebooks
- `data/`: example data products (lists, label CSVs, analysis tables)

## Setup

### Option A: Conda (recommended for OpenSlide)

```bash
conda env create -f src/CLAM/env.yml
conda activate clam_latest
```

## Runtime Environments

- This repository does not ship Docker images. The pipelines were executed in local Docker/conda setups.
- HRD / CLAM (`src/hrd`, `src/CLAM`): tested in a local Docker container with conda environment `clam_latest` (created from `src/CLAM/env.yml`)
- CellViT utilities (`src/cellvit`): executed in a local CellViT++ Docker container; record the image digest and upstream commit/tag for strict reproducibility

### CellViT / CellViT++

- Upstream reference: https://github.com/TIO-IKIM/CellViT
- Note: the upstream CellViT repository is superseded by CellViT++. This project does not vendor the full upstream code; `src/cellvit` contains only thin utilities used for downstream processing.
- Configuration: default parameters (no custom tuning). For strict reproducibility, record the exact CellViT++ commit/tag you used (and the image digest if you build your own container).

### CLAM

- Upstream reference: https://github.com/mahmoodlab/CLAM
- This repository includes a local copy under `src/CLAM` and related HRD entrypoints under `src/hrd`.
- Follow the upstream license and usage terms (CLAM is released under GPLv3 for non-commercial academic purposes).

### Option B: pip

```bash
python -m pip install -r requirements.txt
```

Note: on Linux you may still need system OpenSlide libraries installed (e.g., via conda or OS packages) for `openslide-python` to work.

## Quick Start (examples)

These scripts assume you have data prepared under `workdir/` (or set `WORKDIR`).

```bash
export WORKDIR=/path/to/workdir
```

Example HRD workflow steps:

```bash
bash src/hrd/00_raw_slide_path.sh
bash src/hrd/01_create_patches_fp_multicancer.sh
bash src/hrd/02_extract_features_fp_multicancer.sh
bash src/hrd/03_create_splits_HRDState_byCaseID.sh
bash src/hrd/04_main_HRDState_byCaseID_BRCA.sh
```

## Notebooks

Open notebooks under `docs/` with Jupyter Lab/Notebook. They are kept as standard `.ipynb` files to make results easy to reproduce.
