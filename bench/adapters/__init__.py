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
    "aws": _aws,
    "google": _google,
    "azure": _azure,
    "llm": _llm,
}
