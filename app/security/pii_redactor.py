import re
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

_analyzer = AnalyzerEngine()
_anonymizer = AnonymizerEngine()

TARGET_ENTITIES = ["EMAIL_ADDRESS", "PHONE_NUMBER", "PERSON", "CREDIT_CARD"]


def redact_pii(text: str) -> str:
    """Detects and masks sensitive PII entities in retrieved text."""
    results = _analyzer.analyze(text=text, entities=TARGET_ENTITIES, language="en")
    if results:
        text = _anonymizer.anonymize(text=text, analyzer_results=results).text

    # Fallback mask for fictional/non-standard phone formats (e.g., +1-555-019-2834)
    text = re.sub(r"\+?\d[\d\-\s]{7,}\d", "<PHONE_NUMBER>", text)
    return text