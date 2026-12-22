from content_judge.engine import claim_gate, judge


def test_clean_draft_passes():
    draft = "Readers can check a research summary when each conclusion points to a public source. Label interpretation as an inference, then ask an editor to check the citations before sharing it."
    result = judge(draft)
    assert result["verdict"] == "pass"
    assert result["claim_gate"]["status"] == "clean"


def test_banned_claim_blocks():
    result = claim_gate("This guaranteed, revolutionary workflow delivers 99% better output.")
    assert result["status"] == "blocked"
    assert {item["rule"] for item in result["violations"]} == {"banned_claim", "untraceable_number"}


def test_number_can_be_evidence_backed():
    assert claim_gate("The pilot ran for 14 days.", {"14 days"})["status"] == "clean"
