"""Dribble AI - Hugging Face Hub Integration for scikit-learn models.

Push trained sklearn models to HF Hub using skops, and download them back.
This enables model versioning, sharing, and remote storage.

Usage:
  # Push after training
  python -m ml.hf_hub --push

  # Download models from Hub
  python -m ml.hf_hub --pull
"""

import os
import sys
import logging
import argparse
import json
from pathlib import Path

import joblib
from huggingface_hub import HfApi, hf_hub_download, create_repo, login
from skops import io as sio
from skops import card

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# ─── Configuration ───────────────────────────────────────
MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
REPO_ID = "dribble-ai/sklearn-placement-models"  # Hugging Face repo

MODELS = {
    "rf_placement.pkl": {
        "task": "tabular-regression",
        "title": "Placement Probability Predictor",
        "description": "Random Forest Regressor trained on student engagement data to predict campus placement probability (5-98%).",
        "algorithm": "RandomForestRegressor",
        "features": 10,
    },
    "iforest_drift.pkl": {
        "task": "tabular-classification",
        "title": "Student Drift Anomaly Detector",
        "description": "Isolation Forest trained to detect anomalous student engagement patterns indicating learning drift.",
        "algorithm": "IsolationForest",
        "features": 15,
    },
    "kmeans_peers.pkl": {
        "task": "tabular-classification",
        "title": "Peer Cluster Classifier",
        "description": "K-Means clustering model that groups students into at-risk, on-track, or excelling peer clusters.",
        "algorithm": "KMeans",
        "features": 25,
    },
}


def generate_model_card(model_name: str, model_info: dict, bundle: dict) -> str:
    """Generate a Hugging Face model card (README.md content)."""
    features = bundle.get("features", [])
    feature_list = "\n".join(f"  - `{f}`" for f in features) if isinstance(features, list) else f"  - {features} features"

    importances_section = ""
    if "importances" in bundle:
        sorted_imp = sorted(bundle["importances"].items(), key=lambda x: x[1], reverse=True)
        imp_rows = "\n".join(f"| {name} | {imp:.4f} |" for name, imp in sorted_imp)
        importances_section = f"""
## Feature Importance

| Feature | Importance |
|---|---|
{imp_rows}
"""

    label_section = ""
    if "label_map" in bundle:
        label_rows = "\n".join(f"| {k} | {v} |" for k, v in bundle["label_map"].items())
        label_section = f"""
## Cluster Labels

| Cluster ID | Label |
|---|---|
{label_rows}
"""

    return f"""---
library_name: sklearn
pipeline_tag: {model_info['task']}
tags:
  - sklearn
  - scikit-learn
  - {model_info['algorithm'].lower()}
  - dribble-ai
  - placement-prediction
  - student-analytics
---

# {model_info['title']}

> Part of the **Dribble AI** multi-agent placement readiness platform.

## Description

{model_info['description']}

## Model Details

- **Algorithm**: `{model_info['algorithm']}`
- **Library**: scikit-learn
- **Serialization**: joblib (`.pkl`)
- **Input Features**: {model_info['features']}

### Features
{feature_list}
{importances_section}{label_section}
## Usage

```python
import joblib
from huggingface_hub import hf_hub_download

# Download model
path = hf_hub_download(
    repo_id="{REPO_ID}",
    filename="{model_name}"
)
bundle = joblib.load(path)
model = bundle["model"]

# Predict
import numpy as np
features = np.array([[...]])  # shape (1, {model_info['features']})
prediction = model.predict(features)
```

## Training

Trained on synthetic student engagement data (5 seed users × 90 days, augmented to 100+ samples).

```bash
cd backend
python -m ml.train_models
python -m ml.hf_hub --push
```
"""


