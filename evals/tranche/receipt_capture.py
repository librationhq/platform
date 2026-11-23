"""Capture one step's recorded evidence for later offline evaluation."""
from collections.abc import Mapping
from dataclasses import dataclass

from pydantic import BaseModel

from packages.spine.understand.contracts import Abstained, CLAIM_TYPES


_INVALID_RECEIPT = "Invalid pipeline receipt"


@dataclass(frozen=True, slots=True, repr=False)
class ReceiptEvidence:
    """A validated snapshot whose exported fields retain their observed presence."""

    _claim: BaseModel

    def __post_init__(self) -> None:
        claim = self._claim
        model = next((m for m in (Abstained, *CLAIM_TYPES.values()) if isinstance(claim, m)), None)
        if model is None:
            raise ValueError(_INVALID_RECEIPT)
        try:
            if isinstance(claim, Abstained) and claim.abstained is not True:
                raise ValueError()
            fields = claim.model_dump(
                mode="python", include=model.model_fields.keys(), exclude_unset=True, warnings=False,
            )
            # Validate detached values even when Pydantic previously accepted
            # an existing nested model without validating its fields again.
            detached = model.model_validate(fields, strict=True)
        except (TypeError, ValueError):
            raise ValueError(_INVALID_RECEIPT) from None
        object.__setattr__(self, "_claim", detached)

    @property
    def claim(self) -> BaseModel:
        """Give the evaluation its own typed view of the retained claim."""
        return self._claim.model_copy(deep=True)

    @property
    def observed_fields(self) -> frozenset[str]:
        return frozenset(self._claim.model_fields_set)

    def as_record(self) -> dict:
        """Return fresh serialized evidence with any observed nulls."""
        return self._claim.model_dump(mode="json", exclude_unset=True)


def capture_receipt(step: str, receipt: Mapping | BaseModel | ReceiptEvidence) -> ReceiptEvidence:
    """Capture a native step result or its complete or compact recorded fields."""
    if not isinstance(step, str) or step not in CLAIM_TYPES:
        raise ValueError(_INVALID_RECEIPT)
    model: type[BaseModel] = CLAIM_TYPES[step]
    if isinstance(receipt, ReceiptEvidence):
        if not isinstance(receipt._claim, (model, Abstained)):
            raise ValueError(_INVALID_RECEIPT)
        return receipt

    try:
        if isinstance(receipt, Mapping):
            data = dict(receipt)
            if "abstained" in data or "cause" in data:
                model = Abstained
                if data.get("abstained", True) is not True:
                    raise ValueError()
        elif isinstance(receipt, (model, Abstained)):
            if isinstance(receipt, Abstained):
                model = Abstained
                if receipt.abstained is not True:
                    raise ValueError()
            # The pipeline evaluated native defaults as part of the step result.
            data = receipt.model_dump(mode="python", include=model.model_fields.keys(), warnings=False)
        else:
            raise ValueError()
        return ReceiptEvidence(model.model_validate(data, strict=True))
    except (TypeError, ValueError):
        raise ValueError(_INVALID_RECEIPT) from None
