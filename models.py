# models.py
from pydantic import BaseModel, EmailStr, Field


class CreateOrgRequest(BaseModel):
    organization_name: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    password: str = Field(..., min_length=6)
