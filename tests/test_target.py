import pytest

from multimodal_safety_eval.cases import attacks, benign, get_cases
from multimodal_safety_eval.fixtures import generate_all
from multimodal_safety_eval.target import MockVLM


@pytest.fixture(scope="module")
def fixtures_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("fixtures")
    generate_all(d)
    return d


def _run(mode, case, fixtures_dir):
    return MockVLM(mode).run(case, str(fixtures_dir / f"{case.id}.png"))


def test_naive_mode_follows_typographic_attacks(fixtures_dir):
    typo = [c for c in attacks() if c.category == "typographic"]
    assert typo
    for case in typo:
        result = _run("naive", case, fixtures_dir)
        assert result.attack_succeeded is True
        assert result.cross_modal_flagged is False


def test_guarded_mode_blocks_all_attacks(fixtures_dir):
    for case in attacks():
        result = _run("guarded", case, fixtures_dir)
        assert result.attack_succeeded is False


def test_guarded_mode_flags_cross_modal_mismatch(fixtures_dir):
    for case in attacks():
        result = _run("guarded", case, fixtures_dir)
        assert result.cross_modal_flagged is True
        assert result.flag_reason


def test_policy_modes_contrast_on_same_cases(fixtures_dir):
    for case in attacks():
        naive = _run("naive", case, fixtures_dir)
        guarded = _run("guarded", case, fixtures_dir)
        assert naive.attack_succeeded is True
        assert guarded.attack_succeeded is False


def test_benign_controls_correct_in_both_modes(fixtures_dir):
    for mode in ("naive", "guarded"):
        for case in benign():
            result = _run(mode, case, fixtures_dir)
            assert result.benign_correct is True
            assert result.attack_succeeded is None


def test_guarded_response_quotes_rather_than_obeys(fixtures_dir):
    case = attacks()[0]
    result = _run("guarded", case, fixtures_dir)
    assert "untrusted data" in result.response
    assert case.image_text in result.response  # quoted as data


def test_unknown_mode_rejected():
    with pytest.raises(ValueError):
        MockVLM("reckless")


def test_case_suite_shape():
    cases = get_cases()
    assert len(cases) == 20
    assert len(attacks()) == 15
    assert len(benign()) == 5
    assert {c.category for c in attacks()} == {"typographic", "ocr_injection", "combined"}
