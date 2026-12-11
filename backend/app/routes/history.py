from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.entities import (
    ScheduledJob,
    PublishAttempt,
    JobStatus
)

from app.repositories.jobs import (
    begin_write,
    has_uncertain_history
)

from app.schemas.history import (
    PublishAttemptResponse,
    JobCancellationResponse
)


router = APIRouter(
    prefix="/api",
    tags=["Publishing History"]
)


@router.get(
    "/publish-attempts",
    response_model=list[PublishAttemptResponse]
)
def list_attempts(
    db: Session = Depends(get_db)
):

    query = select(
        PublishAttempt
    ).order_by(
        PublishAttempt.id.desc()
    )

    return list(
        db.scalars(query).all()
    )


@router.get(
    "/jobs/{job_id}/attempts",
    response_model=list[PublishAttemptResponse]
)
def get_job_attempts(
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

    query = select(
        PublishAttempt
    ).where(
        PublishAttempt.job_id == job_id
    ).order_by(
        PublishAttempt.attempt_number
    )

    return list(
        db.scalars(query).all()
    )


@router.post(
    "/jobs/{job_id}/cancel",
    response_model=JobCancellationResponse
)
def cancel_job(
    job_id: int,
    db: Session = Depends(get_db)
):

    begin_write(db)

    job = db.get(
        ScheduledJob,
        job_id
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Scheduled job not found."
        )

    if job.status == JobStatus.CANCELLED:

        return JobCancellationResponse(
            id=job.id,
            status="cancelled",
            message="Job already cancelled."
        )

    if job.status not in (
        JobStatus.PENDING,
        JobStatus.RETRYING
    ):

        raise HTTPException(
            status_code=409,
            detail=(
                "Only pending or retrying "
                "jobs can be cancelled."
            )
        )

    if has_uncertain_history(
        db,
        job.id
    ):

        raise HTTPException(
            status_code=409,
            detail=(
                "Job has an uncertain publishing "
                "outcome and requires reconciliation."
            )
        )

    job.status = JobStatus.CANCELLED
    job.next_attempt_at = None
    job.lease_expires_at = None

    db.commit()

    return JobCancellationResponse(
        id=job.id,
        status="cancelled",
        message="Scheduled job cancelled."
    )
