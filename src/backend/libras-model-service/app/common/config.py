# app/common/config.py
from pathlib import Path
from .enums import Language

BASE_DIR = Path(__file__).resolve().parents[1]  # diretório app/
WEIGHTS_BASE_DIR = BASE_DIR.parent / "weights"  # ../weights

MODEL_CONFIG = {
    Language.PT_BR: {
        "weights_dir": str(WEIGHTS_BASE_DIR / "pt-br"),
        "model_name": "modelo_libras_cnn.h5",
        "label_encoder_name": "label_encoder_libras.pkl",
    },
    Language.EN_US: {
        "weights_dir": str(WEIGHTS_BASE_DIR / "en-us"),
        "model_name": "modelo_sign_en_cnn.h5",
        "label_encoder_name": "label_encoder_sign_en.pkl",
    },
}
