import warnings
from pathlib import Path
from typing import Any

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from src.shared.config.settings import Settings


class QwenModelStore:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._local_path = Path(settings.qwen_local_dir)

    def load(self) -> tuple[Any, Any, str]:
        self._local_path.mkdir(parents=True, exist_ok=True)
        source = (
            self._local_path
            if self._has_local_model()
            else self._settings.qwen_model_name
        )
        tokenizer, model, device = self._load_from_source(source)

        if source == self._settings.qwen_model_name:
            tokenizer.save_pretrained(self._local_path)
            model.save_pretrained(self._local_path)

        return tokenizer, model, device

    def _has_local_model(self) -> bool:
        return (self._local_path / "config.json").exists() and (
            self._local_path / "tokenizer_config.json"
        ).exists()

    def _load_from_source(self, source: str | Path) -> tuple[Any, Any, str]:
        source_name = str(source)
        tokenizer = AutoTokenizer.from_pretrained(source_name, trust_remote_code=True)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        model: Any

        if torch.cuda.is_available():
            device = "cuda"
            model_kwargs: dict[str, Any] = {
                "trust_remote_code": True,
                "device_map": "auto",
            }
            if self._settings.use_4bit_quantization:
                model_kwargs["quantization_config"] = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_compute_dtype=torch.float16,
                )
            else:
                model_kwargs["torch_dtype"] = torch.float16

            model = AutoModelForCausalLM.from_pretrained(source_name, **model_kwargs)
        elif torch.backends.mps.is_available():
            device = "mps"
            model = AutoModelForCausalLM.from_pretrained(
                source_name,
                trust_remote_code=True,
                torch_dtype=torch.float16,
            )
            model = model.to(device)
        else:
            device = "cpu"
            model = AutoModelForCausalLM.from_pretrained(
                source_name,
                trust_remote_code=True,
                torch_dtype=torch.float32,
            )
            model = model.to(device)
            warnings.warn(
                "No GPU detected. The model will run on CPU, which may be very slow. Consider using a machine with a compatible NVIDIA GPU for better performance."
            )

        return tokenizer, model, device
