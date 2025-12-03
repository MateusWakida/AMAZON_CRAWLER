import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db import engine, Base, get_db
from app import models, schemas
from app import schemas

app = FastAPI(title="Amazon Distributed Crawler")


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def healthcheck():
    return {"status": "ok"}

@app.post("/sites-url", response_model=schemas.SiteOut, status_code=status.HTTP_201_CREATED)
async def create_site(payload: schemas.SiteCreate, db: AsyncSession = Depends(get_db)):
    site = models.Site(
        name=payload.name,
        base_url=str(payload.base_url),
    )
    db.add(site)
    await db.commit()
    await db.refresh(site)
    return site


@app.get("/sites-url", response_model=list[schemas.SiteOut])
async def list_sites(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Site))
    sites = result.scalars().all()
    return sites

@app.post("/products", response_model=schemas.ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product(payload: schemas.ProductCreate, db: AsyncSession = Depends(get_db),):
    site = await db.get(models.Site, payload.site_id)
    if not site:
        raise HTTPException(status_code=404, detail="Site não encontrado")

    product = models.Product(
        site_id=payload.site_id,
        asin=payload.asin,
        url=str(payload.url),
        name=payload.name,
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product

@app.get("/products", response_model=list[schemas.ProductOut])
async def list_products(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Product))
    products = result.scalars().all()
    return products

@app.post("/jobs", response_model=schemas.JobOut, status_code=status.HTTP_201_CREATED)
async def create_job(payload: schemas.JobCreate, db: AsyncSession = Depends(get_db),):
    product = await db.get(models.Product, payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    job = models.CrawlJob(
        product_id=product.id,
        status="pending",
        total_tasks=1,
        finished_tasks=0,
    )
    db.add(job)
    await db.flush()

    task = models.CrawlTask(
        job_id=job.id,
        task_type="check_price",
        status="pending",
        attempts=0,
        max_attempts=3,
    )
    db.add(task)

    await db.commit()
    await db.refresh(job)

    return job

@app.get("/jobs", response_model=list[schemas.JobOut])
async def list_jobs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.CrawlJob))
    jobs = result.scalars().all()
    return jobs

@app.get("/jobs/{job_id}/tasks", response_model=list[schemas.TaskOut])
async def list_job_tasks(job_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(models.CrawlTask).where(models.CrawlTask.job_id == job_id)
    result = await db.execute(stmt)
    tasks = result.scalars().all()
    return tasks

@app.get("/products/{product_id}/snapshots", response_model=list[schemas.SnapshotOut])
async def list_product_snapshots(product_id: int, db: AsyncSession = Depends(get_db),):
    product = await db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    stmt = (
        select(models.ProductSnapshot)
        .where(models.ProductSnapshot.product_id == product_id)
        .order_by(models.ProductSnapshot.collected_at.desc())
    )
    result = await db.execute(stmt)
    snapshots = result.scalars().all()
    return snapshots

@app.post("/jobs/{job_id}/reprocess", response_model=schemas.JobOut)
async def reprocess_job(job_id: int, db: AsyncSession = Depends(get_db),):
    old_job = await db.get(models.CrawlJob, job_id)
    if not old_job:
        raise HTTPException(status_code=404, detail="Job não encontrado")

    product = await db.get(models.Product, old_job.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produto do job não encontrado")

    new_job = models.CrawlJob(
        product_id=product.id,
        status="pending",
        total_tasks=1,
        finished_tasks=0,
    )
    db.add(new_job)
    await db.flush()

    new_task = models.CrawlTask(
        job_id=new_job.id,
        task_type="check_price",
        status="pending",
        attempts=0,
        max_attempts=3,
    )
    db.add(new_task)

    await db.commit()
    await db.refresh(new_job)

    return new_job

@app.post("/products/{product_id}/jobs", response_model=schemas.JobOut, status_code=status.HTTP_201_CREATED)
async def create_job_for_product(product_id: int, db: AsyncSession = Depends(get_db),):
    product = await db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    job = models.CrawlJob(
        product_id=product.id,
        status="pending",
        total_tasks=1,
        finished_tasks=0,
    )
    db.add(job)
    await db.flush()

    task = models.CrawlTask(
        job_id=job.id,
        task_type="check_price",
        status="pending",
        attempts=0,
        max_attempts=3,
    )
    db.add(task)

    await db.commit()
    await db.refresh(job)

    return job

if __name__ == "__main__":
    uvicorn.run("app.main:app", reload=True)
