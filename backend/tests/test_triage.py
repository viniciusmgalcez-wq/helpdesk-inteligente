"""Testes da triagem: contrato do schema, fallback heurístico e parse tolerante."""

import json

import pytest

from app.triage import (
    CATEGORIES,
    TRIAGE_SCHEMA,
    URGENCIES,
    heuristic_triage,
    parse_triage_json,
)


class TestSchemaContract:
    def test_schema_is_strict(self):
        assert TRIAGE_SCHEMA["strict"] is True
        inner = TRIAGE_SCHEMA["schema"]
        assert inner["additionalProperties"] is False
        assert set(inner["required"]) == {
            "urgency", "category", "equipment", "summary", "suggested_solution", "confidence"
        }

    def test_enums_match_constants(self):
        assert TRIAGE_SCHEMA["schema"]["properties"]["urgency"]["enum"] == URGENCIES
        assert TRIAGE_SCHEMA["schema"]["properties"]["category"]["enum"] == CATEGORIES


class TestHeuristicTriage:
    def test_critical_keywords(self):
        r = heuristic_triage("O servidor de arquivos está fora do ar e ninguém consegue trabalhar")
        assert r.urgency == "critical"
        assert r.model == "heuristic-fallback"

    def test_low_keywords(self):
        r = heuristic_triage("Tenho uma dúvida sobre como gerar o relatório mensal no sistema")
        assert r.urgency == "low"

    def test_category_hardware(self):
        r = heuristic_triage("A impressora do 3º andar não imprime e pisca luz vermelha")
        assert r.category == "hardware"
        assert "impressora" in r.equipment.lower()

    def test_category_rede(self):
        r = heuristic_triage("O wifi do escritório está caindo toda hora")
        assert r.category == "rede"

    def test_result_fits_schema(self):
        r = heuristic_triage("Meu notebook está muito lento para abrir programas")
        assert 0.0 <= r.confidence <= 1.0
        assert r.urgency in URGENCIES
        assert r.category in CATEGORIES


class TestParseTriageJson:
    SAMPLE = {
        "urgency": "high",
        "category": "software",
        "equipment": "ERP corporativo",
        "summary": "ERP não abre após atualização.",
        "suggested_solution": "Reinstale a última versão do cliente.",
        "confidence": 0.9,
    }

    def test_plain_json(self):
        r = parse_triage_json(json.dumps(self.SAMPLE), model="test-model")
        assert r.urgency == "high"
        assert r.model == "test-model"

    def test_json_in_markdown_fence(self):
        fenced = f"```json\n{json.dumps(self.SAMPLE)}\n```"
        r = parse_triage_json(fenced, model="test-model")
        assert r.category == "software"

    def test_invalid_json_raises(self):
        with pytest.raises(Exception):
            parse_triage_json("isto não é json", model="test-model")

    def test_confidence_out_of_range_rejected(self):
        bad = dict(self.SAMPLE, confidence=1.5)
        with pytest.raises(Exception):
            parse_triage_json(json.dumps(bad), model="test-model")
