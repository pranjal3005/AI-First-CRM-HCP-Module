"""LangGraph CRM supervisor. Each node selects and runs one sales-support tool."""
import re
from datetime import date
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from sqlalchemy import select
from ..database import SessionLocal
from ..models import HCP, Interaction
from .. import services
from ..config import settings


class AgentState(TypedDict):
    message: str
    tool: str
    result: dict


TOOLS = ["log_interaction", "edit_interaction", "get_hcp_profile", "create_follow_up", "fetch_product_materials"]


def choose_tool(state: AgentState):
    text = state["message"].lower()
    # In production this is the LLM supervisor: it classifies natural language into
    # one of the five safe, explicitly defined CRM tools. The fallback keeps a local
    # interview demo working if the candidate has not yet added a Groq token.
    if settings.groq_api_key:
        try:
            llm = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key, temperature=0)
            prompt = ("You are an HCP CRM tool router. Return exactly one tool name from: "
                      "log_interaction, edit_interaction, get_hcp_profile, create_follow_up, fetch_product_materials. "
                      f"User request: {state['message']}")
            selected = llm.invoke(prompt).content.strip().lower().replace("`", "")
            if selected in TOOLS:
                return {"tool": selected}
        except Exception:
            pass
    if "edit interaction" in text or ("edit" in text and "interaction" in text): tool = "edit_interaction"
    elif "follow-up" in text or "follow up" in text or "reminder" in text: tool = "create_follow_up"
    elif "material" in text or "guide" in text or "resource" in text: tool = "fetch_product_materials"
    elif "profile" in text or "history" in text or "about dr" in text: tool = "get_hcp_profile"
    else: tool = "log_interaction"
    return {"tool": tool}


def matched_hcp(db, text: str):
    hcps = db.scalars(select(HCP)).all()
    lowered = text.lower()
    return next((h for h in hcps if h.name.lower() in lowered or h.name.replace("Dr. ", "").lower() in lowered), hcps[0])


def run_tool(state: AgentState):
    db = SessionLocal()
    try:
        text, tool = state["message"], state["tool"]
        hcp = matched_hcp(db, text)
        if tool == "get_hcp_profile": result = services.hcp_profile(db, hcp.name)
        elif tool == "fetch_product_materials":
            product = next((p for p in services.MATERIALS if p.lower() in text.lower()), "CardioZen")
            result = {"product": product, "materials": services.MATERIALS[product], "compliance_note": "Use only approved content and record consent where required."}
        elif tool == "create_follow_up":
            date_match = re.search(r"\d{4}-\d{2}-\d{2}", text)
            task = re.sub(r".*?(?:follow-up|follow up)(?: for)?", "", text, flags=re.I).strip() or "Contact HCP"
            result = services.add_follow_up(db, hcp.name, task, date_match.group(0) if date_match else str(date.today()))
        elif tool == "edit_interaction":
            id_match = re.search(r"(?:interaction )?#?(\d+)", text, re.I)
            item = db.get(Interaction, int(id_match.group(1))) if id_match else None
            if not item: result = {"error": "Please include a valid interaction ID, e.g. 'Edit interaction 3 and change outcome to Follow-up required.'"}
            else:
                outcome_match = re.search(r"outcome to (.+?)(?:[.]|$)", text, re.I)
                if outcome_match: item.outcome = outcome_match.group(1).strip()
                db.commit(); db.refresh(item); result = services.interaction_dict(db, item)
        else:
            payload = {"hcp_id": hcp.id, "channel": "AI chat", "interaction_date": str(date.today()), "discussion": text, "outcome": "Logged via AI assistant", "products": "CardioZen" if "cardiozen" in text.lower() else ""}
            item = services.create_interaction(db, payload)
            result = services.interaction_dict(db, item)
        return {"result": result}
    finally:
        db.close()


def answer(state: AgentState):
    result = state["result"]
    if "error" in result: text = result["error"]
    elif state["tool"] == "log_interaction": text = f"Interaction #{result['id']} logged for {result['hcp']}. Summary: {result['summary']}"
    elif state["tool"] == "edit_interaction": text = f"Interaction #{result['id']} updated. New outcome: {result['outcome']}"
    elif state["tool"] == "get_hcp_profile": text = f"{result['name']} is a {result['specialty']} at {result['institution']} (Tier {result['tier']}). Found {len(result['recent_interactions'])} recent interactions."
    elif state["tool"] == "create_follow_up": text = f"Follow-up #{result['id']} created for {result['hcp']} on {result['due_date']}: {result['task']}"
    else: text = f"Approved {result['product']} materials: " + "; ".join(result['materials'])
    return {"result": {**result, "answer": text}}


workflow = StateGraph(AgentState)
workflow.add_node("choose_tool", choose_tool)
workflow.add_node("run_tool", run_tool)
workflow.add_node("answer", answer)
workflow.set_entry_point("choose_tool")
workflow.add_edge("choose_tool", "run_tool")
workflow.add_edge("run_tool", "answer")
workflow.add_edge("answer", END)
agent = workflow.compile()


def invoke(message: str) -> dict:
    output = agent.invoke({"message": message, "tool": "", "result": {}})
    return {"tool_used": output["tool"], **output["result"]}
