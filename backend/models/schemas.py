from pydantic import BaseModel, Field
from typing import Optional, Literal, Union
from enum import Enum
import datetime


class TrendDirection(str, Enum):
    ESCALATING    = "escalating"
    STABLE        = "stable"
    DE_ESCALATING = "de_escalating"


class RelationshipQuality(str, Enum):
    COOPERATIVE = "cooperative"
    TENSE       = "tense"
    HOSTILE     = "hostile"


class EventRecord(BaseModel):
    date: str
    actor_a: str
    actor_b: str
    event_description: str
    goldstein_scale: float
    news_source: str
    country: str


class TopicRecord(BaseModel):
    topic: str
    salience: float
    sentiment: float
    article_count: int


class GdeltResult(BaseModel):
    event_intensity_score: Optional[float] = Field(default=None, ge=0, le=100)  # None = unknown
    trend_direction: Optional[TrendDirection] = None
    top_events: list[EventRecord]
    cameo_distribution: dict[str, int]
    cameo_signal: dict = {}
    top_articles: dict = {}
    data_period_days: int = 60
    stale_age_hours: Optional[float] = None   # set when an old cached result had to be used
    query_timestamp: str = Field(default_factory=lambda: datetime.datetime.utcnow().isoformat())


class UnVotingResult(BaseModel):
    alignment_score: Optional[float] = Field(default=None, ge=0, le=100)
    alignment_trend: Optional[float] = None
    topic_breakdown: dict[str, float]
    notable_divergences: list[str]
    years_of_data: int
    data_through: Optional[str] = None
    query_timestamp: str = Field(default_factory=lambda: datetime.datetime.utcnow().isoformat())


class TradeResult(BaseModel):
    trade_volume_usd: float
    trade_balance_usd: float
    dependency_asymmetry_score: Optional[float] = Field(default=None, ge=-1, le=1)
    leverage_holder: str
    supply_chain_risk: str = "MEDIUM"
    critical_sectors: list[str]
    data_year: int
    data_source: str = "comtrade"
    country_a: Optional[str] = None
    country_b: Optional[str] = None
    query_timestamp: str = Field(default_factory=lambda: datetime.datetime.utcnow().isoformat())


class SentimentResult(BaseModel):
    overall_sentiment: float = Field(ge=-1, le=1)
    sentiment_by_domain: dict[str, Optional[float]]
    sentiment_velocity: Optional[float] = None
    topic_salience: list[TopicRecord]
    article_count: int                  # articles that passed the relevance filter
    fetched_count: Optional[int] = None
    low_confidence: bool = False
    domain_counts: dict[str, int] = {}  # articles behind each domain score
    method: str = "model"               # "lexicon" when the model API was unavailable
    query_timestamp: str = Field(default_factory=lambda: datetime.datetime.utcnow().isoformat())


class AgentError(BaseModel):
    agent_name: str
    error_message: str
    timestamp: str = Field(default_factory=lambda: datetime.datetime.utcnow().isoformat())


class Flashpoint(BaseModel):
    title: str
    description: str
    escalation_risk: Literal["low", "medium", "high", "critical"]
    driving_agents: list[str]
    sources: list[str] = []          # URLs from GDELT top events
    key_indicators: list[str] = []   # Specific data points driving this rating
    confidence: Literal["low", "medium", "high"] = "medium"
    evidence_type: str = ""          # headline | context


class FinalBrief(BaseModel):
    country_a: str
    country_b: Optional[str] = None
    stability_score: Optional[float] = Field(default=None, ge=0, le=100)
    model_score: Optional[float] = Field(default=None, ge=0, le=100)  # set only if a cap/floor overrode it
    relationship_quality: Optional[RelationshipQuality] = None
    executive_summary: str           # built from data only
    top_flashpoints: list[Flashpoint]
    economic_leverage_analysis: str
    diplomatic_tone_trajectory: str
    escalation_probability_90d: Optional[float] = Field(default=None, ge=0, le=1)
    escalation_signals: list[str]
    de_escalation_signals: list[str] = []
    data_freshness: dict[str, str] = {}
    data_availability: dict[str, bool]          # True only for live data
    data_status: dict[str, str] = {}            # live | estimated | unavailable
    background_context: list[str] = []          # hand-written, not fetched
    context_reviewed: Optional[str] = None      # date a person last checked it
    generated_at: str = Field(default_factory=lambda: datetime.datetime.utcnow().isoformat())


class WebSocketEvent(BaseModel):
    type: Literal["agent_started", "agent_progress", "agent_complete", "agent_error", "brief_complete", "error"]
    agent: Optional[str] = None
    message: Optional[str] = None
    payload: Optional[dict] = None
    elapsed_seconds: Optional[float] = None