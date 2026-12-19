# Contract dictionary v1.0

[Python definitions](../data/schemas/v1.py) are normative. Each entity inherits Record. Fields without ? are required even when an empty list is meaningful. ? permits omission or null. Text is trimmed and nonempty. Number is finite, Mass is nonnegative and PositiveInt starts at one. Literal enumerates allowed values. Id is a lowercase entity class name followed by a colon and stable lowercase slug, digits, underscores or hyphens. Never reuse an ID. References resolve within the pinned release and authorized operational overlay. Dictionary references use keys.

## Shared types

### Source

- `kind` — `Literal["experiment", "review", "manufacturer", "report", "standard", "user", "lab", "expert", "model", "illustration"]`
- `locator` — `Text`
- `rights` — `Text`
- `recorded_by` — `Text`
- `recorded_at` — `date`

### Record

- `id` — `Id`
- `revision` — `PositiveInt`
- `source` — `Source`
- `verification` — `Literal["draft", "verified", "disputed", "rejected"]`
- `reviewer?` — `Text`
- `missing` — `list[Text]`

### Interval

- `low` — `Number`
- `high` — `Number`
- `unit` — `Text`
- `uncertainty?` — `Mass`

### Supply

- `amount` — `Mass`
- `unit` — `Literal["kg", "t", "g"]`
- `frequency` — `Literal["day", "week", "month", "batch"]`

### Limit

- `characteristic` — `Text`
- `mandatory` — `bool`
- `accepted` — `Annotated[list[Text], Field(min_length=1)] | Interval`
- `method?` — `Text`

### Check

- `rule` — `Id` → Rule
- `mandatory` — `bool`
- `result` — `Literal["pass", "fail", "unknown", "condition"]`
- `reason` — `Text`
- `evidence` — `list[Id]` → Evidence

### Family · Material families

- `name` — `Text`
- `aliases` — `list[Text]`

### Grade · Material grades

- `family` — `Id` → Family
- `designation` — `Text`
- `supplier?` — `Text`

### Composition · Material compositions

- `family` — `Id` → Family
- `grade?` — `Id` → Grade
- `constituents` — `dict[Text, Annotated[Number, Field(ge=0, le=100)]]`
- `complete` — `bool`

### Property · Material properties

- `family` — `Id` → Family
- `grade?` — `Id` → Grade
- `composition?` — `Id` → Composition
- `lot` — `Text`
- `history?` — `Text`
- `characteristic` — `Text`
- `result` — `Interval`
- `method` — `Text`
- `conditions` — `dict[Text, Interval | Text]`

### Process · Manufacturing processes

- `name` — `Text`
- `sector` — `Text`

### ProcessRequirement · Process requirements

- `process` — `Id` → Process
- `limit` — `Limit`
- `evidence` — `list[Id]` → Evidence

### Product · Products

- `industry` — `Id` → Industry
- `name` — `Text`
- `processes` — `list[Id]` → Process
- `families` — `list[Id]` → Family
- `grades` — `list[Id]` → Grade

### WasteClass · Waste stream classifications

- `name` — `Text`
- `process` — `Id` → Process
- `origin` — `Literal["post_industrial", "post_consumer", "mixed"]`

### Contaminant · Contaminants

- `name` — `Text`
- `method?` — `Text`

### Waste · Industrial waste streams

- `industry` — `Id` → Industry
- `classification?` — `Id` → WasteClass
- `product?` — `Id` → Product
- `family?` — `Id` → Family
- `grade?` — `Id` → Grade
- `composition?` — `Id` → Composition
- `supply?` — `Supply`
- `form?` — `Text`
- `contaminants?` — `dict[Id, Interval]` → Contaminant
- `properties` — `list[Id]` → Property
- `processing?` — `list[Text]`

### Method · Transformation methods

- `name` — `Text`
- `equipment` — `list[Text]`

### Pathway · Transformation pathways

- `classification` — `Id` → WasteClass
- `family` — `Id` → Family
- `steps` — `list[Id]` → Method
- `output` — `Id` → Recovered
- `applications` — `list[Id]` → Application
- `evidence` — `list[Id]` → Evidence

### TransformationRequirement · Transformation process requirements

- `method` — `Id` → Method
- `limit` — `Limit`
- `evidence` — `list[Id]` → Evidence

### Recovered · Recovered materials

- `family` — `Id` → Family
- `grade?` — `Id` → Grade
- `form` — `Text`
- `properties` — `list[Id]` → Property

### Application · Industrial applications

- `name` — `Text`
- `process` — `Id` → Process
- `families` — `list[Id]` → Family

### ApplicationRequirement · Application requirements

- `application` — `Id` → Application
- `limit` — `Limit`
- `evidence` — `list[Id]` → Evidence

### Publication · Scientific publications

