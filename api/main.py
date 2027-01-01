from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from .trades import FieldName, Mismatch, TradeBatch, compare, fixture_batches

ingestion = APIRouter(prefix="/api", tags=["Ingestion"])
reconciliation = APIRouter(prefix="/api", tags=["Reconciliation"])
authentication = APIRouter(prefix="/api", tags=["Authentication"])
bearer = HTTPBearer()
internal_fixture, broker_fixture = fixture_batches()
fixture_mismatches = compare(internal_fixture, broker_fixture)


class Comparison(BaseModel):
    internal: TradeBatch
    broker: TradeBatch


class MismatchPage(BaseModel):
    rows: list[Mismatch]
    page: int
    page_size: int
    total: int
    counts: dict[FieldName, int]
    trades_compared: int


@ingestion.post("/trades/validate")
def validate_trades(batch: TradeBatch) -> dict[str, int]:
    return {"accepted": len(batch.trades)}


@reconciliation.post("/reconcile")
def reconcile(batches: Comparison) -> list[Mismatch]:
    return compare(batches.internal, batches.broker)


@reconciliation.get("/mismatches")
def list_mismatches(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 6,
    field: FieldName | None = None,
) -> MismatchPage:
    rows = [row for row in fixture_mismatches if field is None or row.field == field]
    start = (page - 1) * page_size
    return MismatchPage(
        rows=rows[start:start + page_size],
        page=page,
        page_size=page_size,
        total=len(rows),
        counts={
            name: sum(row.field == name for row in fixture_mismatches)
            for name in ("quantity", "price", "settlement_date")
        },
        trades_compared=len(internal_fixture.trades),
    )


@authentication.get("/session")
def session(credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]) -> dict[str, str]:
    if credentials.credentials != "demo-analyst":
        raise HTTPException(status_code=401, detail="Unknown demo identity")
    return {"user": "demo-analyst", "role": "reconciliation_viewer"}


def service(title: str, *routers: APIRouter) -> FastAPI:
    app = FastAPI(title=title)
    for router in routers:
        app.include_router(router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = service("Trade Reconciliation", ingestion, reconciliation, authentication)
ingestion_app = service("Trade Ingestion", ingestion)
reconciliation_app = service("Trade Reconciliation", reconciliation)
authentication_app = service("Demo Authentication", authentication)
