import re
from typing import Any

import anyio
import torch

from src.domain.model.entities import Action, Cause
from src.domain.ports.summarizer import SummarizerPort
from src.infrastructure.summarization.model_store import QwenModelStore
from src.infrastructure.summarization.text_builder import (
    build_action_source_text,
    build_cause_source_text,
    normalize_text,
    tokenize_words,
)
from src.shared.config.settings import Settings


def build_summary_prompt(
    text: str,
    case_type: str,
    target_style: str = "breve",
) -> list[dict[str, str]]:
    """
    Construye el prompt en formato de mensajes para Qwen3.
    Qwen3 es un modelo causal de instrucción que espera el formato
    chat con roles system/user, aplicado vía apply_chat_template.
    """
    if case_type not in {"causa", "accion"}:
        raise ValueError("case_type debe ser 'causa' o 'accion'.")

    case_label = "causa solidaria" if case_type == "causa" else "acción solidaria"
    clean = normalize_text(text)

    return [
        {
            "role": "system",
            "content": (
                "Eres un asistente experto en redacción de resúmenes en español. "
                "Genera resúmenes concisos, claros y en español neutro. "
                "No inventes información que no esté en el texto. "
                "No incluyas listas, viñetas ni metacomentarios sobre el resumen. "
                "Responde directamente con el resumen final y no muestres razonamiento interno."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Resume en español el siguiente texto sobre una {case_label}. "
                f"El resumen debe ser {target_style} (máximo 3 oraciones) y capturar "
                f"los puntos esenciales sin copiar frases literales. Devuelve solo el resumen final, "
                f"sin etiquetas de razonamiento ni explicaciones adicionales:\n\n{clean}"
            ),
        },
    ]


def instruction_summary_qwen3(
    text: str,
    case_type: str,
    tokenizer: Any,
    model: Any,
    device: str,
    max_new_tokens: int,
    target_style: str = "breve",
) -> str:
    """Genera un resumen abstractivo con Qwen3 en modo no-thinking."""
    messages = build_summary_prompt(text, case_type, target_style=target_style)

    try:
        formatted = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        formatted = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

    model_inputs = tokenizer([formatted], return_tensors="pt")
    if device != "cpu":
        model_inputs = model_inputs.to(device)

    with torch.no_grad():
        generated_ids = model.generate(
            **model_inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            repetition_penalty=1.05,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )

    input_len = model_inputs.input_ids.shape[1]
    output_ids = generated_ids[0][input_len:].tolist()
    result = tokenizer.decode(output_ids, skip_special_tokens=True).strip()
    return QwenSummarizer._clean_model_output(result)


class QwenSummarizer(SummarizerPort):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model_store = QwenModelStore(settings)
        self._tokenizer: Any | None = None
        self._model: Any | None = None
        self._device: str | None = None

    def warm_up(self) -> None:
        self._ensure_model_loaded()

    async def summarize_cause(self, cause: Cause) -> str:
        source = build_cause_source_text(
            cause,
            max_words=self._settings.max_source_words,
        )
        return await anyio.to_thread.run_sync(self._summarize_sync, source, "causa")

    async def summarize_action(self, action: Action) -> str:
        source = build_action_source_text(
            action,
            max_words=self._settings.max_source_words,
        )
        return await anyio.to_thread.run_sync(self._summarize_sync, source, "accion")

    def _ensure_model_loaded(self) -> None:
        if (
            self._tokenizer is not None
            and self._model is not None
            and self._device is not None
        ):
            return

        tokenizer, model, device = self._model_store.load()
        self._tokenizer = tokenizer
        self._model = model
        self._device = device

        if hasattr(self._model, "eval"):
            self._model.eval()

    def _summarize_sync(self, text: str, case_type: str) -> str:
        self._ensure_model_loaded()
        if self._tokenizer is None or self._model is None or self._device is None:
            return "No se pudo inicializar el generador de resúmenes."

        if len(tokenize_words(text)) < 12:
            return "Texto insuficiente para generar un resumen fiable."

        return instruction_summary_qwen3(
            text=self._truncate_input_for_model(text),
            case_type=case_type,
            tokenizer=self._tokenizer,
            model=self._model,
            device=self._device,
            max_new_tokens=self._settings.max_new_tokens,
        )

    def _truncate_input_for_model(self, text: str) -> str:
        if self._tokenizer is None:
            raise RuntimeError("Tokenizer no inicializado")

        tokenizer = self._tokenizer
        clean = normalize_text(text)
        token_ids = tokenizer.encode(clean, add_special_tokens=False)
        max_allowed = max(
            64, self._settings.max_input_tokens - self._settings.max_new_tokens
        )
        if len(token_ids) <= max_allowed:
            return clean

        cut_ids = token_ids[:max_allowed]
        return normalize_text(tokenizer.decode(cut_ids, skip_special_tokens=True))

    @staticmethod
    def _clean_model_output(text: str) -> str:
        clean = normalize_text(text)
        clean = re.sub(
            r"<think>.*?</think>",
            " ",
            clean,
            flags=re.IGNORECASE | re.DOTALL,
        )
        clean = re.sub(r"<think>.*$", " ", clean, flags=re.IGNORECASE | re.DOTALL)
        for marker in ["Resumen:", "Respuesta:", "Output:", "Salida:"]:
            if marker in clean:
                clean = clean.split(marker)[-1].strip()

        clean = re.sub(
            r"^(Aquí tienes|Este es|Resumen final)\s*:\s*",
            "",
            clean,
            flags=re.IGNORECASE,
        )
        clean = clean.replace("<turn|>", " ").replace("<eos>", " ")
        clean = re.sub(r"\s+", " ", clean).strip()
        if not clean:
            return "No se pudo generar un resumen válido."
        return clean
