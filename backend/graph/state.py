from typing import TypedDict, Optional, Union
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.schemas import (
    GdeltResult,
    UnVotingResult,
    TradeResult,
    SentimentResult,
    AgentError,
    FinalBrief,
)


class GraphState(TypedDict):
    country_a: str
    country_b: Optional[str]
    gdelt_result:     Optional[Union[GdeltResult, AgentError]]
    un_voting_result: Optional[Union[UnVotingResult, AgentError]]
    trade_result:     Optional[Union[TradeResult, AgentError]]
    sentiment_result: Optional[Union[SentimentResult, AgentError]]
    final_brief:      Optional[FinalBrief]
    websocket_queue:  Optional[object]
    sentiment_model: Optional[object]   # Pre-loaded XLM-RoBERTa pipeline