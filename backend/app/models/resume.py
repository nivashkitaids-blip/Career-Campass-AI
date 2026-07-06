from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    score = Column(Integer, default=0)
    filename = Column(String, nullable=False)
    strengths = Column(String, default="[]")
    gaps = Column(String, default="[]")
    matching_keywords = Column(String, default="[]")
    missing_keywords = Column(String, default="[]")
