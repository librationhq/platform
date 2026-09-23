"""Existing governed run metadata, never a synthetic prompt or permission."""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True, repr=False)
class RecordedRunMetadata:
    prompt_digest: bytes
    recorded_at: datetime
    source_refs: tuple[str,...]

    def __post_init__(self):
        if (type(self.prompt_digest) is not bytes or len(self.prompt_digest)!=32
                or type(self.recorded_at) is not datetime or self.recorded_at.tzinfo is None
                or self.recorded_at.utcoffset() is None or type(self.source_refs) is not tuple
                or not 1<=len(self.source_refs)<=512 or len(set(self.source_refs))!=len(self.source_refs)):
            raise ValueError('Owned run metadata is unavailable.')
        for ref in self.source_refs:
            if type(ref) is not str or len(ref)!=43 or not ref.startswith('report:'):
                raise ValueError('Owned run metadata is unavailable.')
            try:
                canonical='report:'+str(UUID(ref[7:]))
            except ValueError:
                raise ValueError('Owned run metadata is unavailable.') from None
            if ref!=canonical:
                raise ValueError('Owned run metadata is unavailable.')
