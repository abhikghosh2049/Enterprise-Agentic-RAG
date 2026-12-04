from app.security.pii_redactor import redact_pii


def test_redact_email_and_phone():
    raw = "Reach out to Sarah Jenkins at sarah.jenkins@acme-corp.com or +1-555-019-2834."
    cleaned = redact_pii(raw)
    assert "sarah.jenkins@acme-corp.com" not in cleaned
    assert "+1-555-019-2834" not in cleaned
    assert "<EMAIL_ADDRESS>" in cleaned
    assert "<PHONE_NUMBER>" in cleaned