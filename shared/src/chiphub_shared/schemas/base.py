from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")


class ApiFileSchema(Contract):
    id: int
    file_id: str
    name: str
    content_type: str
    size: int
    sha256: str
