from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.entities import ScheduledJob

from app.schemas.scheduling import (
    ScheduleRequest,
    ScheduledJobResponse
)

from app.services.scheduling import (
    create_scheduled_job
)


router = APIRouter(
    prefix="/api",
    tags=["Scheduling"]
)


@router.post(
    "/schedule",
    response_model=ScheduledJobResponse,
    status_code=201
)
def schedule_variant(
    data: ScheduleRequest,
    db: Session = Depends(get_db)
):
    return create_scheduled_job(
        db,
        data.variant_id,
        data.scheduled_at
    )


@router.get(
    "/jobs",
    response_model=list[ScheduledJobResponse]
)
def list_jobs(
    db: Session = Depends(get_db)
):
    return db.scalars(
        select(ScheduledJob)
        .order_by(ScheduledJob.id.desc())
    ).all()


@router.get(
    "/jobs/{job_id}",
    response_model=ScheduledJobResponse
)
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = db.get(
        ScheduledJob,
        job_id
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Scheduled job not found."
        )

    return job
