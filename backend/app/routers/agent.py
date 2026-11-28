from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user, require_roles
from ..models import AgentProposal, AuditEvent, User, WorkItem
from ..schemas import DecisionIn, ProposalOut
from ..services.agent import draft_triage

router = APIRouter(prefix="/api/agent", tags=["AI-assisted triage"])

@router.post("/proposals", response_model=ProposalOut, status_code=status.HTTP_201_CREATED)
def create_proposal(work_item_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "engineer"))):
    item = db.get(WorkItem, work_item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Work item not found")
    draft = draft_triage(item.title, item.description, item.severity)
    proposal = AgentProposal(work_item_id=item.id, summary=draft.summary, rationale=draft.rationale, suggested_action=draft.suggested_action, created_by_id=user.id, status="pending")
    db.add(proposal)
    db.flush()
    db.add(AuditEvent(actor_id=user.id, action="agent_proposal.created", entity_type="agent_proposal", entity_id=proposal.id, detail="advisory draft; no action executed"))
    db.commit()
    db.refresh(proposal)
    return proposal

@router.get("/proposals", response_model=list[ProposalOut])
def list_proposals(db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return list(db.scalars(select(AgentProposal).order_by(AgentProposal.created_at.desc())).all())

@router.post("/proposals/{proposal_id}/decision", response_model=ProposalOut)
def decide_proposal(proposal_id: int, payload: DecisionIn, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin"))):
    proposal = db.get(AgentProposal, proposal_id)
    if proposal is None:
        raise HTTPException(status_code=404, detail="Proposal not found")
    if proposal.status != "pending":
        raise HTTPException(status_code=409, detail="Only pending proposals can be decided")
    proposal.status = payload.decision
    proposal.decided_by_id = admin.id
    proposal.decision_note = payload.note.strip()
    proposal.decided_at = datetime.now(timezone.utc)
    db.add(AuditEvent(actor_id=admin.id, action=f"agent_proposal.{payload.decision}", entity_type="agent_proposal", entity_id=proposal.id, detail="decision recorded; no infrastructure action executed"))
    db.commit()
    db.refresh(proposal)
    return proposal
