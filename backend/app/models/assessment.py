from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base

class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    answers = Column(String, default="{}")
    results = Column(String, default="[]")
