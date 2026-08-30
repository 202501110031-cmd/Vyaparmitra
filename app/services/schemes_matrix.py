"""
Scheme Comparison Matrix Service (Feature 11).
Loads and validates YAML-based side-by-side comparison matrix across PMEGP, PMFME, and MUDRA.
"""
from functools import lru_cache
from pathlib import Path
from typing import Dict, List

import yaml

from app.config import get_settings
from app.schemas.schemes import SchemeComparisonResponse, SchemeCriterionRow


class SchemeMatrixDataError(RuntimeError):
    """Raised when schemes_comparison.yaml is missing, malformed, or has missing values."""


def _load_raw() -> dict:
    settings = get_settings()
    path: Path = settings.schemes_comparison_file
    if not path.exists():
        raise SchemeMatrixDataError(f"Scheme comparison YAML not found at {path}")
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not data or "schemes" not in data or "criteria" not in data:
        raise SchemeMatrixDataError("schemes_comparison.yaml must define 'schemes' and 'criteria' keys")
    return data


@lru_cache
def get_comparison_matrix() -> SchemeComparisonResponse:
    """
    Loads, validates, and formats the comparison matrix.
    Guarantees no blank cells in the frontend comparison table.
    """
    data = _load_raw()
    schemes: List[str] = data["schemes"]
    if not schemes:
        raise SchemeMatrixDataError("schemes list must not be empty in schemes_comparison.yaml")

    rows: List[SchemeCriterionRow] = []
    for raw_row in data["criteria"]:
        key = raw_row.get("key")
        label = raw_row.get("label")
        values: Dict[str, str] = raw_row.get("values", {})
        if not key or not label:
            raise SchemeMatrixDataError(f"Criterion row missing 'key' or 'label': {raw_row}")

        missing = [s for s in schemes if not values.get(s)]
        if missing:
            raise SchemeMatrixDataError(f"Criterion '{key}' is missing values for schemes: {missing}")

        rows.append(SchemeCriterionRow(key=key, label=label, values=values))

    if not rows:
        raise SchemeMatrixDataError("criteria list must not be empty in schemes_comparison.yaml")

    return SchemeComparisonResponse(schemes=schemes, criteria=rows)
