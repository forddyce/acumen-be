from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from models.customer import Customer
from services.ingestion import run_ingestion_pipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup if they don't already exist
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Customer Pipeline Service",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pipeline-service"}


@app.post("/api/ingest")
def ingest():
    """Fetch all customers from the Flask mock server and upsert into PostgreSQL."""
    try:
        records_processed = run_ingestion_pipeline()
        return {"status": "success", "records_processed": records_processed}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/customers")
def list_customers(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Records per page"),
    db: Session = Depends(get_db),
):
    """Return a paginated list of customers from the database."""
    total = db.query(Customer).count()
    offset = (page - 1) * limit
    customers = db.query(Customer).offset(offset).limit(limit).all()

    return {
        "data": [_serialize(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """Return a single customer by customer_id or 404."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"data": _serialize(customer)}


def _serialize(customer: Customer) -> dict:
    return {
        "customer_id": customer.customer_id,
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "phone": customer.phone,
        "address": customer.address,
        "date_of_birth": str(customer.date_of_birth) if customer.date_of_birth else None,
        "account_balance": float(customer.account_balance) if customer.account_balance is not None else None,
        "created_at": str(customer.created_at) if customer.created_at else None,
    }
