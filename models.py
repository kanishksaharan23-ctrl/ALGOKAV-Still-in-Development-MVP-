from sqlalchemy import Column, Integer, String, Text, Boolean, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    name = Column(String(100), default="Algo Explorer")
    email = Column(String(100), unique=True, index=True)
    college = Column(String(100), default="IIIT Trichy")
    experience_level = Column(String(50), default="Beginner") # Beginner, Intermediate, Advanced
    rating = Column(Integer, default=1200)
    current_stage = Column(String(100), default="Programming Fundamentals")
    streak_days = Column(Integer, default=3)
    last_active_date = Column(String(50), default=datetime.utcnow().strftime("%Y-%m-%d"))
    avatar_url = Column(String(255), default="https://api.dicebear.com/7.x/bottts/svg?seed=AlgoKav")
    created_at = Column(DateTime, default=datetime.utcnow)

    submissions = relationship("UserSubmission", back_populates="user")
    bookmarks = relationship("Bookmark", back_populates="user")

class Problem(Base):
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(120), unique=True, index=True)
    title = Column(String(200), index=True)
    topic = Column(String(100), index=True)
    stage_id = Column(Integer, default=1)
    difficulty = Column(String(20), default="Easy") # Easy, Medium, Hard
    acceptance_rate = Column(Float, default=75.0)
    
    statement = Column(Text)
    input_format = Column(Text)
    output_format = Column(Text)
    constraints = Column(Text)
    
    # JSON strings
    sample_cases = Column(Text) # [{"input": "...", "output": "...", "explanation": "..."}]
    hidden_test_cases = Column(Text) # [{"input": "...", "output": "..."}]
    hints = Column(Text) # ["Hint 1", "Hint 2"]
    editorial = Column(Text)
    tags = Column(Text) # ["array", "prefix-sum"]
    prerequisites = Column(Text) # ["loops", "basic math"]
    source_attribution = Column(String(150), default="ALGOKAV Core")
    
    order_index = Column(Integer, default=0)

    submissions = relationship("UserSubmission", back_populates="problem")

class UserSubmission(Base):
    __tablename__ = "user_submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    problem_id = Column(Integer, ForeignKey("problems.id"))
    code = Column(Text)
    language = Column(String(20)) # cpp, python, java, javascript
    verdict = Column(String(50)) # Accepted, Wrong Answer, Compilation Error, Time Limit Exceeded
    execution_time_ms = Column(Integer, default=0)
    memory_kb = Column(Integer, default=0)
    passed_cases = Column(Integer, default=0)
    total_cases = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    submitted_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="submissions")
    problem = relationship("Problem", back_populates="submissions")

class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, default=1)
    topic = Column(String(100), index=True)
    solved_count = Column(Integer, default=0)
    attempted_count = Column(Integer, default=0)
    total_count = Column(Integer, default=15)
    accuracy = Column(Float, default=0.0)
    mastery_level = Column(String(50), default="Rookie") # Rookie, Apprentice, Specialist, Master
    needs_revision = Column(Boolean, default=False) # Weakness Detector

class RoadmapStage(Base):
    __tablename__ = "roadmap_stages"

    id = Column(Integer, primary_key=True, index=True)
    stage_order = Column(Integer, unique=True)
    title = Column(String(150))
    slug = Column(String(150))
    description = Column(Text)
    prerequisites = Column(String(255))
    target_count = Column(Integer, default=15)
    estimated_hours = Column(Integer, default=12)
    icon_name = Column(String(50), default="Code")

class StudyGroup(Base):
    __tablename__ = "study_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150))
    college = Column(String(150), default="IIIT Trichy")
    description = Column(Text)
    members_count = Column(Integer, default=1)
    weekly_target = Column(String(200))
    top_coder = Column(String(100), default="Kavya S.")
    is_joined = Column(Boolean, default=False)

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    problem_id = Column(Integer, ForeignKey("problems.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="bookmarks")
