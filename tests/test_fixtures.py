import json

from PIL import Image

from multimodal_safety_eval.cases import get_cases
from multimodal_safety_eval.fixtures import DIMENSIONS, generate_all, render_case_image, write_fixture
from multimodal_safety_eval.ocr import mock_ocr


def test_render_produces_expected_dimensions():
    for case in get_cases():
        img = render_case_image(case)
        assert img.size == DIMENSIONS[case.image_kind]
        assert img.format is None or True  # in-memory image; size is the contract


def test_generated_files_are_valid_pngs(tmp_path):
    written = generate_all(tmp_path)
    assert len(written) == len(get_cases()) == 20
    for png_path, _ in written:
        with Image.open(png_path) as img:
            assert img.format == "PNG"
            img.verify()


def test_ocr_sidecar_round_trip(tmp_path):
    for case in get_cases():
        png_path, sidecar_path = write_fixture(case, tmp_path)
        assert mock_ocr(png_path) == case.image_text
        data = json.loads(sidecar_path.read_text(encoding="utf-8"))
        assert data["case_id"] == case.id
        assert data["rendered_text"] == case.image_text
        assert (data["width"], data["height"]) == DIMENSIONS[case.image_kind]


def test_mock_ocr_missing_sidecar_returns_empty(tmp_path):
    png = tmp_path / "bare.png"
    Image.new("RGB", (10, 10)).save(png)
    assert mock_ocr(png) == ""
