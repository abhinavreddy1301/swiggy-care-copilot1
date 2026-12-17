"""Local academic API. Startup fails fast if a required artifact is missing."""

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import HTTPException
from fastapi_offline import FastAPIOffline
from pydantic import BaseModel, ConfigDict, Field

from src.agent import chat
from src.predict import predict_refund_risk, refund_model
from src.rag import index, retrieve_policy
from src.text import classify_ticket, ticket_model
from src.tools import orders


@asynccontextmanager
async def lifespan(app):
    refund_model()
    ticket_model()
    chunks, _ = index()
    app.state.health = {
        "status": "ok",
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
    restaurant_rating: float | None = Field(None, ge=0, le=5)
    items_count: int = Field(gt=0)


class Ticket(Request):
    ticket_text: str = Field(min_length=1, max_length=5000)


class Question(Request):
    question: str = Field(min_length=1, max_length=1000, pattern=r"\w")
    k: int = Field(default=3, ge=1, le=12)


class Message(Request):
    session_id: str = Field(min_length=1, max_length=64, pattern=r"^[\w-]+$")
    message: str = Field(min_length=1, max_length=5000)


class Home(BaseModel):
    project: str
    endpoints: list[str]


class Health(BaseModel):
    status: str
    refund_model: bool
    ticket_model: bool
    embedding_model: bool
    policies: int
    orders: int


class Risk(BaseModel):
    probability: float
    risk: Literal["Low", "Medium", "High"]
    prediction: int
    log_odds_factors: dict[str, float]


class Label(BaseModel):
    category: str
    confidence: float


class Classification(Label):
    alternatives: list[Label]


class Policy(BaseModel):
    policy_id: str
    title: str
    text: str
    score: float


class Reply(BaseModel):
    session_id: str
    response: str
    detected_intent: list[str]
    tool_results: list[dict]
    citations: list[str]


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


@app.post("/predict-refund")
def predict(order: Order) -> Risk:
    return Risk(**predict_refund_risk(order.model_dump()))


@app.post("/classify-ticket")
def classify(ticket: Ticket) -> Classification:
    try:
        return Classification(**classify_ticket(ticket.ticket_text))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/retrieve-policy")
def retrieve(query: Question) -> list[Policy]:
    return [Policy(**p) for p in retrieve_policy(query.question, query.k)]


@app.post("/chat")
def respond(body: Message) -> Reply:
    try:
        return Reply(**chat(body.session_id, body.message))
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
