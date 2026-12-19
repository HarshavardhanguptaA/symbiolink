"""Offline v1 contracts. No Firestore initialization or production routes."""
from datetime import date
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

Text = Annotated[str, Field(min_length=1)]
Id = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*:[a-z0-9_-]+$")]
Number = Annotated[float, Field(allow_inf_nan=False)]
Mass = Annotated[Number, Field(ge=0)]
Mode = Literal["internal", "external"]
Status = Literal["compatible", "conditional", "incompatible", "insufficient_information"]
Outcome = Literal["results", "no_match", "insufficient_data"]
Notice = Literal["Engineering and material validation required before implementation."]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Source(Strict):
    kind: Literal["experiment", "review", "manufacturer", "report", "standard",
                  "user", "lab", "expert", "model", "illustration"]
    locator: Text
    rights: Text
    recorded_by: Text
    recorded_at: date


class Record(Strict):
    id: Id
    revision: PositiveInt
    source: Source
    verification: Literal["draft", "verified", "disputed", "rejected"]
    reviewer: Text | None = None
    missing: list[Text]

    @model_validator(mode="after")
    def check_record(self) -> Self:
        if not self.id.startswith(type(self).__name__.lower() + ":"):
            raise ValueError("wrong entity prefix")
        if self.verification == "verified" and (
            not self.reviewer or self.source.kind in {"model", "illustration"}
            or self.reviewer == self.source.recorded_by
        ):
            raise ValueError("independent review and primary provenance required")
        return self


class Interval(Strict):
    low: Number
    high: Number
    unit: Text
    uncertainty: Mass | None = None

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if self.low > self.high:
            raise ValueError("inverted range")
        return self


class Supply(Strict):
    amount: Mass
    unit: Literal["kg", "t", "g"]
    frequency: Literal["day", "week", "month", "batch"]


class Limit(Strict):
    characteristic: Text
    mandatory: bool
    accepted: Annotated[list[Text], Field(min_length=1)] | Interval
    method: Text | None = None


class Family(Record):
    name: Text
    aliases: list[Text]


class Grade(Record):
    family: Id
    designation: Text
    supplier: Text | None = None


class Composition(Record):
    family: Id
    grade: Id | None = None
    constituents: dict[Text, Annotated[Number, Field(ge=0, le=100)]] = Field(min_length=1)
    complete: bool

    @model_validator(mode="after")
    def mass_balance(self) -> Self:
        total = sum(self.constituents.values())
        if total > 100 or (self.complete and abs(total - 100) > 1e-8):
            raise ValueError("invalid mass percent total")
        return self


class Property(Record):
    family: Id
    grade: Id | None = None
    composition: Id | None = None
    lot: Text
    history: Text | None = None
    characteristic: Text
    result: Interval
    method: Text
    conditions: dict[Text, Interval | Text] = Field(min_length=1)


class Process(Record):
    name: Text
    sector: Text


class ProcessRequirement(Record):
    process: Id
    limit: Limit
    evidence: list[Id]


class Product(Record):
    industry: Id
    name: Text
    processes: list[Id] = Field(min_length=1)
    families: list[Id]
    grades: list[Id]


class WasteClass(Record):
    name: Text
    process: Id
    origin: Literal["post_industrial", "post_consumer", "mixed"]


class Contaminant(Record):
    name: Text
    method: Text | None = None


class Waste(Record):
    industry: Id
    classification: Id | None = None
    product: Id | None = None
    family: Id | None = None
    grade: Id | None = None
    composition: Id | None = None
    supply: Supply | None = None
    form: Text | None = None
    contaminants: dict[Id, Interval] | None = None
    properties: list[Id]
    processing: list[Text] | None = None


class Method(Record):
    name: Text
    equipment: list[Text]


class Pathway(Record):
    classification: Id
    family: Id
    steps: list[Id]
    output: Id
    applications: list[Id] = Field(min_length=1)
    evidence: list[Id]


class TransformationRequirement(Record):
    method: Id
    limit: Limit
    evidence: list[Id]


class Recovered(Record):
    family: Id
    grade: Id | None = None
    form: Text
    properties: list[Id]


class Application(Record):
    name: Text
    process: Id
    families: list[Id] = Field(min_length=1)


class ApplicationRequirement(Record):
    application: Id
    limit: Limit
    evidence: list[Id]


class Publication(Record):
    title: Text
    authors: list[Text]
    year: PositiveInt | None = None
    doi: Annotated[str, Field(pattern=r"^10\.\d{4,9}/\S+$")] | None = None
    url: Annotated[str, Field(pattern=r"^https?://\S+$")] | None = None


