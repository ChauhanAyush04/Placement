from fastapi import APIRouter
from typing import List, Optional
from app.mcp_tools import placement_query
from app.chat_service import chat_with_user

router = APIRouter()

# ---------- Placement Query API ----------
@router.post("/placement-query")
def placement_query_api(
    skills: Optional[List[str]] = None,
    cgpa: Optional[float] = None,
    role: Optional[str] = None,
    company: Optional[str] = None
):
    """
    Direct placement query (no OpenAI).
    Used for filters, forms, dashboards.
    """
    return placement_query(
        skills=skills,
        cgpa=cgpa,
        role=role,
        company=company
    )


# ---------- Chat API ----------
@router.post("/chat")
def chat_api(message: str):
    """
    Chat endpoint for frontend chatbot UI.
    """
    return chat_with_user(message)
