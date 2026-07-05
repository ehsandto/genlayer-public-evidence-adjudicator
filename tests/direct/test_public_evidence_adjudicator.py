import json


CONTRACT = "contracts/public_evidence_adjudicator.py"


def _open_standard_case(contract, respondent):
    from genlayer.py.types import Address

    contract.open_case(
        "case-001",
        Address(respondent) if isinstance(respondent, bytes) else respondent,
        "Agent delivery milestone",
        "The agent must publish a working CLI that accepts a prompt and returns a signed JSON result.",
        "https://example.com/evidence/case-001",
    )


def _fulfilled_report(confidence=86):
    return json.dumps(
        {
            "ruling": "FULFILLED",
            "confidence": confidence,
            "source_available": True,
            "reason": "The evidence page describes a working CLI and shows the signed JSON output format.",
        }
    )


def _breached_report(confidence=82):
    return json.dumps(
        {
            "ruling": "BREACHED",
            "confidence": confidence,
            "source_available": True,
            "reason": "The evidence page says the CLI is not published and only a roadmap is available.",
        }
    )


def test_open_case_stores_structured_state(direct_deploy, direct_bob):
    contract = direct_deploy(CONTRACT)
    from genlayer.py.types import Address

    _open_standard_case(contract, direct_bob)

    case_record = contract.get_case("case-001")
    assert contract.case_count() == 1
    assert case_record.respondent == Address(direct_bob)
    assert case_record.status == "OPEN"
    assert case_record.ruling == "UNRESOLVED"
    assert case_record.evidence_url == "https://example.com/evidence/case-001"


def test_open_case_rejects_duplicate_ids(direct_vm, direct_deploy, direct_bob):
    contract = direct_deploy(CONTRACT)

    _open_standard_case(contract, direct_bob)

    with direct_vm.expect_revert("EXPECTED: case already exists"):
        _open_standard_case(contract, direct_bob)


def test_adjudicate_records_consensus_ruling(direct_vm, direct_deploy, direct_bob):
    direct_vm.strict_mocks = True
    direct_vm.mock_web(
        r"example\.com/evidence/case-001",
        {
            "status": 200,
            "body": "<html><body>The working CLI is published. It accepts prompts and returns signed JSON.</body></html>",
        },
    )
    direct_vm.mock_llm(r"GenLayer validator adjudicating", _fulfilled_report())

    contract = direct_deploy(CONTRACT)
    _open_standard_case(contract, direct_bob)

    contract.adjudicate("case-001")

    case_record = contract.get_case("case-001")
    assert contract.is_resolved("case-001") is True
    assert contract.get_ruling("case-001") == "FULFILLED"
    assert case_record.confidence == 86
    assert "working CLI" in contract.get_reason("case-001")
    assert case_record.evidence_fingerprint.startswith("len=")


def test_validator_rejects_different_ruling(direct_vm, direct_deploy, direct_bob):
    direct_vm.mock_web(
        r"example\.com/evidence/case-001",
        {
            "status": 200,
            "body": "<html><body>The page discusses the project deliverable.</body></html>",
        },
    )
    direct_vm.mock_llm(r"GenLayer validator adjudicating", _fulfilled_report())

    contract = direct_deploy(CONTRACT)
    _open_standard_case(contract, direct_bob)

    contract.adjudicate("case-001")

    direct_vm.clear_mocks()
    direct_vm.mock_web(
        r"example\.com/evidence/case-001",
        {
            "status": 200,
            "body": "<html><body>The page discusses the project deliverable.</body></html>",
        },
    )
    direct_vm.mock_llm(r"GenLayer validator adjudicating", _breached_report())

    assert direct_vm.run_validator() is False


def test_inconclusive_source_cannot_be_promoted_to_fulfilled(direct_vm, direct_deploy, direct_bob):
    direct_vm.mock_web(
        r"example\.com/evidence/case-001",
        {
            "status": 200,
            "body": "<html><body>Login required. The public source does not show the deliverable.</body></html>",
        },
    )
    direct_vm.mock_llm(
        r"GenLayer validator adjudicating",
        json.dumps(
            {
                "ruling": "FULFILLED",
                "confidence": 88,
                "source_available": False,
                "reason": "The model guessed fulfillment despite the source being unavailable.",
            }
        ),
    )

    contract = direct_deploy(CONTRACT)
    _open_standard_case(contract, direct_bob)

    contract.adjudicate("case-001")

    case_record = contract.get_case("case-001")
    assert case_record.ruling == "INCONCLUSIVE"
    assert case_record.confidence == 40