class Evidence(Record):
    publication: Id | None = None
    claim: Text
    passage_locator: Text
    excerpt: Text | None = None
    conditions: list[Text]
    grade: Id | None = None
    method: Id | None = None
    properties: list[Id]
    limitations: list[Text]
    quality: Literal["unassessed", "indirect", "direct", "conflicting"]
    rationale: Text


class Industry(Record):
    name: Text
    sector: Text
    location: Text
    visibility: Literal["private", "consented_projection"]


class Capability(Record):
    industry: Id
    process: Id
    equipment: list[Text]
    methods: list[Id]
    capacity: Supply | None = None


class Demand(Record):
    industry: Id
    application: Id
    family: Id
    grades: list[Id]
    minimum: Supply | None = None
    maximum: Supply | None = None
    requirements: list[Limit]

    @model_validator(mode="after")
    def bounds(self) -> Self:
        a, b = self.minimum, self.maximum
        if a and b and (a.unit != b.unit or a.frequency != b.frequency or a.amount > b.amount):
            raise ValueError("normalize comparable demand bounds")
        return self


class Rule(Record):
    requirement: Id
    evidence: list[Id] = Field(min_length=1)
    scope: Text


class Check(Strict):
    rule: Id
    mandatory: bool
    result: Literal["pass", "fail", "unknown", "condition"]
    reason: Text
    evidence: list[Id]


class Recommendation(Record):
    mode: Mode
    waste: Id
    family: Id
    pathway: Id
    steps: list[Id]
    output: Id
    application: Id
    receiver: Id | None = None
    demand: Id | None = None
    status: Status
    checks: list[Check] = Field(min_length=1)
    unmet: list[Text]
    property_notes: list[Text]
    evidence: list[Id]
    limitations: list[Text]
    risks: list[Text]
    validation: list[Text] = Field(min_length=1)
    tests: list[Text]
    explanation: Text
    next_action: Text
    notice: Notice
    dataset_version: Text
    algorithm_version: Text
    score: Number | None = None
    score_basis: Text | None = None

    @model_validator(mode="after")
    def gates(self) -> Self:
        if (self.mode == "external") != bool(self.receiver) or bool(self.receiver) != bool(self.demand):
            raise ValueError("external requires receiver and demand together")
        if self.score is not None and (not self.score_basis or self.status != "compatible"):
            raise ValueError("only justified eligible scores")
        required = [c for c in self.checks if c.mandatory]
        states = {c.result for c in required}
        if "fail" in states:
            expected = "incompatible"
        elif (not required or "unknown" in states or not self.evidence
              or any(not c.evidence or not set(c.evidence) <= set(self.evidence) for c in required)):
            expected = "insufficient_information"
        elif "condition" in states:
            expected = "conditional"
        else:
            expected = "compatible"
        if expected != self.status:
            raise ValueError("status disagrees with mandatory checks")
        return self


class Validation(Record):
    recommendation: Id
    assessment: Text
    lab_properties: list[Id]
    trial: Text | None = None
    decision: Literal["accept", "reject", "investigate"]


class Feedback(Record):
    validation: Id
    industry: Id
    outcome: Literal["exchange", "reuse", "rejected", "pending", "failed"]
    notes: Text


class Scenario(Record):
    fixture: Text
    expected: Outcome
    statuses: dict[Id, Status]
    relevant_pathways: list[Id]
    rationale: Text


class Context(Strict):
    sector: Text | None = None
    processes: list[Id] | None = None
    products: list[Id] | None = None
    families: list[Id] | None = None
    grades: list[Id] | None = None
    origin: Text | None = None
    equipment: list[Text] | None = None
    capabilities: list[Id] | None = None
    internal_demands: list[Id] | None = None
    receiver_demands: list[Id] | None = None
    location: Text | None = None
    constraints: list[Limit] | None = None


