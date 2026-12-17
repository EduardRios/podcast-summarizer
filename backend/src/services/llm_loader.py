# backend/src/services/llm_loader.py
from pathlib import Path
from ctransformers import AutoModelForCausalLM
from ..config import MODELS_DIR

# =====================================================================================
# SHARED LLM LOADER
# =====================================================================================

# 1) Define the path for the main local model.
MODEL_FILENAME = "mistral-7b-instruct-v0.2.Q4_K_M.gguf"
MODEL_PATH = MODELS_DIR / MODEL_FILENAME

# 2) Global variable to hold the loaded model
llm = None

def load_llm_model():
    """Loads the CTransformers model into memory and returns it."""
    global llm
    if llm is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model not found at {MODEL_PATH}. "
                f"Please download the model '{MODEL_FILENAME}' and place it in the '{MODELS_DIR}' directory."
            )

        # To leverage your GPU, you can set the 'gpu_layers' parameter.
        # A value of > 0 will offload layers to the GPU. Adjust based on your VRAM.
        llm = AutoModelForCausalLM.from_pretrained(
            MODEL_PATH.as_posix(),
            model_type="mistral",
            context_length=4000,
            gpu_layers=25,  # Your current setting
        )
    return llm

# Load the model on startup so it's ready for use by other modules.
load_llm_model()
