"""Paid adapters, exercised against fake clients. Nothing here touches the network or needs credentials."""
from types import SimpleNamespace as NS

import pytest

from bench.adapters.aws_comprehend import AwsComprehendAdapter
from bench.adapters.azure_language import AzureLanguageAdapter
from bench.adapters.base import SkipAdapter
from bench.adapters.google_dlp import GoogleDlpAdapter
from bench.adapters.llm import LlmAdapter, locate

TEXT = "Aadhaar 2345 6789 0124, PAN ABCPE1234F, mail a.b@gmail.com"


class FakeComprehend:
    def detect_pii_entities(self, Text, LanguageCode):
        assert LanguageCode == "en"
        return {"Entities": [
            {"Type": "IN_AADHAAR", "BeginOffset": 8, "EndOffset": 22, "Score": 0.99},
            {"Type": "IN_PERMANENT_ACCOUNT_NUMBER", "BeginOffset": 28, "EndOffset": 38, "Score": 0.98},
            {"Type": "EMAIL", "BeginOffset": 45, "EndOffset": 58, "Score": 0.99},
            {"Type": "NAME", "BeginOffset": 0, "EndOffset": 1, "Score": 0.5},
        ]}


def test_aws_mapping():
    [spans] = AwsComprehendAdapter(client=FakeComprehend()).predict([TEXT])
    assert [(TEXT[s["start"]:s["end"]], s["label"]) for s in spans] == [
        ("2345 6789 0124", "AADHAAR"), ("ABCPE1234F", "PAN"), ("a.b@gmail.com", "EMAIL"), ("A", "PERSON")]


class FakeDlp:
    def __init__(self):
        self.requests = []

    def inspect_content(self, request):
        self.requests.append(request)
        f = lambda name, s, e: NS(info_type=NS(name=name), location=NS(codepoint_range=NS(start=s, end=e)))
        return NS(result=NS(findings=[f("INDIA_AADHAAR_INDIVIDUAL", 8, 22), f("INDIA_PAN_INDIVIDUAL", 28, 38),
                                      f("EMAIL_ADDRESS", 45, 58)]))


def test_google_mapping_and_request():
    fake = FakeDlp()
    [spans] = GoogleDlpAdapter(client=fake, project="demo").predict([TEXT])
    assert [s["label"] for s in spans] == ["AADHAAR", "PAN", "EMAIL"]
    req = fake.requests[0]
    assert req["parent"] == "projects/demo/locations/global"
    names = {i["name"] for i in req["inspect_config"]["info_types"]}
    assert {"INDIA_AADHAAR_INDIVIDUAL", "INDIA_PAN_INDIVIDUAL", "INDIA_GST_INDIVIDUAL"} <= names


class FakeAzure:
    def recognize_pii_entities(self, docs, language, string_index_type):
        assert string_index_type == "UnicodeCodePoint" and len(docs) <= 5
        ent = lambda cat, o, l: NS(category=cat, offset=o, length=l, confidence_score=0.9)
        return [NS(is_error=False, entities=[ent("INUniqueIdentificationNumber", 8, 14), ent("INPermanentAccount", 28, 10),
                                              ent("Email", 45, 13), ent("Person", 0, 3)]) for _ in docs]


def test_azure_mapping_and_batching():
    out = AzureLanguageAdapter(client=FakeAzure()).predict([TEXT] * 7)
    assert len(out) == 7
    assert [s["label"] for s in out[0]] == ["AADHAAR", "PAN", "EMAIL", "PERSON"]


class FakeClaude:
    class beta:
        class messages:
            @staticmethod
            def create(**kw):
                assert kw["output_config"]["format"]["type"] == "json_schema"
                return NS(stop_reason="end_turn", content=[NS(type="text", text='{"entities": ['
                          '{"label": "AADHAAR", "text": "2345 6789 0124"}, {"label": "PAN", "text": "ABCPE1234F"},'
                          '{"label": "EMAIL", "text": "not in text"}]}')])


def test_llm_parsing():
    [spans] = LlmAdapter(client=FakeClaude()).predict([TEXT])
    assert [(TEXT[s["start"]:s["end"]], s["label"]) for s in spans] == [("2345 6789 0124", "AADHAAR"), ("ABCPE1234F", "PAN")]
    assert locate("a 1 b 1", [{"label": "PAN", "text": "1"}, {"label": "PAN", "text": "1"}]) == [(2, 3, "PAN"), (6, 7, "PAN")]


@pytest.mark.parametrize("cls,env", [(AwsComprehendAdapter, "AWS_ACCESS_KEY_ID"), (GoogleDlpAdapter, "GOOGLE_CLOUD_PROJECT"),
                                     (AzureLanguageAdapter, "AZURE_LANGUAGE_KEY"), (LlmAdapter, "ANTHROPIC_API_KEY")])
def test_skip_without_credentials(monkeypatch, cls, env):
    for v in ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION", "AWS_DEFAULT_REGION", "GOOGLE_APPLICATION_CREDENTIALS",
              "GOOGLE_CLOUD_PROJECT", "AZURE_LANGUAGE_ENDPOINT", "AZURE_LANGUAGE_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_PROFILE"]:
        monkeypatch.delenv(v, raising=False)
    with pytest.raises(SkipAdapter):
        cls().check()
