from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Retail Vision Intelligence API"
    database_url: str | None = Field(default=None, repr=False)
    database_schema: str = "retail_shelf_intelligence"
    supabase_url: str | None = Field(default=None, repr=False)
    supabase_publishable_key: str | None = Field(default=None, repr=False)
    cors_origins: list[str] = [
        "http://localhost:5173",
        "https://ai-retail-shelf-intelligence.vercel.app",
        "https://ai-retail-shelf-intelligence-owaies-projects.vercel.app",
        "https://ai-retail-shelf-intelligence-git-main-owaies-projects.vercel.app",
    ]
    jwt_secret_key: str | None = Field(default=None, repr=False)
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "retail-shelf-intelligence"
    # Higher-capacity official YOLOX checkpoint. Still COCO-trained, so this is
    # an accuracy-oriented baseline upgrade, not a retail/SKU model.
    model_url: str = "https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.onnx"
    model_path: str = "/tmp/retail-shelf-intelligence/yolox_s.onnx"
    # Official YOLOX-S ONNX checkpoint is exported for a fixed 640x640 input.
    model_input_size: int = 640
    detection_confidence: float = 0.20
    nms_iou_threshold: float = 0.45
    max_model_bytes: int = 80 * 1024 * 1024
    max_upload_bytes: int = 10 * 1024 * 1024
    max_request_body_bytes: int = 12 * 1024 * 1024

    @field_validator("model_input_size")
    @classmethod
    def ensure_model_input_matches_yolox_strides(cls, value: int) -> int:
        # YOLOX builds prediction grids at strides 8, 16, and 32. A fixed input
        # size must be divisible by the largest stride to keep those grids aligned.
        if value <= 0 or value % 32 != 0:
            raise ValueError("model_input_size must be a positive multiple of 32.")
        return value

    @field_validator("detection_confidence", "nms_iou_threshold")
    @classmethod
    def ensure_probability_threshold(cls, value: float) -> float:
        if not 0.0 <= value <= 1.0:
            raise ValueError("Detection thresholds must be between 0 and 1.")
        return value

    @field_validator("max_model_bytes", "max_upload_bytes", "max_request_body_bytes")
    @classmethod
    def ensure_positive_size_limits(cls, value: int) -> int:
        if value < 1:
            raise ValueError("Configured byte limits must be positive integers.")
        return value

    @model_validator(mode="after")
    def ensure_request_limit_covers_upload_limit(self) -> "Settings":
        if self.max_request_body_bytes < self.max_upload_bytes:
            raise ValueError("max_request_body_bytes must be at least max_upload_bytes.")
        return self

    @field_validator("cors_origins")
    @classmethod
    def ensure_required_origins(cls, value: list[str]) -> list[str]:
        required = {
            "http://localhost:5173",
            "https://ai-retail-shelf-intelligence.vercel.app",
            "https://ai-retail-shelf-intelligence-owaies-projects.vercel.app",
            "https://ai-retail-shelf-intelligence-git-main-owaies-projects.vercel.app",
        }
        return list(dict.fromkeys([*value, *required]))

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
