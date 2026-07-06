from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    careerStage: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenUser(BaseModel):
    id: int
    full_name: str
    email: str
    role: str

class TokenResponse(BaseModel):
    token: str
    user: TokenUser

class ProfileUpdate(BaseModel):
    full_name: str
    stage: str
    education: str
    bio: Optional[str] = ""
    skills: List[str] = []
    interests: List[str] = []

class ProfileResponse(BaseModel):
    full_name: str
    email: str
    role: str
    stage: str
    education: str
    bio: str
    skills: List[str]
    interests: List[str]

class ChatMessage(BaseModel):
    message: str
    history: List[Dict[str, str]] = []

class AssessmentSubmit(BaseModel):
    answers: Dict[str, Any]

class AptitudeSubmit(BaseModel):
    answers: Dict[str, Any]
    score: int
