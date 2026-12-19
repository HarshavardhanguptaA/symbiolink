# Decisions for the first release

|Decision|Reason and tradeoff|Revisit when|
|---|---|---|
|Keep React, TypeScript, Vite, Tailwind and existing routes|Existing profile forms and visual language are reusable. Consolidate duplicate types when wiring v1.|Navigation tests or accessibility review identify barriers.|
|Retain Python, FastAPI, Pydantic v2|Schema validation and generated JSON Schema fit the installed stack. Keep offline models separate from the live six-field DTO.|Introduce adapters before switching clients.|
|Retain Firebase and Firestore|Stable document references and immutable releases fit the pilot. Cross-document checks require a publication job.|Measured query cost, traversal depth or latency exceeds agreed targets.|
|Keep BM25, BGE and OpenAlex adapters|Exact terminology and paraphrases need different retrieval signals. Compare each with structured lookup.|Offline ablation shows no benefit or unacceptable cost.|
|Optional local Ollama/Qwen|Bound extraction and explanation to licensed passages. Model availability cannot decide compatibility.|Grounding and latency tests justify enabling it.|
|No UI migration, paid infrastructure, model training or live writes in Phase 1|Allows independent schema review and preserves existing flows. Demo risks remain.|Apply security gates before any real onboarding.|
