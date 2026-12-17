from functools import lru_cache

from ..config import GPU_LAYERS, MODELS_DIR

MODEL_PATH = MODELS_DIR / "mistral-7b-instruct-v0.2.Q4_K_M.gguf"


@lru_cache(maxsize=1)
def load_llm():
    """Loads the model the first time it is needed, then reuses it."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Download the model and save it as {MODEL_PATH}")

    from ctransformers import AutoModelForCausalLM

    return AutoModelForCausalLM.from_pretrained(
        str(MODEL_PATH), model_type="mistral", context_length=4096, gpu_layers=GPU_LAYERS
    )


def generate(prompt: str, **options) -> str:
    return load_llm()(f"[INST] {prompt.strip()} [/INST]", **options).strip()
