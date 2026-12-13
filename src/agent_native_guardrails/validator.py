import os
from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    probability: float


class JevAPIError(RuntimeError):
    """Jev did not return a usable decision."""


class SemanticValidator:
    def __init__(self, threshold: float = 0.8) -> None:
        if not 0 <= threshold <= 1:
            raise ValueError("threshold must be between 0 and 1")
        self.threshold = threshold

    def validate(self, text: str, rule: str) -> ValidationResult:
        return self.validate_many(text, {"check": rule})["check"]

    def validate_many(
        self, text: str, rules: dict[str, str]
    ) -> dict[str, ValidationResult]:
        if not rules:
            return {}

        api_key = os.getenv("TYPESAFE_API_KEY", "").strip()
        if not api_key:
            raise ValueError("TYPESAFE_API_KEY is required")

        try:
            response = httpx.post(
                "https://api.typesafe.ai/v1/systemone",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": "jev-latest",
                    "state": text,
                    "questions": {
                        name: {"type": "noul", "instructions": rule}
                        for name, rule in rules.items()
                    },
                },
                timeout=10.0,
            )
            response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise JevAPIError("Jev request timed out") from exc
        except httpx.HTTPError as exc:
            raise JevAPIError(f"Jev request failed: {exc}") from exc

        try:
            answers = response.json()["answers"]
            results = {}
            for name in rules:
                probability = answers[name]["noul"]
                if type(probability) not in (int, float) or not 0 <= probability <= 1:
                    raise JevAPIError("Invalid Noul probability")
                results[name] = ValidationResult(
                    valid=probability >= self.threshold, probability=float(probability)
                )
            return results
        except (ValueError, KeyError, TypeError) as exc:
            raise JevAPIError("Invalid Jev response") from exc
