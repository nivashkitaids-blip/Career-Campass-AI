import json
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.database.database import Base, engine, get_db
from app.models.user import User
from app.models.assessment import Assessment
from app.models.aptitude import Aptitude
from app.models.resume import Resume

from app.schemes.schemas import (
    UserCreate,
    UserLogin,
    TokenResponse,
    TokenUser,
    ProfileUpdate,
    ProfileResponse,
    AssessmentSubmit,
    AptitudeSubmit,
    ChatMessage
)

from app.auth.security import get_password_hash, verify_password, create_access_token
from app.auth.dependencies import get_current_user

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Career Compass AI Backend",
    description="FastAPI service mapping vocational metrics, resumes, and assessments.",
    version="1.0.0"
)

# CORS configurations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for dev testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- PUBLIC VOCATIONAL CONFIG DATA ---
VOCATIONAL_QUESTIONS = [
  {
    "id": 1,
    "question": "Which of the following activities do you find most engaging?",
    "options": [
      { "key": "A", "text": "Designing systems architecture and databases", "category": "engineering" },
      { "key": "B", "text": "Analyzing business trends and defining product scopes", "category": "product" },
      { "key": "C", "text": "Writing design systems, UI components, and mockups", "category": "design" },
      { "key": "D", "text": "Researching data models and writing mathematical scripts", "category": "research" },
    ],
  },
  {
    "id": 2,
    "question": "When working in a team, what role do you naturally assume?",
    "options": [
      { "key": "A", "text": "The problem-solver who writes core code blocks", "category": "engineering" },
      { "key": "B", "text": "The strategist coordinating timelines and goals", "category": "product" },
      { "key": "C", "text": "The creative refiner polishing visual deliverables", "category": "design" },
      { "key": "D", "text": "The analyst reviewing documentation and metrics", "category": "research" },
    ],
  },
  {
    "id": 3,
    "question": "What environment keeps you most productive?",
    "options": [
      { "key": "A", "text": "Highly technical workspaces with code editors and terminals", "category": "engineering" },
      { "key": "B", "text": "Interactive stakeholder calls, boards, and design sprints", "category": "product" },
      { "key": "C", "text": "Visual workspaces, drawing tools, and CSS codebases", "category": "design" },
      { "key": "D", "text": "Quiet libraries or labs with papers and spreadsheets", "category": "research" },
    ],
  },
]

APTITUDE_QUESTIONS = [
  {
    "id": 1,
    "section": "Quantitative",
    "question": "If a machine produces 40 units in 5 hours, how many units can 3 machines produce in 10 hours?",
    "options": ["120", "240", "80", "160"],
    "correctAnswer": "240",
  },
  {
    "id": 2,
    "section": "Logical",
    "question": "All engineers are analytical. Jane is analytical. Therefore, Jane is an engineer. Is this statement logically sound?",
    "options": ["Yes, completely sound", "No, it commits the fallacy of affirming the consequent", "Only if Jane likes math", "It is sound if Jane works in tech"],
    "correctAnswer": "No, it commits the fallacy of affirming the consequent",
  },
  {
    "id": 3,
    "section": "Verbal",
    "question": "Select the word that is most opposite in meaning to 'EPHEMERAL'.",
    "options": ["Transient", "Permanent", "Ethereal", "Fleeting"],
    "correctAnswer": "Permanent",
  },
]

MOCK_CAREER_RECOMMENDATIONS = [
  {
    "title": "Cloud Solutions Architect",
    "matchScore": 97,
    "demand": "Very High",
    "salary": "$145,000",
    "description": "Design and implement secure, scalable cloud systems for enterprise applications. Bridging development, database, and DevOps layers.",
    "tags": ["Systems Design", "AWS/Azure", "DevOps", "Networking"],
  },
  {
    "title": "Data Scientist (AI/ML focus)",
    "matchScore": 92,
    "demand": "High",
    "salary": "$138,000",
    "description": "Translate large datasets into predictive machine learning insights, build custom neural nets, and implement statistical algorithms.",
    "tags": ["Python", "SQL", "Deep Learning", "Statistics"],
  },
  {
    "title": "Product Manager (Technical)",
    "matchScore": 86,
    "demand": "Moderate-High",
    "salary": "$125,000",
    "description": "Define product vision and coordinate development teams, translating market demands into clear technical tickets and roadmaps.",
    "tags": ["Product Strategy", "Agile", "UI/UX Awareness", "Analytics"],
  },
]


@app.get("/")
def root():
    return {
        "message": "Career Compass AI Backend Running 🚀",
        "swagger_docs": "/docs"
    }

# --- AUTH ROUTERS ---

@app.post("/auth/signup", status_code=status.HTTP_201_CREATED)
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists."
        )
    
    hashed = get_password_hash(user_data.password)
    new_user = User(
        full_name=user_data.name,
        email=user_data.email,
        password=hashed,
        stage=user_data.careerStage,
        role="student"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"success": True, "message": "User registered successfully"}


@app.post("/auth/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password combination."
        )
    
    token = create_access_token(data={"sub": user.email})
    return {
        "token": token,
        "user": TokenUser(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=user.role
        )
    }


