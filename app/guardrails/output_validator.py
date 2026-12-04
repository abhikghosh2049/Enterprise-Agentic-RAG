import re


def validate_output(final_text: str) -> tuple[bool, str]:
    """Ensures the final answer is non-empty and free of raw PII leaks."""
    if not final_text or not final_text.strip():
        return False, "Output is empty."

    email_leak = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", final_text)
    phone_leak = re.search(r"\+?\d[\d\-\s]{7,}\d", final_text)

    if email_leak or phone_leak:
        return False, "Output Validation failed: raw PII detected in final response."

    return True, "Output passed policy and PII leak checks."