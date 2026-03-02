import os
from datetime import date, datetime

import dlt
import requests
from typing import Generator

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://localhost:5000")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/customer_db")


@dlt.resource(
    name="customers",
    primary_key="customer_id",
    write_disposition="merge",
    columns={
        "customer_id":    {"data_type": "text"},
        "first_name":     {"data_type": "text"},
        "last_name":      {"data_type": "text"},
        "email":          {"data_type": "text"},
        "phone":          {"data_type": "text"},
        "address":        {"data_type": "text"},
        "date_of_birth":  {"data_type": "date"},
        "account_balance":{"data_type": "decimal"},
        "created_at":     {"data_type": "timestamp"},
    },
)
def customers_resource() -> Generator:
    """Fetch all customers from the Flask mock server with auto-pagination."""
    page = 1
    limit = 50

    while True:
        response = requests.get(
            f"{MOCK_SERVER_URL}/api/customers",
            params={"page": page, "limit": limit},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()

        records = payload.get("data", [])
        if not records:
            break

        parsed = []
        for r in records:
            if r.get("date_of_birth"):
                r["date_of_birth"] = date.fromisoformat(r["date_of_birth"])
            if r.get("created_at"):
                r["created_at"] = datetime.fromisoformat(
                    r["created_at"].replace("Z", "+00:00")
                )
            parsed.append(r)

        yield parsed

        total = payload.get("total", 0)
        if page * limit >= total:
            break
        page += 1


@dlt.source
def flask_source():
    return customers_resource()


def run_ingestion_pipeline() -> int:
    """Run the dlt pipeline to ingest customers from Flask into PostgreSQL."""
    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination=dlt.destinations.postgres(credentials=DATABASE_URL),
        dataset_name="public",
    )

    pipeline.run(flask_source())

    row_counts = pipeline.last_trace.last_normalize_info.row_counts
    records_processed = row_counts.get("customers", 0)

    return records_processed
