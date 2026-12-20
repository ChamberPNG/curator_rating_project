from fastapi.responses import FileResponse
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import Base, engine, get_db
from app import models, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Curator Rating API",
    description="Сервис учёта и расчёта рейтинга кураторов учебных групп",
    version="1.0.0"
)

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse("static/index.html")

@app.post("/curators", response_model=schemas.CuratorOut, tags=["Curators"])
def create_curator(payload: schemas.CuratorCreate, db: Session = Depends(get_db)):
    curator = models.Curator(**payload.model_dump())
    db.add(curator)
    db.commit()
    db.refresh(curator)
    return curator

@app.get("/curators", response_model=list[schemas.CuratorOut], tags=["Curators"])
def list_curators(db: Session = Depends(get_db)):
    return db.query(models.Curator).all()

@app.post("/criteria", response_model=schemas.CriterionOut, tags=["Criteria"])
def create_criterion(payload: schemas.CriterionCreate, db: Session = Depends(get_db)):
    criterion = models.Criterion(**payload.model_dump())
    db.add(criterion)
    db.commit()
    db.refresh(criterion)
    return criterion

@app.get("/criteria", response_model=list[schemas.CriterionOut], tags=["Criteria"])
def list_criteria(db: Session = Depends(get_db)):
    return db.query(models.Criterion).all()

@app.post("/activities", response_model=schemas.ActivityOut, tags=["Activities"])
def submit_activity(payload: schemas.ActivityCreate, db: Session = Depends(get_db)):
    if not db.get(models.Curator, payload.curator_id):
        raise HTTPException(status_code=404, detail="Куратор не найден")
    if not db.get(models.Criterion, payload.criterion_id):
        raise HTTPException(status_code=404, detail="Критерий не найден")

    activity = models.ActivityLog(**payload.model_dump())
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity

@app.patch("/activities/{activity_id}/status", response_model=schemas.ActivityOut, tags=["Activities"])
def moderate_activity(
    activity_id: int,
    payload: schemas.ActivityStatusUpdate,
    db: Session = Depends(get_db)
):
    activity = db.get(models.ActivityLog, activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Запись об активности не найдена")

    activity.status = payload.status
    db.commit()
    db.refresh(activity)
    return activity

@app.get("/activities", response_model=list[schemas.ActivityOut], tags=["Activities"])
def list_activities(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(models.ActivityLog)
    if status:
        query = query.filter(models.ActivityLog.status == status)
    return query.all()

@app.patch("/curators/{curator_id}", response_model=schemas.CuratorOut, tags=["Curators"])
def update_curator(
    curator_id: int,
    payload: schemas.CuratorUpdate,
    db: Session = Depends(get_db)
):
    curator = db.get(models.Curator, curator_id)
    if not curator:
        raise HTTPException(status_code=404, detail="Куратор не найден")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(curator, field, value)

    db.commit()
    db.refresh(curator)
    return curator

@app.patch("/criteria/{criterion_id}", response_model=schemas.CriterionOut, tags=["Criteria"])
def update_criterion(
    criterion_id: int,
    payload: schemas.CriterionUpdate,
    db: Session = Depends(get_db)
):
    criterion = db.get(models.Criterion, criterion_id)
    if not criterion:
        raise HTTPException(status_code=404, detail="Критерий не найден")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(criterion, field, value)

    db.commit()
    db.refresh(criterion)
    return criterion

@app.patch("/activities/{activity_id}", response_model=schemas.ActivityOut, tags=["Activities"])
def update_activity(
    activity_id: int,
    payload: schemas.ActivityUpdate,
    db: Session = Depends(get_db)
):
    activity = db.get(models.ActivityLog, activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Запись об активности не найдена")

    data = payload.model_dump(exclude_unset=True)
    if "curator_id" in data and not db.get(models.Curator, data["curator_id"]):
        raise HTTPException(status_code=404, detail="Куратор не найден")
    if "criterion_id" in data and not db.get(models.Criterion, data["criterion_id"]):
        raise HTTPException(status_code=404, detail="Критерий не найден")

    for field, value in data.items():
        setattr(activity, field, value)

    db.commit()
    db.refresh(activity)
    return activity

@app.get("/rating", response_model=list[schemas.CuratorRatingItem], tags=["Rating"])
def get_rating(department: str | None = None, db: Session = Depends(get_db)):
    query = (
        db.query(
            models.Curator.id,
            models.Curator.full_name,
            models.Curator.department,
            models.Curator.group_name,
            func.count(models.ActivityLog.id).label("approved_activities"),
            func.coalesce(
                func.sum(models.Criterion.base_points * models.Criterion.weight), 0.0
            ).label("total_score"),
        )
        .outerjoin(
            models.ActivityLog,
            (models.ActivityLog.curator_id == models.Curator.id)
            & (models.ActivityLog.status == "approved"),
        )
        .outerjoin(models.Criterion, models.Criterion.id == models.ActivityLog.criterion_id)
        .group_by(models.Curator.id)
    )

    if department:
        query = query.filter(models.Curator.department == department)

    rows = query.order_by(func.coalesce(func.sum(models.Criterion.base_points * models.Criterion.weight), 0.0).desc()).all()

    return [
        schemas.CuratorRatingItem(
            rank=idx,
            curator_id=row.id,
            full_name=row.full_name,
            department=row.department,
            group_name=row.group_name,
            approved_activities=row.approved_activities,
            total_score=round(float(row.total_score), 2),
        )
        for idx, row in enumerate(rows, start=1)
    ]