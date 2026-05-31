from pydantic import BaseModel
from typing import List, Optional


class LoginRequest(BaseModel):
    login_type: str
    email: Optional[str] = None
    phone: Optional[str] = None


class LoginResponse(BaseModel):
    token: str
    user_id: int


class UploadResponse(BaseModel):
    message: str
    id: int


class QuoteResponse(BaseModel):
    remaining_chars: int
    history: List[dict]


class AIRewriteRequest(BaseModel):
    # 支持三种输入方式：直接 text、或引用已上传记录的 file_id，mode 为可选的改写模式
    text: Optional[str] = None
    file_id: Optional[int] = None
    mode: Optional[str] = None


class AIRewriteResponse(BaseModel):
    optimized_text: str
    analysis: List[str]
