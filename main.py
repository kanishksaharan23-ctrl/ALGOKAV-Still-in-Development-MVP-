import json
import os
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from .database import engine, Base, get_db
from .models import User, Problem, UserSubmission, UserProgress, RoadmapStage, StudyGroup, Bookmark
from .schemas import CodeRunRequest, CodeRunResponse, CodeSubmitRequest, CodeSubmitResponse, UserProfileUpdate
from .judge import run_single_case, evaluate_submission
from .seed_data import seed_database

app = FastAPI(
    title="ALGOKAV API",
    description="Backend API for ALGOKAV — Personalized Coding & CP Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB & Seed on startup
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    seed_database()

# Starter templates for different languages
def get_starter_code(language: str, problem_slug: str) -> str:
    lang = language.lower()
    if lang in ["cpp", "c++"]:
        return """#include <iostream>
#include <vector>
#include <string>
#include <algorithm>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    
    // Write your solution here
    
    return 0;
}"""
    elif lang in ["python", "py"]:
        return """import sys

def solve():
    # Read input from standard input
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    # Write your solution here
    pass

if __name__ == '__main__':
    solve()"""
    elif lang in ["javascript", "js"]:
        return """const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf-8').trim();
    if (!input) return;
    
    // Write your solution here
    console.log("Solution output");
}

solve();"""
    elif lang in ["java"]:
        return """import java.util.*;
import java.io.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        // Write your solution here
    }
}"""
    return "// Write your code here"

# Signature Feature: Next Best Problem Engine
def calculate_next_best_problem(db: Session, user: User) -> Optional[dict]:
    # Check if there are weak topics needing revision first
    weak_progress = db.query(UserProgress).filter(
        UserProgress.user_id == user.id,
        UserProgress.needs_revision == True
    ).first()

    target_topic = weak_progress.topic if weak_progress else user.current_stage

    # Find problems in target topic that user has not solved yet
    solved_problem_ids = db.query(UserSubmission.problem_id).filter(
        UserSubmission.user_id == user.id,
        UserSubmission.verdict == "Accepted"
    ).subquery()

    candidate = db.query(Problem).filter(
        Problem.topic == target_topic,
        ~Problem.id.in_(solved_problem_ids)
    ).order_by(Problem.order_index.asc()).first()

    # Fallback to any un-solved problem
    if not candidate:
        candidate = db.query(Problem).filter(
            ~Problem.id.in_(solved_problem_ids)
        ).first()

    if not candidate:
        candidate = db.query(Problem).first()

    if candidate:
        return {
            "id": candidate.id,
            "title": candidate.title,
            "slug": candidate.slug,
            "topic": candidate.topic,
            "difficulty": candidate.difficulty,
            "acceptance_rate": candidate.acceptance_rate,
            "reason": f"Recommended for you: Target your current roadmap focus in {candidate.topic}." if not weak_progress else f"Revision Focus: Strengthen your fundamentals in {candidate.topic}."
        }
    return None

# ======================== API ENDPOINTS ========================

@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "ALGOKAV API", "version": "1.0.0"}

@app.get("/api/user")
def get_user_profile(db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "name": user.name,
        "username": user.username,
        "email": user.email,
        "college": user.college,
        "experience_level": user.experience_level,
        "rating": user.rating,
        "current_stage": user.current_stage,
        "streak_days": user.streak_days,
        "avatar_url": user.avatar_url
    }

