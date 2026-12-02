import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.mark.parametrize("size", [0, -32, 641, 650])
def test_model_input_size_must_be_a_positive_multiple_of_32(size: int) -> None:
    with pytest.raises(ValidationError, match="positive multiple of 32"):
        Settings(_env_file=None, model_input_size=size)


@pytest.mark.parametrize("size", [32, 416, 640, 1280])
def test_model_input_size_accepts_yolox_stride_aligned_values(size: int) -> None:
    configured = Settings(_env_file=None, model_input_size=size)

    assert configured.model_input_size == size
