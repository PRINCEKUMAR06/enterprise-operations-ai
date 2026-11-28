from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user, require_roles
from ..models import AuditEvent, User, WorkItem
from ..schemas import WorkItemIn, WorkItemOut

router = APIRouter(prefix="/api/work-items", tags=["work items"])

@router.get("", response_model=list[WorkItemOut])
def list_work_items(db: Session = Depends(get_db), _user: User = Depends(get_current_user)):
    return list(db.scalars(select(WorkItem).order_by(WorkItem.created_at.desc())).all())

@router.post("", response_model=WorkItemOut, status_code=status.HTTP_201_CREATED)
def create_work_item(payload: WorkItemIn, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "engineer"))):
    item = WorkItem(**payload.model_dump(), created_by_id=user.id)
    db.add(item)
    db.flush()
    db.add(AuditEvent(actor_id=user.id, action="work_item.created", entity_type="work_item", entity_id=item.id, detail=f"severity={item.severity}"))
    db.commit()
    db.refresh(item)
    return item
