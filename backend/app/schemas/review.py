from pydantic import BaseModel, ConfigDict

from app.models.entities import VariantStatus


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: VariantStatus
    message: str