@app.put("/api/user")
def update_user_profile(profile: UserProfileUpdate, db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if profile.name:
        user.name = profile.name
    if profile.college:
        user.college = profile.college
    if profile.experience_level:
        user.experience_level = profile.experience_level
    db.commit()
    db.refresh(user)
    return {"message": "Profile updated", "user": user}

@app.get("/api/dashboard")
def get_student_dashboard(db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Solved & attempted counts
    solved_count = db.query(func.count(func.distinct(UserSubmission.problem_id))).filter(
        UserSubmission.user_id == user.id,
        UserSubmission.verdict == "Accepted"
    ).scalar() or 0

    attempted_count = db.query(func.count(func.distinct(UserSubmission.problem_id))).filter(
        UserSubmission.user_id == user.id
    ).scalar() or 0

    total_problems = db.query(func.count(Problem.id)).scalar() or 100

    # Topic Strengths and Weaknesses (Weakness Detector)
    progress_list = db.query(UserProgress).filter(UserProgress.user_id == user.id).all()
    topics_stat = []
    weaknesses = []
    strengths = []

    for p in progress_list:
        stat_item = {
            "topic": p.topic,
            "solved": p.solved_count,
            "total": p.total_count,
            "accuracy": p.accuracy,
            "mastery": p.mastery_level,
            "needs_revision": p.needs_revision
        }
        topics_stat.append(stat_item)
        if p.needs_revision:
            weaknesses.append({
                "topic": p.topic,
                "accuracy": p.accuracy,
                "advice": f"Your accuracy in {p.topic} is {p.accuracy}%. Review core concepts and solve 2 foundational practice problems before advancing."
            })
        elif p.accuracy >= 70:
            strengths.append(p.topic)

    # Next Best Problem
    next_problem = calculate_next_best_problem(db, user)

    # Activity Heatmap for last 28 days
    activity = []
    today = datetime.utcnow()
    for i in range(27, -1, -1):
        day = today - timedelta(days=i)
        day_str = day.strftime("%Y-%m-%d")
        # simulated counts with active streak on recent days
        count = 3 if i in [0, 1, 2, 3, 4] else (2 if i in [7, 8, 14, 15] else (1 if i in [10, 20] else 0))
        activity.append({"date": day_str, "count": count})

    # Recent Submissions
    recent_subs = db.query(UserSubmission).filter(
        UserSubmission.user_id == user.id
    ).order_by(UserSubmission.submitted_at.desc()).limit(5).all()

    formatted_subs = []
    for s in recent_subs:
        prob = db.query(Problem).filter(Problem.id == s.problem_id).first()
        formatted_subs.append({
            "id": s.id,
            "problem_title": prob.title if prob else f"Problem #{s.problem_id}",
            "problem_slug": prob.slug if prob else "",
            "verdict": s.verdict,
            "language": s.language,
            "time_ms": s.execution_time_ms,
            "submitted_at": s.submitted_at.strftime("%b %d, %H:%M")
        })

    return {
        "user": {
            "name": user.name,
            "college": user.college,
            "rating": user.rating,
            "current_stage": user.current_stage,
            "streak_days": user.streak_days,
            "experience_level": user.experience_level,
        },
        "stats": {
            "solved": solved_count,
            "attempted": attempted_count,
            "total_problems": total_problems,
            "accuracy": round((solved_count / attempted_count * 100), 1) if attempted_count > 0 else 0,
            "global_rank": 42,
            "college_rank": 4
        },
        "next_best_problem": next_problem,
        "weaknesses": weaknesses,
        "strengths": strengths,
        "topic_progress": topics_stat,
        "activity_heatmap": activity,
        "recent_submissions": formatted_subs
    }

@app.get("/api/roadmap")
def get_learning_roadmap(db: Session = Depends(get_db)):
    user = db.query(User).first()
    stages = db.query(RoadmapStage).order_by(RoadmapStage.stage_order.asc()).all()

    response_stages = []
    for s in stages:
        # Calculate problems count in stage
        stage_problems = db.query(Problem).filter(Problem.stage_id == s.stage_order).all()
        prob_ids = [p.id for p in stage_problems]
        
        solved_in_stage = 0
        if prob_ids and user:
            solved_in_stage = db.query(func.count(func.distinct(UserSubmission.problem_id))).filter(
                UserSubmission.user_id == user.id,
                UserSubmission.problem_id.in_(prob_ids),
                UserSubmission.verdict == "Accepted"
            ).scalar() or 0

        total_in_stage = len(stage_problems) or s.target_count
        completion_pct = round((solved_in_stage / total_in_stage * 100), 1) if total_in_stage > 0 else 0

        # Status: Completed, In Progress, Locked
        status = "Completed" if completion_pct >= 90 else ("In Progress" if completion_pct > 0 or s.stage_order <= 3 else "Locked")

        response_stages.append({
            "id": s.id,
            "stage_order": s.stage_order,
            "title": s.title,
            "slug": s.slug,
            "description": s.description,
            "prerequisites": s.prerequisites,
            "target_count": total_in_stage,
            "solved_count": solved_in_stage,
            "completion_percentage": completion_pct,
            "estimated_hours": s.estimated_hours,
            "icon_name": s.icon_name,
            "status": status
        })

    return {"stages": response_stages, "current_stage_order": 3}

@app.get("/api/problems")
def get_problems(
    topic: Optional[str] = None,
    difficulty: Optional[str] = None,
    search: Optional[str] = None,
    status: Optional[str] = None, # all, solved, attempted, bookmarked
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    user = db.query(User).first()
    query = db.query(Problem)

    if topic and topic.lower() != "all":
        query = query.filter(Problem.topic == topic)

    if difficulty and difficulty.lower() != "all":
        query = query.filter(Problem.difficulty == difficulty)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Problem.title.ilike(search_filter)) | 
            (Problem.tags.ilike(search_filter)) |
            (Problem.statement.ilike(search_filter))
        )

    # Get solved and bookmarked set
    solved_ids = set()
    attempted_ids = set()
    bookmarked_ids = set()

    if user:
        solved_ids = set(r[0] for r in db.query(UserSubmission.problem_id).filter(
            UserSubmission.user_id == user.id,
            UserSubmission.verdict == "Accepted"
        ).all())

        attempted_ids = set(r[0] for r in db.query(UserSubmission.problem_id).filter(
            UserSubmission.user_id == user.id
        ).all())

        bookmarked_ids = set(r[0] for r in db.query(Bookmark.problem_id).filter(
            Bookmark.user_id == user.id
        ).all())

    all_matching = query.order_by(Problem.order_index.asc()).all()

    # Filter status if requested
    if status == "solved":
        all_matching = [p for p in all_matching if p.id in solved_ids]
    elif status == "attempted":
        all_matching = [p for p in all_matching if p.id in attempted_ids and p.id not in solved_ids]
    elif status == "bookmarked":
        all_matching = [p for p in all_matching if p.id in bookmarked_ids]

    total_count = len(all_matching)
    paginated = all_matching[skip : skip + limit]

    result = []
    for p in paginated:
        p_status = "Solved" if p.id in solved_ids else ("Attempted" if p.id in attempted_ids else "Todo")
        result.append({
            "id": p.id,
            "slug": p.slug,
            "title": p.title,
            "topic": p.topic,
            "stage_id": p.stage_id,
            "difficulty": p.difficulty,
            "acceptance_rate": p.acceptance_rate,
            "tags": json.loads(p.tags) if p.tags else [],
            "source_attribution": p.source_attribution,
            "status": p_status,
            "is_bookmarked": p.id in bookmarked_ids
        })

    return {
        "total": total_count,
        "problems": result
    }

@app.get("/api/problems/{slug_or_id}")
def get_problem_detail(slug_or_id: str, db: Session = Depends(get_db)):
    user = db.query(User).first()
    problem = None

    if slug_or_id.isdigit():
        problem = db.query(Problem).filter(Problem.id == int(slug_or_id)).first()
    else:
        problem = db.query(Problem).filter(Problem.slug == slug_or_id).first()

    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    is_solved = False
    is_bookmarked = False
    last_submission = None

    if user:
        is_solved = db.query(UserSubmission).filter(
            UserSubmission.user_id == user.id,
            UserSubmission.problem_id == problem.id,
            UserSubmission.verdict == "Accepted"
        ).first() is not None

        is_bookmarked = db.query(Bookmark).filter(
            Bookmark.user_id == user.id,
            Bookmark.problem_id == problem.id
        ).first() is not None

        last_submission = db.query(UserSubmission).filter(
            UserSubmission.user_id == user.id,
            UserSubmission.problem_id == problem.id
        ).order_by(UserSubmission.submitted_at.desc()).first()

    return {
        "id": problem.id,
        "slug": problem.slug,
        "title": problem.title,
        "topic": problem.topic,
        "stage_id": problem.stage_id,
        "difficulty": problem.difficulty,
        "acceptance_rate": problem.acceptance_rate,
        "statement": problem.statement,
        "input_format": problem.input_format,
        "output_format": problem.output_format,
        "constraints": problem.constraints,
        "sample_cases": json.loads(problem.sample_cases) if problem.sample_cases else [],
        "hints": json.loads(problem.hints) if problem.hints else [],
        "editorial": problem.editorial,
        "tags": json.loads(problem.tags) if problem.tags else [],
        "prerequisites": json.loads(problem.prerequisites) if problem.prerequisites else [],
        "source_attribution": problem.source_attribution,
        "is_solved": is_solved,
        "is_bookmarked": is_bookmarked,
        "last_code": last_submission.code if last_submission else get_starter_code("cpp", problem.slug),
        "last_language": last_submission.language if last_submission else "cpp",
        "starter_templates": {
            "cpp": get_starter_code("cpp", problem.slug),
            "python": get_starter_code("python", problem.slug),
            "javascript": get_starter_code("javascript", problem.slug),
            "java": get_starter_code("java", problem.slug)
        }
    }

@app.post("/api/run", response_model=CodeRunResponse)
def run_code(req: CodeRunRequest):
    stdout, stderr, exit_code, time_ms, status = run_single_case(
        code=req.code,
        language=req.language,
        input_data=req.custom_input or "",
        timeout_sec=4.0
    )
    return {
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
        "execution_time_ms": time_ms,
        "status": status
    }

@app.post("/api/submit", response_model=CodeSubmitResponse)
def submit_solution(req: CodeSubmitRequest, db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    problem = db.query(Problem).filter(Problem.id == req.problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    # Combine sample cases and hidden test cases for judgment
    test_cases = []
    if problem.sample_cases:
        test_cases.extend(json.loads(problem.sample_cases))
    if problem.hidden_test_cases:
        test_cases.extend(json.loads(problem.hidden_test_cases))

    if not test_cases:
        test_cases = [{"input": "", "output": ""}]

    # Run evaluation
    eval_res = evaluate_submission(req.code, req.language, test_cases)

    # Save submission
    sub = UserSubmission(
        user_id=user.id,
        problem_id=problem.id,
        code=req.code,
        language=req.language,
        verdict=eval_res["verdict"],
        execution_time_ms=eval_res["execution_time_ms"],
        passed_cases=eval_res["passed_cases"],
        total_cases=eval_res["total_cases"],
        error_message=eval_res.get("error_message"),
        submitted_at=datetime.utcnow()
    )
    db.add(sub)

    # Update progress and streak
    xp = 0
    if eval_res["verdict"] == "Accepted":
        xp = 50 if problem.difficulty == "Easy" else (100 if problem.difficulty == "Medium" else 200)
        # Update user progress for this topic
        prog = db.query(UserProgress).filter(
            UserProgress.user_id == user.id,
            UserProgress.topic == problem.topic
        ).first()
        if prog:
            prog.solved_count += 1
            prog.accuracy = min(100.0, round((prog.solved_count / max(1, prog.attempted_count)) * 100, 1))
            if prog.accuracy >= 60:
                prog.needs_revision = False
        
        # User streak
        user.streak_days = max(1, user.streak_days)

    db.commit()

    next_best = calculate_next_best_problem(db, user)

    return {
        "verdict": eval_res["verdict"],
        "passed_cases": eval_res["passed_cases"],
        "total_cases": eval_res["total_cases"],
        "execution_time_ms": eval_res["execution_time_ms"],
        "error_message": eval_res.get("error_message"),
        "next_best_problem": next_best,
        "xp_gained": xp
    }

@app.post("/api/bookmark/{problem_id}")
def toggle_bookmark(problem_id: int, db: Session = Depends(get_db)):
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    existing = db.query(Bookmark).filter(
        Bookmark.user_id == user.id,
        Bookmark.problem_id == problem_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"bookmarked": False}
    else:
        new_bm = Bookmark(user_id=user.id, problem_id=problem_id)
        db.add(new_bm)
        db.commit()
        return {"bookmarked": True}

@app.get("/api/circles")
def get_study_groups(db: Session = Depends(get_db)):
    groups = db.query(StudyGroup).all()
    
    # Leaderboard data
    leaderboard = [
        {"rank": 1, "name": "Kavya S.", "college": "IIIT Trichy", "solved": 88, "rating": 1684, "badge": "Grandmaster"},
        {"rank": 2, "name": "Dev V.", "college": "IIIT Hyderabad", "solved": 82, "rating": 1640, "badge": "Master"},
        {"rank": 3, "name": "Pranav T.", "college": "IIIT Trichy", "solved": 76, "rating": 1592, "badge": "Master"},
        {"rank": 4, "name": "Arjun Sharma (You)", "college": "IIIT Trichy", "solved": 42, "rating": 1420, "badge": "Specialist"},
        {"rank": 5, "name": "Rohan M.", "college": "IIIT Trichy", "solved": 39, "rating": 1390, "badge": "Apprentice"},
        {"rank": 6, "name": "Sneha P.", "college": "NIT Trichy", "solved": 35, "rating": 1345, "badge": "Apprentice"},
        {"rank": 7, "name": "Karthik R.", "college": "IIIT Trichy", "solved": 31, "rating": 1280, "badge": "Rookie"},
    ]

    return {
        "groups": [
            {
                "id": g.id,
                "name": g.name,
                "college": g.college,
                "description": g.description,
                "members_count": g.members_count,
                "weekly_target": g.weekly_target,
                "top_coder": g.top_coder,
                "is_joined": g.is_joined
            }
            for g in groups
        ],
        "leaderboard": leaderboard
    }

@app.post("/api/circles/{group_id}/toggle")
def toggle_group_join(group_id: int, db: Session = Depends(get_db)):
    group = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Study group not found")
    
    group.is_joined = not group.is_joined
    group.members_count += 1 if group.is_joined else -1
    db.commit()
    return {"id": group.id, "is_joined": group.is_joined, "members_count": group.members_count}

@app.get("/api/analytics")
def get_analytics(db: Session = Depends(get_db)):
    user = db.query(User).first()
    progress = db.query(UserProgress).filter(UserProgress.user_id == user.id).all()

    # Topic Radar & Mastery
    radar_data = []
    for p in progress:
        radar_data.append({
            "topic": p.topic,
            "accuracy": p.accuracy,
            "mastery": p.mastery_level,
            "solved": p.solved_count,
            "total": p.total_count,
            "needs_revision": p.needs_revision
        })

    # Proof of Learning Badges
    badges = [
        {"id": "b1", "title": "Syntax & Logic Pioneer", "description": "Solved 10+ programming fundamental problems", "unlocked": True, "date": "2026-10-15"},
        {"id": "b2", "title": "5-Day Coding Streak", "description": "Maintained continuous daily practice for 5 days", "unlocked": True, "date": "2026-10-22"},
        {"id": "b3", "title": "Two-Pointers Specialist", "description": "Mastered two-pointer and sliding window patterns", "unlocked": True, "date": "2026-10-20"},
        {"id": "b4", "title": "Binary Search Conqueror", "description": "Solved monotonic predicates and rotated array questions", "unlocked": False, "progress": "6/10"},
        {"id": "b5", "title": "Graph & Tree Explorer", "description": "Completed BFS/DFS traversals and topological sorting", "unlocked": False, "progress": "2/10"},
        {"id": "b6", "title": "AlgoZenith Advanced CP", "description": "Conquered Segment Trees & Mo's Algorithm challenges", "unlocked": False, "progress": "1/15"}
    ]

    return {
        "user_rating": user.rating,
        "radar_data": radar_data,
        "badges": badges,
        "learning_proof": {
            "certificate_id": f"ALGOKAV-IIITT-{user.id:04d}",
            "verified_skills": ["C++ STL", "Prefix Sums", "Two Pointers", "Kadane's Algorithm", "Binary Search"],
            "issued_to": user.name,
            "college": user.college,
            "total_verified_submissions": 42
        }
    }
