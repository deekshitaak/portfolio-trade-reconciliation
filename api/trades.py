from datetime import date, timedelta
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Trade(BaseModel):
    id: str = Field(min_length=1)
    symbol: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    settlement_date: date


class TradeBatch(BaseModel):
    trades: list[Trade]

    @model_validator(mode="after")
    def check_unique_ids(self) -> "TradeBatch":
        if len({trade.id for trade in self.trades}) != len(self.trades):
            raise ValueError("trade IDs must be unique within a batch")
        return self


FieldName = Literal["quantity", "price", "settlement_date"]


class Mismatch(BaseModel):
    trade_id: str
    symbol: str
    field: FieldName
    internal: str
    broker: str


COMPARED_FIELDS: tuple[FieldName, ...] = ("quantity", "price", "settlement_date")


def compare(internal: TradeBatch, broker: TradeBatch) -> list[Mismatch]:
    internal_by_id = {trade.id: trade for trade in internal.trades}
    broker_by_id = {trade.id: trade for trade in broker.trades}
    discrepancies = []
    for trade_id in sorted(internal_by_id.keys() & broker_by_id.keys()):
        expected = internal_by_id[trade_id]
        reported = broker_by_id[trade_id]
        for field in COMPARED_FIELDS:
            expected_value = getattr(expected, field)
            reported_value = getattr(reported, field)
            if expected_value != reported_value:
                discrepancies.append(Mismatch(
                    trade_id=trade_id,
                    symbol=expected.symbol,
                    field=field,
                    internal=str(expected_value),
                    broker=str(reported_value),
                ))
    return discrepancies


def fixture_batches() -> tuple[TradeBatch, TradeBatch]:
    symbols = ("AAPL", "MSFT", "NVDA", "AMD", "AMZN", "TSLA")
    internal = []
    broker = []
    for index in range(1, 25):
        trade = Trade(
            id=f"TRD-{1000 + index}",
            symbol=symbols[(index - 1) % len(symbols)],
            quantity=index * 25,
            price=Decimal("92.15") + index * 2,
            settlement_date=date(2026, 6, 12) + timedelta(days=index % 4),
        )
        changes = {}
        if index % 3 == 1:
            changes["quantity"] = trade.quantity + 5
        if index % 4 == 2:
            changes["price"] = trade.price + Decimal("0.25")
        if index % 5 == 3:
            changes["settlement_date"] = trade.settlement_date + timedelta(days=1)
        internal.append(trade)
        broker.append(trade.model_copy(update=changes))
    return TradeBatch(trades=internal), TradeBatch(trades=broker)
