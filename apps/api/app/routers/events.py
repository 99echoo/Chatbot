import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.product import Event
from app.schemas.event import EventCreate, EventResponse

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("/", response_model=EventResponse)
async def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
):
    """Log a user event (click, view, wishlist, search)"""
    db_event = Event(
        session_id=event.session_id,
        event_type=event.event_type,
        product_id=event.product_id,
        meta=json.dumps(event.meta) if event.meta else None,
    )

    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    return EventResponse(
        id=db_event.id,
        session_id=db_event.session_id,
        event_type=db_event.event_type,
        product_id=db_event.product_id,
        meta=json.loads(db_event.meta) if db_event.meta else None,
        created_at=db_event.created_at,
    )


@router.get("/session/{session_id}", response_model=list[EventResponse])
async def get_session_events(
    session_id: str,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Get events for a specific session"""
    events = (
        db.query(Event)
        .filter(Event.session_id == session_id)
        .order_by(Event.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        EventResponse(
            id=e.id,
            session_id=e.session_id,
            event_type=e.event_type,
            product_id=e.product_id,
            meta=json.loads(e.meta) if e.meta else None,
            created_at=e.created_at,
        )
        for e in events
    ]
