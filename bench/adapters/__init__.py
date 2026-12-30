"""Adapter registry. Imports are lazy so a missing optional package only affects its own adapter."""


def _presidio():
    from .presidio_adapter import PresidioAdapter
    return PresidioAdapter()


def _gliner_multi():
    from .gliner_adapter import GlinerAdapter
    return GlinerAdapter("urchade/gliner_multi_pii-v1", "gliner-multi-pii")


def _gliner_kn():
    from .gliner_adapter import GlinerAdapter
    return GlinerAdapter("knowledgator/gliner-pii-base-v1.0", "gliner-knowledgator-pii")


def _taintwall():
    from .node_adapters import TaintwallAdapter
    return TaintwallAdapter()


def _indimask():
    from .node_adapters import IndimaskAdapter
    return IndimaskAdapter()


def _gliner_nvidia():
    from .gliner_adapter import GlinerAdapter
    return GlinerAdapter("nvidia/gliner-PII", "gliner-nvidia-pii", revision="bd23e8ef4425fd04e34c5204ab49ffaa706eae79")


def _openai_pf():
    from .hf_models import OpenAIPrivacyFilterAdapter
    return OpenAIPrivacyFilterAdapter()


def _gliner2():
    from .hf_models import Gliner2Adapter
    return Gliner2Adapter()


def _gliner2_prompts():
    from .hf_models import Gliner2Adapter
    return Gliner2Adapter("prompts")


def _chitragupta():
    from .hf_models import ChitraguptaAdapter
    return ChitraguptaAdapter()


def _maskflow():
    from .maskflow_adapter import MaskflowAdapter
    return MaskflowAdapter()


def _regex():
    from .regex_baseline import RegexBaseline
    return RegexBaseline()


def _aws():
    from .aws_comprehend import AwsComprehendAdapter
    return AwsComprehendAdapter()


def _google():
    from .google_dlp import GoogleDlpAdapter
    return GoogleDlpAdapter()


def _azure():
    from .azure_language import AzureLanguageAdapter
    return AzureLanguageAdapter()


def _llm():
    from .llm import LlmAdapter
    return LlmAdapter()


REGISTRY = {
    "regex-baseline": _regex,
    "presidio": _presidio,
    "gliner-multi-pii": _gliner_multi,
    "gliner-knowledgator-pii": _gliner_kn,
    "taintwall": _taintwall,
    "indimask": _indimask,
    "gliner-nvidia-pii": _gliner_nvidia,
    "openai-privacy-filter": _openai_pf,
    "gliner2-privacy-filter": _gliner2,
    "gliner2-privacy-filter-prompts": _gliner2_prompts,
    "chitragupta": _chitragupta,
    "maskflow": _maskflow,
    "aws": _aws,
    "google": _google,
    "azure": _azure,
    "llm": _llm,
}
