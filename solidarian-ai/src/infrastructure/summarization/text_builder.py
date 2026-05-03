import re

from src.domain.model.entities import Action, Cause


def normalize_text(text: object) -> str:
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text)).strip()


def tokenize_words(text: str) -> list[str]:
    return re.findall(r"[a-zA-ZáéíóúÁÉÍÓÚñÑ]{3,}", normalize_text(text).lower())


def truncate_text(text: str, max_words: int) -> str:
    words = normalize_text(text).split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words])


def build_cause_source_text(cause: Cause, max_words: int = 180) -> str:
    first_action = cause.actions[0] if cause.actions else None
    first_objective = (
        first_action.objectives[0] if first_action and first_action.objectives else None
    )
    first_event = (
        first_action.events[0] if first_action and first_action.events else None
    )

    action_label = (
        f"{first_action.name}. {first_action.description}"
        if first_action
        else "Sin acciones registradas."
    )
    objective_label = (
        f"{first_objective.name}. {first_objective.description}"
        if first_objective
        else "Sin objetivos registrados."
    )
    event_label = (
        f"{first_event.name}. {first_event.description}"
        if first_event
        else "Sin eventos registrados."
    )

    parts = [
        f"Causa solidaria: {cause.description}",
        f"Objetivo principal: {objective_label}",
        f"Evento relacionado: {event_label}",
        f"Accion asociada: {action_label}",
    ]
    return truncate_text(normalize_text(" ".join(parts)), max_words=max_words)


def build_action_source_text(action: Action, max_words: int = 180) -> str:
    first_objective = action.objectives[0] if action.objectives else None
    first_event = action.events[0] if action.events else None

    objective_label = (
        f"{first_objective.name}. {first_objective.description}"
        if first_objective
        else "Sin objetivos registrados."
    )
    event_label = (
        f"{first_event.name}. {first_event.description}"
        if first_event
        else "Sin eventos registrados."
    )

    parts = [
        f"Accion solidaria: {action.name}. {action.description}",
        f"Causa relacionada: {action.cause_description or 'Sin causa registrada.'}",
        f"Objetivo operativo: {objective_label}",
        f"Evento de apoyo: {event_label}",
    ]
    return truncate_text(normalize_text(" ".join(parts)), max_words=max_words)