def push_to_hub(token: str = None):
    """Push all trained models to Hugging Face Hub."""
    api = HfApi()

    if token:
        login(token=token)

    # Create repo if it doesn't exist
    try:
        create_repo(repo_id=REPO_ID, repo_type="model", exist_ok=True)
        logger.info(f"✅ Repo ready: https://huggingface.co/{REPO_ID}")
    except Exception as e:
        logger.warning(f"Repo creation note: {e}")

    for model_name, model_info in MODELS.items():
        model_path = os.path.join(MODEL_DIR, model_name)
        if not os.path.exists(model_path):
            logger.warning(f"⚠️  Skipping {model_name} — not found at {model_path}")
            continue

        # Load bundle for model card generation
        bundle = joblib.load(model_path)

        # Generate model card
        readme_content = generate_model_card(model_name, model_info, bundle)

        # Upload model file
        api.upload_file(
            path_or_fileobj=model_path,
            path_in_repo=model_name,
            repo_id=REPO_ID,
            repo_type="model",
        )
        logger.info(f"✅ Uploaded: {model_name}")

        # Upload model card as per-model README
        card_path = os.path.join(MODEL_DIR, f"{model_name.replace('.pkl', '')}_card.md")
        with open(card_path, "w", encoding="utf-8") as f:
            f.write(readme_content)

        api.upload_file(
            path_or_fileobj=card_path,
            path_in_repo=f"{model_name.replace('.pkl', '')}_README.md",
            repo_id=REPO_ID,
            repo_type="model",
        )
        logger.info(f"✅ Uploaded card: {model_name}")

    # Upload main README
    main_readme = f"""---
library_name: sklearn
tags:
  - sklearn
  - dribble-ai
  - multi-model
---

# Dribble AI — sklearn Models 🤖

This repository contains 3 scikit-learn models for the Dribble AI placement readiness platform.

| Model | Algorithm | Purpose |
|---|---|---|
| `rf_placement.pkl` | Random Forest | Placement probability prediction |
| `iforest_drift.pkl` | Isolation Forest | Learning drift anomaly detection |
| `kmeans_peers.pkl` | K-Means (k=3) | Peer clustering (at-risk / on-track / excelling) |

## Quick Start

```python
import joblib
from huggingface_hub import hf_hub_download

model_path = hf_hub_download(repo_id="{REPO_ID}", filename="rf_placement.pkl")
bundle = joblib.load(model_path)
model = bundle["model"]
prediction = model.predict(features)
```
"""
    readme_path = os.path.join(MODEL_DIR, "HF_README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(main_readme)

    api.upload_file(
        path_or_fileobj=readme_path,
        path_in_repo="README.md",
        repo_id=REPO_ID,
        repo_type="model",
    )
    logger.info(f"\n🤗 All models pushed to: https://huggingface.co/{REPO_ID}")


def download_from_hub(token: str = None):
    """Download all models from Hugging Face Hub to local models/ directory."""
    os.makedirs(MODEL_DIR, exist_ok=True)

    if token:
        login(token=token)

    for model_name in MODELS:
        try:
            downloaded_path = hf_hub_download(
                repo_id=REPO_ID,
                filename=model_name,
                local_dir=MODEL_DIR,
                token=token,
            )
            logger.info(f"✅ Downloaded: {model_name} → {downloaded_path}")
        except Exception as e:
            logger.error(f"❌ Failed to download {model_name}: {e}")

    logger.info(f"\n🤗 Models downloaded to: {MODEL_DIR}")


def download_single_model(model_name: str, token: str = None) -> str:
    """Download a single model from HF Hub. Returns local path or None."""
    try:
        os.makedirs(MODEL_DIR, exist_ok=True)
        downloaded_path = hf_hub_download(
            repo_id=REPO_ID,
            filename=model_name,
            local_dir=MODEL_DIR,
            token=token,
        )
        logger.info(f"[HF] Downloaded {model_name} from Hub")
        return downloaded_path
    except Exception as e:
        logger.warning(f"[HF] Could not download {model_name}: {e}")
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dribble AI - HF Hub Model Manager")
    parser.add_argument("--push", action="store_true", help="Push models to HF Hub")
    parser.add_argument("--pull", action="store_true", help="Pull models from HF Hub")
    parser.add_argument("--token", type=str, help="HF access token (or set HF_TOKEN env var)")
    args = parser.parse_args()

    token = args.token or os.environ.get("HF_TOKEN")

    if args.push:
        push_to_hub(token=token)
    elif args.pull:
        download_from_hub(token=token)
    else:
        parser.print_help()
