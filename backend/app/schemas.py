# backend/app/schemas.py
from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str

class RecordCreate(BaseModel):
    title: str
    original_text: str

class RecordOut(BaseModel):
    id: int
    title: str
    original_text: str
    summary: Optional[str]
    key_terms: Optional[str]
    created_at: Optional[str]
