from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import uuid4

app = FastAPI()

# In-memory database
candidates_db = []

# Valid statuses
VALID_STATUSES = {"applied", "interview", "selected", "rejected"}

# Models
class Candidate(BaseModel):
    name: str
    email: EmailStr
    skill: str
    status: str

class StatusUpdate(BaseModel):
    status: str

# 1. Create Candidate
@app.post("/candidates")
def create_candidate(candidate: Candidate):
    if candidate.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")

    new_candidate = candidate.dict()
    new_candidate["id"] = str(uuid4())

    candidates_db.append(new_candidate)
    return new_candidate

# 2. Get All Candidates (with optional filter)
@app.get("/candidates")
def get_candidates(status: Optional[str] = Query(None)):
    if status:
        return [c for c in candidates_db if c["status"] == status]
    return candidates_db

# 3. Update Candidate Status
@app.put("/candidates/{candidate_id}/status")
def update_status(candidate_id: str, update: StatusUpdate):
    if update.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")

    for candidate in candidates_db:
        if candidate["id"] == candidate_id:
            candidate["status"] = update.status
            return candidate

    raise HTTPException(status_code=404, detail="Candidate not found")