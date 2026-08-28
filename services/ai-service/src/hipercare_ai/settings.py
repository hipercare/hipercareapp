from __future__ import annotations

from functools import lru_cache

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AI_", case_sensitive=False)

    environment: str = "development"
    service_token: SecretStr = SecretStr("local-ai-service-token-change-me")
    model_calls_enabled: bool = False
    approved_use_cases: str = ""
    hiperhealth_execution_enabled: bool = False
    approved_hiperhealth_stages: str = ""
    approved_pipeline_versions: str = ""

    @model_validator(mode="after")
    def reject_unsafe_production_defaults(self) -> Settings:
        if self.environment in {"staging", "production"}:
            if self.service_token.get_secret_value() == "local-ai-service-token-change-me":
                raise ValueError("AI_SERVICE_TOKEN must come from the deployment secret store")
            if self.model_calls_enabled and not self.approved_use_cases.strip():
                raise ValueError("Model calls require at least one explicitly approved use case")
            if self.hiperhealth_execution_enabled and (
                not self.approved_hiperhealth_stages.strip()
                or not self.approved_pipeline_versions.strip()
            ):
                raise ValueError(
                    "HiperHealth execution requires approved stages and pipeline versions"
                )
        return self

    @property
    def approved_use_case_set(self) -> frozenset[str]:
        return frozenset(
            value.strip() for value in self.approved_use_cases.split(",") if value.strip()
        )

    @property
    def approved_hiperhealth_stage_set(self) -> frozenset[str]:
        return frozenset(
            value.strip() for value in self.approved_hiperhealth_stages.split(",") if value.strip()
        )

    @property
    def approved_pipeline_version_set(self) -> frozenset[str]:
        return frozenset(
            value.strip() for value in self.approved_pipeline_versions.split(",") if value.strip()
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


async def settings_dependency() -> Settings:
    return get_settings()