- `title` — `Text`
- `authors` — `list[Text]`
- `year?` — `PositiveInt`
- `doi?` — `Annotated[str, Field(pattern=r"^10\.\d{4,9}/\S+$")]`
- `url?` — `Annotated[str, Field(pattern=r"^https?://\S+$")]`

### Evidence · Scientific evidence records

- `publication?` — `Id` → Publication
- `claim` — `Text`
- `passage_locator` — `Text`
- `excerpt?` — `Text`
- `conditions` — `list[Text]`
- `grade?` — `Id` → Grade
- `method?` — `Id` → Method
- `properties` — `list[Id]` → Property
- `limitations` — `list[Text]`
- `quality` — `Literal["unassessed", "indirect", "direct", "conflicting"]`
- `rationale` — `Text`

### Industry · Industrial profiles

- `name` — `Text`
- `sector` — `Text`
- `location` — `Text`
- `visibility` — `Literal["private", "consented_projection"]`

### Capability · Manufacturing capabilities

- `industry` — `Id` → Industry
- `process` — `Id` → Process
- `equipment` — `list[Text]`
- `methods` — `list[Id]` → Method
- `capacity?` — `Supply`

### Demand · Material demands

- `industry` — `Id` → Industry
- `application` — `Id` → Application
- `family` — `Id` → Family
- `grades` — `list[Id]` → Grade
- `minimum?` — `Supply`
- `maximum?` — `Supply`
- `requirements` — `list[Limit]`

### Rule · Compatibility rules

- `requirement` — `Id` → (ProcessRequirement, TransformationRequirement, ApplicationRequirement)
- `evidence` — `list[Id]` → Evidence
- `scope` — `Text`

### Recommendation · Recommendation records

- `mode` — `Mode`
- `waste` — `Id` → Waste
- `family` — `Id` → Family
- `pathway` — `Id` → Pathway
- `steps` — `list[Id]` → Method
- `output` — `Id` → Recovered
- `application` — `Id` → Application
- `receiver?` — `Id` → Industry
- `demand?` — `Id` → Demand
- `status` — `Status`
- `checks` — `list[Check]`
- `unmet` — `list[Text]`
- `property_notes` — `list[Text]`
- `evidence` — `list[Id]` → Evidence
- `limitations` — `list[Text]`
- `risks` — `list[Text]`
- `validation` — `list[Text]`
- `tests` — `list[Text]`
- `explanation` — `Text`
- `next_action` — `Text`
- `notice` — `Notice`
- `dataset_version` — `Text`
- `algorithm_version` — `Text`
- `score?` — `Number`
- `score_basis?` — `Text`

### Validation · Engineering validation results

- `recommendation` — `Id` → Recommendation
- `assessment` — `Text`
- `lab_properties` — `list[Id]` → Property
- `trial?` — `Text`
- `decision` — `Literal["accept", "reject", "investigate"]`

### Feedback · Industrial feedback

- `validation` — `Id` → Validation
- `industry` — `Id` → Industry
- `outcome` — `Literal["exchange", "reuse", "rejected", "pending", "failed"]`
- `notes` — `Text`

### Scenario · Evaluation scenarios

- `fixture` — `Text`
- `expected` — `Outcome`
- `statuses` — `dict[Id, Status]` → Pathway
- `relevant_pathways` — `list[Id]` → Pathway
- `rationale` — `Text`

## Interpretations and publication checks

- Mode permits internal or external. Status permits compatible, conditional, incompatible or insufficient_information. Outcome permits results, no_match or insufficient_data. Notice is the fixed validation warning in the [API spec](AI_INPUT_OUTPUT_SPECIFICATION.md).
- Source records origin category, rights, document or instrument locator, responsible actor and ISO date. Preserve revisions with independent reviewer for verification. Keep model and illustration inputs draft. Missing lists contain unresolved field paths. Null means unknown. An empty measured set requires a documented assessment. Empty reference lists mean no records supplied. Document unavailable required measurements as gaps instead of creating a Property.
- Composition constituents are mass percent by controlled substance name. Each lies in [0,100], total at most 100 and complete total 100. Interval is inclusive with low ≤ high. Point measurements repeat the measured value at both ends. Absolute uncertainty is nonnegative in the same unit. Require controlled, dimension-compatible units, test protocol, history and comparable conditions before use. Contaminant readings are keyed by Contaminant ID. No inferred zero.
- Supply and capacity are mass per declared interval. Compare bounds only in a shared unit and period. Use Limit for allowed categorical values or a numeric window. Validate property names, forms and process vocabulary against the release registry. Separate mandatory from preferences. Empty Pathway.steps means direct reuse. Otherwise preserve order and verify input/output continuity during review.
- Publication links are optional for private lab records. Require resolvable source locators for every claim. Scenario.fixture identifies a frozen evaluation input. statuses maps pathway IDs to expected decisions. Keep labels segregated.
- Snapshot checks identity, target types, grade family, core pathway and receiver links. Full rights, fact accuracy, tenant grants, method equivalence, rule coverage and scientific review require separate publication and service checks.