@app.get("/auth/me", response_model=ProfileResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return ProfileResponse(
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role,
        stage=current_user.stage,
        education=current_user.education,
        bio=current_user.bio,
        skills=json.loads(current_user.skills),
        interests=json.loads(current_user.interests)
    )

# --- PROFILE ROUTERS ---

@app.put("/profile/update", response_model=ProfileResponse)
def update_profile(profile_data: ProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    current_user.full_name = profile_data.full_name
    current_user.stage = profile_data.stage
    current_user.education = profile_data.education
    current_user.bio = profile_data.bio
    current_user.skills = json.dumps(profile_data.skills)
    current_user.interests = json.dumps(profile_data.interests)
    
    db.commit()
    db.refresh(current_user)
    
    return ProfileResponse(
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role,
        stage=current_user.stage,
        education=current_user.education,
        bio=current_user.bio,
        skills=json.loads(current_user.skills),
        interests=json.loads(current_user.interests)
    )

# --- CAREER ASSESSMENT ROUTERS ---

@app.get("/assessment/questions")
def get_assessment_questions(current_user: User = Depends(get_current_user)):
    return VOCATIONAL_QUESTIONS


@app.post("/assessment/submit")
def submit_assessment(payload: AssessmentSubmit, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Save assessment values
    assessment_log = Assessment(
        user_id=current_user.id,
        answers=json.dumps(payload.answers),
        results=json.dumps(MOCK_CAREER_RECOMMENDATIONS)
    )
    db.add(assessment_log)
    db.commit()
    
    return {
        "matches": MOCK_CAREER_RECOMMENDATIONS,
        "timestamp": assessment_log.id
    }

# --- APTITUDE ROUTERS ---

@app.get("/aptitude/questions")
def get_aptitude_questions(current_user: User = Depends(get_current_user)):
    return APTITUDE_QUESTIONS


@app.post("/aptitude/submit")
def submit_aptitude(payload: AptitudeSubmit, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Create aptitude test scores log
    aptitude_log = Aptitude(
        user_id=current_user.id,
        score=payload.score,
        quantitative=85, # Quantitative Mock Breakdown
        logical=90,      # Logical Mock Breakdown
        verbal=75,       # Verbal Mock Breakdown
        percentile="92nd"
    )
    db.add(aptitude_log)
    db.commit()
    
    return {
        "score": aptitude_log.score,
        "quantitative": aptitude_log.quantitative,
        "logical": aptitude_log.logical,
        "verbal": aptitude_log.verbal,
        "percentile": aptitude_log.percentile
    }

# --- AI ADVISOR CHAT ---

@app.post("/advisor/chat")
def advisor_chat(payload: ChatMessage, current_user: User = Depends(get_current_user)):
    user_query = payload.message.lower()
    
    # Simple rule-based intelligent routing logic
    response_text = "I'm analyzing your queries. To build a cloud architect route, you should focus on AWS/Azure certificates, Docker, and Kubernetes. What certifications do you hold currently?"
    if "resume" in user_query or "cv" in user_query:
        response_text = "Your resume shows great fundamental programming skills in Python and SQL, but lacks containerization keywords (e.g., Docker). I recommend taking a look at our Docker course on the Resources tab to patch this gap."
    elif "aptitude" in user_query or "math" in user_query:
        response_text = f"Hello {current_user.full_name}, your Quantitative Aptitude score is very high (85th percentile)! This means analytical and data modeling careers (like ML Engineer or Quantitative Analyst) are mathematically great fits."
    elif "assessment" in user_query or "test" in user_query:
        response_text = "Your vocational assessment points heavily towards 'technical systems design' with a creative UI flair. Product Engineering or Full-Stack Solutions Architecture fits your cognitive profiles perfectly."

    return {
        "response": response_text,
        "timestamp": "now"
    }

# --- RESUME UPLOAD AND ANALYZER ---

@app.post("/resume/analyze")
def analyze_resume(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # PDF parse and gap calculation checks
    filename = file.filename
    
    # Simulated analysis parameters
    score = 82
    strengths = ["Clean layouts", "Proficient in React & Python core structures", "Solid relational database experience"]
    gaps = ["No Docker/Kubernetes containerization", "No automated testing frameworks (Jest/Pytest) mentioned", "Soft skills (collaboration) could be phrased with stronger action verbs"]
    matching_keywords = ["React", "Python", "SQL", "API Design", "Git"]
    missing_keywords = ["Docker", "Kubernetes", "TypeScript", "Jest", "CI/CD"]
    
    # Save scanning logs to Postgres Database
    resume_log = Resume(
        user_id=current_user.id,
        score=score,
        filename=filename,
        strengths=json.dumps(strengths),
        gaps=json.dumps(gaps),
        matching_keywords=json.dumps(matching_keywords),
        missing_keywords=json.dumps(missing_keywords)
    )
    db.add(resume_log)
    db.commit()
    
    return {
        "score": resume_log.score,
        "parsedName": current_user.full_name,
        "parsedEmail": current_user.email,
        "strengths": strengths,
        "gaps": gaps,
        "matchingKeywords": matching_keywords,
        "missingKeywords": missing_keywords,
        "success": True
    }