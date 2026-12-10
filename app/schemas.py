"""요청/응답 모델과 입력 검증."""
from pydantic import BaseModel, StrictInt, StrictStr, field_validator


class RequestIn(BaseModel):
    item_name: StrictStr
    quantity: StrictInt

    @field_validator("item_name")
    @classmethod
    def _validate_item_name(cls, value: str) -> str:
        value = value.strip()
        if not 1 <= len(value) <= 100:
            raise ValueError("item_name length")
        return value

    @field_validator("quantity")
    @classmethod
    def _validate_quantity(cls, value: int) -> int:
        if not 1 <= value <= 100:
            raise ValueError("quantity range")
        return value


class RequestOut(BaseModel):
    id: int
    item_name: str
    quantity: int
    status: str
