"""Local academic API. Startup fails fast if a required artifact is missing."""

from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

from fastapi import HTTPException
from fastapi_offline import FastAPIOffline
from pydantic import BaseModel, ConfigDict, Field

from src.agent import run_agent
from src.encoder import encoder
from src.memory import Memory
from src.predict import RISK_THRESHOLD, assignments, load_model, predict_one
from src.rag import index
from src.text import classify_ticket, ticket_model
from src.tools import orders


@asynccontextmanager
async def lifespan(app):
    load_model("v2")
    assignments()
    encoder()
    app.state.sessions = {}
    ticket_model()
    chunks = index()
    app.state.health = {
        "status": "ok",
        "model_version": "v2",
        "refund_model": True,
        "ticket_model": True,
        "embedding_model": True,
        "policies": len(chunks),
        "orders": len(orders()),
    }
    yield


app = FastAPIOffline(title="Swiggy Care Copilot", lifespan=lifespan)


class Request(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )


class Order(Request):
    customer_id: str = Field(pattern=r"^C[0-9]{4}$")
    order_id: str = Field(pattern=r"^ORD[0-9]{6}$")
    order_date: date = Field(ge=date(1900, 1, 1), le=date(2200, 1, 1))
    city: str = Field(min_length=1)
    cuisine_category: str = Field(min_length=1)
    customer_age: int = Field(ge=18, le=120)
    is_high_value_order: bool
    actual_delivery_min: int = Field(gt=0)
    promised_eta_min: int = Field(gt=0)
    order_hour: int = Field(ge=0, le=23)
    weather: Literal["Rain", "Clear"]
    membership_level: Literal["Basic", "Silver", "Gold"]
    payment_mode: Literal["UPI", "Card", "Cash on Delivery", "Wallet"]
    city_tier: Literal["Metro", "Tier-2"]
    orders_last_90d: int = Field(ge=0)
    customer_tenure_days: int = Field(ge=0)
    order_value_inr: float = Field(gt=0)
    avg_order_value_inr: float = Field(gt=0)
    delivery_distance_km: float = Field(gt=0)
    restaurant_rating: float = Field(ge=0, le=5)
    items_count: int = Field(gt=0)


class Ticket(Request):
    ticket_text: str = Field(min_length=1, max_length=5000)


class Message(Request):
    session_id: str = Field(min_length=1, max_length=64, pattern=r"^[\w-]+$")
    message: str = Field(min_length=1, max_length=5000)


class Home(BaseModel):
    project: str
    endpoints: list[str]


class Health(BaseModel):
    model_version: str
    status: str
    refund_model: bool
    ticket_model: bool
    embedding_model: bool
    policies: int
    orders: int


class Risk(BaseModel):
    probability: float
    threshold: float
    flag: bool


class Label(BaseModel):
    category: str
    confidence: float


class Reply(BaseModel):
    session_id: str
    answer: str
    trace: list[dict]


@app.get("/")
def home() -> Home:
    return Home(
        project=app.title,
        endpoints=[
            route.path
            for route in app.routes
            if getattr(route, "include_in_schema", False)
        ],
    )


@app.get("/health")
def health() -> Health:
    return Health(**app.state.health)


@app.post("/predict-risk")
def predict(order: Order) -> Risk:
    try:
        p = predict_one(order.model_dump(mode="json"))
    except (ValueError, OverflowError) as exc:
        raise HTTPException(422, str(exc)) from exc
    return Risk(probability=p, threshold=RISK_THRESHOLD, flag=p >= RISK_THRESHOLD)


@app.post("/triage")
def classify(ticket: Ticket) -> Label:
    try:
        category, confidence = classify_ticket(ticket.ticket_text)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return Label(category=category, confidence=confidence)


@app.post("/ask")
def respond(body: Message) -> Reply:
    session = app.state.sessions.setdefault(body.session_id, Memory())
    result = run_agent(body.message, session)
    if "error" in result:
        status = 404 if "not found" in result["error"] else 422
        raise HTTPException(status, result)
    return Reply(
        session_id=body.session_id, answer=result["answer"], trace=result["trace"]
    )
