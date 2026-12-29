import json
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from app.services.evidence_extractor import EvidenceExtraction, PassageSelection, extract_evidence


EMPTY_SELECTION = {
    "material": 0,
    "waste": 0,
    "treatment": 0,
    "transformation": 0,
    "output_material": 0,
    "application": 0,
    "property_changes": {},
    "constraints": [],
}


class EvidenceExtractionContractTest(unittest.TestCase):
    def test_complete_abstention_is_valid(self):
        response = dict.fromkeys(EvidenceExtraction.model_fields)
        response["constraints"] = []
        self.assertEqual(EvidenceExtraction.model_validate(response).model_dump(), response)

    def test_incomplete_or_unexpected_fields_are_invalid(self):
        response = dict.fromkeys(EvidenceExtraction.model_fields)
        response["constraints"] = []
        incomplete = {key: value for key, value in response.items() if key != "treatment"}
        for invalid in (incomplete, {**response, "estimated_yield": 80}):
            with self.subTest(payload=invalid), self.assertRaises(ValidationError):
                EvidenceExtraction.model_validate(invalid)

    def test_only_passage_is_sent_as_user_content(self):
        content = PassageSelection.model_validate(EMPTY_SELECTION).model_dump_json()
        passage = "Relationship between recycling cycles and impact strength."
        with patch("app.services.evidence_extractor._call_ollama", return_value=(200, content)) as call:
            result = extract_evidence("PP", "injection molding", "sprues and runners", passage)
        messages, _schema = call.call_args.args
        self.assertEqual(json.loads(messages[1]["content"]), {"1": passage})
        self.assertIsNone(result["error"])
        self.assertIsNone(result["parsed_json"]["material"])

    def test_source_sentence_preserves_units_and_rejects_unsupported_roles(self):
        preparation = "Raw pellets and reprocessed granules were dried at 80 °C for 4 h."
        result_sentence = "Melt flow index rose with additional cycles."
        content = json.dumps({
            **EMPTY_SELECTION,
            "waste": 1,
            "treatment": 1,
            "output_material": 1,
            "application": 99,
            "property_changes": {"melt flow index": 2, "tensile strength": 2},
        })
        with patch("app.services.evidence_extractor._call_ollama", return_value=(200, content)):
            result = extract_evidence("", "", "", f"{preparation} {result_sentence}")
        parsed = result["parsed_json"]
        self.assertEqual(parsed["treatment"], preparation)
        self.assertEqual(parsed["output_material"], preparation)
        self.assertIsNone(parsed["waste"])
        self.assertIsNone(parsed["application"])
        self.assertEqual(parsed["property_changes"], {"melt flow index": result_sentence})

    def test_a_change_in_cycle_count_is_not_a_measured_property_trend(self):
        passage = "Melt flow index was measured as the cycle count increased."
        content = json.dumps({**EMPTY_SELECTION, "transformation": 1, "application": 1})
        with patch("app.services.evidence_extractor._call_ollama", return_value=(200, content)):
            result = extract_evidence("", "", "", passage)
        self.assertIsNone(result["parsed_json"]["property_changes"])
        self.assertIsNone(result["parsed_json"]["transformation"])
        self.assertIsNone(result["parsed_json"]["application"])