class Request(Strict):
    version: Literal["1.0"]
    industry: Id
    mode: Literal["internal", "external", "both"]
    waste: Waste
    context: Context
    origins: dict[Text, Literal["measured", "user", "assumed", "inferred"]]
    missing: list[Text]

    @model_validator(mode="after")
    def coverage(self) -> Self:
        if self.industry != self.waste.industry or not self.industry.startswith("industry:"):
            raise ValueError("inconsistent industry")
        declared = set()
        for name, group in (("context", self.context), ("waste", self.waste)):
            for key in type(group).model_fields:
                if key in Record.model_fields or key == "industry":
                    continue
                path = f"{name}.{key}"
                declared.add(path)
                value = getattr(group, key)
                if key in TARGETS and value is not None:
                    refs = [value] if isinstance(value, str) else value
                    if any(not ref.startswith(TARGETS[key].__name__.lower() + ":") for ref in refs):
                        raise ValueError(f"wrong reference type at {path}")
                if getattr(group, key) is None:
                    if path not in self.missing or path in self.origins:
                        raise ValueError(f"declare unknown {path}")
                elif path not in self.origins or path in self.missing:
                    raise ValueError(f"declare origin for {path}")
        if set(self.origins).union(self.missing) != declared:
            raise ValueError("unexpected provenance path")
        return self


class Response(Strict):
    version: Literal["1.0"]
    dataset_version: Text
    algorithm_version: Text
    outcome: Outcome
    recommendations: list[Recommendation]
    missing: list[Text]
    reason: Text
    next_action: Text
    notice: Notice

    @model_validator(mode="after")
    def coherent(self) -> Self:
        if bool(self.recommendations) != (self.outcome == "results"):
            raise ValueError("only results contain recommendations")
        if self.outcome == "insufficient_data" and not self.missing:
            raise ValueError("identify missing evidence or inputs")
        for item in self.recommendations:
            if item.status not in ("compatible", "conditional"):
                raise ValueError("blocked candidate")
            if (item.algorithm_version, item.dataset_version) != (self.algorithm_version, self.dataset_version):
                raise ValueError("mixed versions")
        return self


Entity = (
    Family | Grade | Composition | Property | Process | ProcessRequirement | Product
    | WasteClass | Contaminant | Waste | Method | Pathway | TransformationRequirement
    | Recovered | Application | ApplicationRequirement | Publication | Evidence | Industry
    | Capability | Demand | Rule | Recommendation | Validation | Feedback
    | Scenario
)

# Keys are field names. Dictionary references are their keys.
TARGETS = {
    "family": Family, "families": Family, "grade": Grade, "grades": Grade,
    "composition": Composition, "properties": Property, "lab_properties": Property,
    "process": Process, "processes": Process, "classification": WasteClass,
    "industry": Industry, "receiver": Industry, "product": Product, "products": Product,
    "waste": Waste, "contaminants": Contaminant, "method": Method, "methods": Method,
    "steps": Method, "pathway": Pathway, "relevant_pathways": Pathway, "statuses": Pathway,
    "output": Recovered, "application": Application, "applications": Application,
    "publication": Publication, "evidence": Evidence, "demand": Demand,
    "internal_demands": Demand, "receiver_demands": Demand, "capabilities": Capability,
    "rule": Rule, "recommendation": Recommendation, "validation": Validation,
    "requirement": (ProcessRequirement, TransformationRequirement, ApplicationRequirement),
}


class Snapshot(Strict):
    version: Literal["1.0"]
    dataset_version: Text
    records: list[Entity] = Field(min_length=1)

    @model_validator(mode="after")
    def links(self) -> Self:
        index = {row.id: row for row in self.records}
        if len(index) != len(self.records):
            raise ValueError("duplicate id")
        for row in self.records:
            nodes = [row, *row.checks] if isinstance(row, Recommendation) else [row]
            for node in nodes:
                for key, value in node:
                    if key not in TARGETS or value is None:
                        continue
                    if key == "method" and isinstance(node, (Property, Contaminant)):
                        continue
                    if key == "validation" and isinstance(node, Recommendation):
                        continue
                    refs = [value] if isinstance(value, str) else value
                    for ref in refs:
                        if not isinstance(index.get(ref), TARGETS[key]):
                            raise ValueError(f"{row.id}.{key}: unresolved or wrong type {ref}")
            if getattr(row, "grade", None) and hasattr(row, "family"):
                if index[row.grade].family != row.family:
                    raise ValueError("grade outside family")
            if isinstance(row, Recommendation):
                path = index[row.pathway]
                if (row.dataset_version != self.dataset_version or row.steps != path.steps
                        or row.output != path.output or row.application not in path.applications
                        or row.family != path.family or index[row.waste].family != row.family):
                    raise ValueError("recommendation differs from pathway or snapshot")
                if row.demand and index[row.demand].industry != row.receiver:
                    raise ValueError("wrong receiver")
                if row.status in ("compatible", "conditional") and any(
                    index[ref].verification != "verified" for ref in
                    [row.pathway, *row.evidence, *(check.rule for check in row.checks)]
                ):
                    raise ValueError("unverified decision dependency")
        return self
