import asyncio
from datetime import datetime
from sqlalchemy import select
from app.db import AsyncSessionLocal
from app import models
from app.services.amazon_client import fetch_product_data
from app.core.logger import get_logger

logger = get_logger("worker")

def compute_backoff_seconds(attempts: int, base: int = 2, max_backoff: int = 60) -> int:
    backoff = base ** attempts
    return min(backoff, max_backoff)


async def process_one_task() -> bool:
    async with AsyncSessionLocal() as db:
        stmt = (
            select(models.CrawlTask)
            .where(models.CrawlTask.status == "pending")
            .order_by(models.CrawlTask.created_at)
            .limit(1)
        )
        result = await db.execute(stmt)
        task = result.scalar_one_or_none()

        if not task:
            return False

        logger.info(
            "Processando task",
            extra={
                "extra_data": {
                    "event": "task_start",
                    "task_id": task.id,
                    "job_id": task.job_id,
                    "attempts": task.attempts,
                    "status": task.status,
                }
            },
        )

        task.status = "in_progress"
        task.attempts += 1
        await db.commit()
        await db.refresh(task)

        try:
            job = await db.get(models.CrawlJob, task.job_id)
            product = await db.get(models.Product, job.product_id)

            data = await fetch_product_data(product)

            snapshot = models.ProductSnapshot(
                product_id=product.id,
                job_id=job.id,
                price=data["price"],
                currency=data["currency"],
                in_stock=data["in_stock"],
                rating=data["rating"],
                reviews_count=data["reviews_count"],
                raw_payload=data["raw_payload"],
                collected_at=datetime.utcnow(),
            )
            db.add(snapshot)

            task.status = "done"

            if job.started_at is None:
                job.started_at = datetime.utcnow()

            job.finished_tasks += 1
            if job.finished_tasks >= job.total_tasks:
                job.status = "finished"
                job.finished_at = datetime.utcnow()
            else:
                job.status = "running"

            await db.commit()

            logger.info(
                "Task concluída com sucesso",
                extra={
                    "extra_data": {
                        "event": "task_done",
                        "task_id": task.id,
                        "job_id": job.id,
                        "product_id": product.id,
                        "asin": product.asin,
                        "price": data["price"],
                        "currency": data["currency"],
                        "in_stock": data["in_stock"],
                        "rating": data["rating"],
                        "reviews_count": data["reviews_count"],
                    }
                },
            )
            return True

        except Exception as e:
            logger.error(
                "Erro ao processar task",
                extra={
                    "extra_data": {
                        "event": "task_error",
                        "task_id": task.id,
                        "job_id": task.job_id,
                        "attempts": task.attempts,
                        "error": str(e),
                    }
                },
            )

            task.last_error = str(e)

            if task.attempts >= task.max_attempts:
                task.status = "error"
                logger.error("Task atingiu número máximo de tentativas",
                    extra={
                        "extra_data": {
                            "event": "task_give_up",
                            "task_id": task.id,
                            "job_id": task.job_id,
                            "attempts": task.attempts,
                        }
                    },
                )
            else:
                task.status = "pending"
                backoff = compute_backoff_seconds(task.attempts)
                logger.info(
                    "Reagendando task com backoff",
                    extra={
                        "extra_data": {
                            "event": "task_retry",
                            "task_id": task.id,
                            "job_id": task.job_id,
                            "attempts": task.attempts,
                            "backoff_seconds": backoff,
                        }
                    },
                )
                await asyncio.sleep(backoff)

            await db.commit()
            return False


async def worker_loop():
    logger.info("Worker iniciado",extra={"extra_data": {"event": "worker_start"}},)
    while True:
        processed = await process_one_task()
        if not processed:
            await asyncio.sleep(2)
        else:
            await asyncio.sleep(0.5)

if __name__ == "__main__":
    asyncio.run(worker_loop())
