"""Dribble AI - ML Model Loader.

Centralized model loading with HF Hub fallback.
Agents import `load_model("rf_placement.pkl")` instead of duplicating loading logic.
"""

import os
import logging
import joblib

logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")


def load_model(model_filename: str) -> dict:
    """Load a model bundle. Tries local first, then Hugging Face Hub.
    
    Args:
        model_filename: e.g. "rf_placement.pkl"
    
    Returns:
        dict with "model" key and metadata, or None if not found.
    """
    local_path = os.path.join(MODEL_DIR, model_filename)

    # 1. Try local
    if os.path.exists(local_path):
        bundle = joblib.load(local_path)
        logger.info(f"[ML] Loaded {model_filename} from local disk")
        return bundle

    # 2. Try Hugging Face Hub
    try:
        from ml.hf_hub import download_single_model
        downloaded = download_single_model(model_filename)
        if downloaded:
            bundle = joblib.load(downloaded)
            logger.info(f"[ML] Loaded {model_filename} from Hugging Face Hub 🤗")
            return bundle
    except Exception as e:
        logger.warning(f"[ML] HF Hub download failed for {model_filename}: {e}")

    logger.warning(f"[ML] Model {model_filename} not available (local or HF Hub)")
    return None
