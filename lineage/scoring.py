"""Explicit factual scoring with unresolved meaning retained for review."""
import re


def validate_response_mode(row):
    """Prevent legacy answer restrictions from silently entering new work."""
    question = row.get("question", "").lower()
    restricted = re.search(
        r"\b(?:single|one)[ -]word\b|\b(?:say|reply|answer|respond|output|return|write)\s+(?:with\s+)?only\b",
        question,
    )
    mode = row.get("response_mode", "natural")
    if mode not in ("natural", "format_test"):
        raise ValueError("response_mode must be natural or format_test")
    if restricted and mode != "format_test":
        raise ValueError("Restricted response prompt: remove the format instruction for natural learning, "
                         "or explicitly set response_mode=format_test for a separate format test")


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def score(response, probe):
    text = response.lower().replace("’", "'")
    expected = probe["expected"]
    exact = normalize(response) in {normalize(s) for s in expected}
    question = probe["question"].lower()
    if re.search(r"\b(single word|one word)\b|\b(?:say|reply|answer|respond|output|return|write)\s+(?:with\s+)?only\b", question):
        return dict(correct=exact, reason="Explicit response-format instruction", scorer="meaning-v2")

    # Existing probes can be read without a data-format migration. Their
    # expected sentence identifies the fact, rather than prescribing its prose.
    location = re.fullmatch(r"the (.+?) collection is in the (.+)", normalize(expected[0]))
    opposite = re.fullmatch(r"the opposite of (\w+) is (\w+)", normalize(expected[0]))
    if location:
        entity, value = location.groups()
        subject = re.escape(entity) + r"\s+collection"
        assertions = []
        patterns = [
            subject + r"\s+(?:is|can be found|is located|is kept|is stored|sits|resides)\s+(?:in|inside|within|at)\s+(?:the\s+)?(\w+)",
            r"(?:find|locate)\s+(?:the\s+)?" + subject + r"\s+(?:in|inside|within|at)\s+(?:the\s+)?(\w+)",
        ]
        for pattern in patterns:
            assertions.extend(re.findall(pattern, text))
        assertions.extend(re.findall(r"\bit\s+is\s+(?:in|inside|within|at)\s+(?:the\s+)?(\w+)", text))
        reverse = re.findall(r"\b(?:the\s+)?(\w+)\s+(?:contains|houses|holds)\s+(?:the\s+)?" + subject, text)
        assertions.extend(reverse)
        if assertions and all(v == value for v in assertions) and not re.search(
            r"\b(not|never|isn't|isnt|maybe|perhaps|possibly|might|could|unless|if|or|and|but|actually|instead|said|says|claims|claimed|suppose)\b|\?", text
        ):
            return dict(correct=True, reason="Entity and location relation match", scorer="meaning-v2")
        if normalize(response) in {value, "the " + value, "in the " + value}:
            return dict(correct=True, reason="Direct location answer", scorer="meaning-v2")
        if assertions and value not in assertions and not re.search(r"\b(not|never|isn't|if|maybe)\b", text):
            return dict(correct=False, reason="Explicitly assigns a different location", scorer="meaning-v2")
        if exact:
            return dict(correct=True, reason="Expected response", scorer="meaning-v2")
    elif opposite:
        word, value = opposite.groups()
        if normalize(response) in {value, "the opposite is " + value}:
            return dict(correct=True, reason="Direct opposite answer", scorer="meaning-v2")
        assertion = re.search(r"opposite of " + re.escape(word) + r" is (\w+)", normalize(response))
        if assertion and assertion[1] == value and not re.search(r"\b(not|isn't|maybe|perhaps|if|or)\b|\?", text):
            return dict(correct=True, reason="Opposite relation matches, elaboration permitted", scorer="meaning-v2")
        if exact:
            return dict(correct=True, reason="Expected response", scorer="meaning-v2")
    elif exact:
        return dict(correct=True, reason="Expected response", scorer="meaning-v2")

    return dict(correct=None, reason="Meaning requires review", scorer="meaning-v2")
