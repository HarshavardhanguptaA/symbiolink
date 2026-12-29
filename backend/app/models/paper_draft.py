import re
from hashlib import sha256
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, computed_field, model_validator


def passage_sentences(passage: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+|\n+", passage.strip())


class PaperFinding(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    label: str = Field(min_length=1)
    excerpt: str = Field(min_length=1)


class PaperDraft(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    id: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=1)
    doi: str = Field(pattern=r"^10\.\d{4,9}/\S+$")
    source: HttpUrl
    license: HttpUrl
    locator: str = Field(min_length=1)
    passage: str = Field(min_length=1)
    model: str = Field(min_length=1)
    findings: list[PaperFinding]

    @model_validator(mode="after")
    def check_provenance(self) -> Self:
        if self.source.scheme != "https" or self.license.scheme != "https":
            raise ValueError("public source and license must use HTTPS")
        labels = {finding.label for finding in self.findings}
        if len(labels) != len(self.findings):
            raise ValueError("duplicate finding label")
        sentences = set(passage_sentences(self.passage))
        if any(finding.excerpt not in sentences for finding in self.findings):
            raise ValueError("a finding must reproduce a complete source sentence")
        return self

    @computed_field
    @property
    def revision(self) -> str:
        payload = self.model_dump_json(exclude={"revision"})
        return sha256(payload.encode("utf-8")).hexdigest()
