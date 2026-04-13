from app.rules import generate_findings_for_paragraph


def test_rule_engine_generates_and_caps_at_two():
    matches = generate_findings_for_paragraph("audit incident haftung")
    assert len(matches) == 2
