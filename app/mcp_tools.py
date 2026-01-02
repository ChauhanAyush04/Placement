from mcp.server.fastmcp import FastMCP
from app.db import companies

# Initialize MCP
mcp = FastMCP("placement-mcp")

@mcp.tool()
def placement_query(
    skills: list[str] | None = None,
    cgpa: float | None = None,
    role: str | None = None,
    company: str | None = None
) -> dict:
    """
    Universal placement query tool.
    Skill matching is done in Python, NOT MongoDB.
    """

    query = {}

    # Filter by CGPA
    if cgpa is not None:
        query["min_cgpa"] = {"$lte": cgpa}

    # Filter by role (case-insensitive)
    if role:
        query["role"] = {"$regex": role, "$options": "i"}

    # Filter by company (case-insensitive)
    if company:
        query["company"] = {"$regex": company, "$options": "i"}

    # Fetch from MongoDB
    results = list(companies.find(query, {"_id": 0}))

    # Normalize user skills
    user_skills = set(s.lower() for s in (skills or []))

    enriched_results = []
    all_required_skills = set()

    # Skill matching
    for r in results:
        role_skills = set(s.lower() for s in r.get("skills", []))
        all_required_skills |= role_skills

        matched = role_skills & user_skills
        missing = role_skills - user_skills

        enriched_results.append({
            **r,
            "matched_skill_count": len(matched),
            "missing_skill_count": len(missing)
        })

    # Sort companies by best skill match
    enriched_results.sort(
        key=lambda x: (-x["matched_skill_count"], x["missing_skill_count"])
    )

    # Aggregate matched & missing skills
    matched_skills = sorted(all_required_skills & user_skills)
    missing_skills = sorted(all_required_skills - user_skills)

    # Role recommendation logic
    role_scores = {}
    if skills:
        for r in companies.find({}, {"_id": 0}):
            role_skill_set = set(s.lower() for s in r.get("skills", []))
            if not role_skill_set:
                continue

            score = len(role_skill_set & user_skills) / len(role_skill_set)
            role_scores[r["role"]] = max(role_scores.get(r["role"], 0), score)

    recommended_roles = [
        {
            "role": role,
            "match_percentage": round(score * 100, 2)
        }
        for role, score in sorted(
            role_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        if score > 0
    ]

    return {
        "company_found": bool(results) if company else None,
        "matching_companies": enriched_results,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "recommended_roles": recommended_roles
    }
