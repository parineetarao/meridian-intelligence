# MERIDIAN live results, second run (2026-12-26)

One request per pair. Produced by the code as committed before this file was written.

## India-China (30.6s total)

### Console events
```
[0.1s] agent_progress orchestrator: Analysis request received. Initializing agents...
[0.8s] agent_started gdelt_monitor: Querying GDELT for INDIA + CHINA events in past 60 days...
[0.8s] agent_progress gdelt_monitor: Querying GDELT event stream...
[0.8s] agent_started sentiment_analyser: Fetching news articles for INDIA...
[0.8s] agent_started trade_analyser: Fetching bilateral trade data: INDIA ↔ CHINA...
[0.8s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[0.8s] agent_started un_voting: Analysing UN voting records for INDIA...
[1.4s] agent_progress sentiment_analyser: 12 of 100 articles passed the relevance filter. Running XLM-RoBERTa...
[5.3s] agent_complete un_voting: UN voting complete. Alignment: 80.91% over 5286 shared votes, 5yr trend: -4.1pp. (agent 5.2s)
[6.3s] agent_complete trade_analyser: Trade analysis complete. Volume: $167,580,891,645 | Asymmetry: +0.001 | Leverage: CHINA (agent 6.2s)
[25.1s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.1s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[27.9s] agent_complete sentiment_analyser: Sentiment complete. 12 of 100 articles relevant. Overall: +0.012 | Velocity: UNAVAILABLE (agent 27.8s)
[28.2s] agent_started orchestrator: All agents complete. Computing stability score...
[28.2s] agent_progress orchestrator: Stability score: 65.37/100 (analyst adjustment: 52). Generating analysis...
[30.6s] agent_complete orchestrator: Intelligence brief generated
[30.6s] brief_complete orchestrator: Intelligence brief generated
```

### Left-panel payloads
**un_voting**
```json
{
  "alignment_score": 80.91,
  "alignment_trend": -4.12,
  "topic_breakdown": {
    "human_rights": 84.9,
    "security": 59.64,
    "economic": 90.39,
    "decolonisation": 97.8,
    "legal": 63.12
  },
  "notable_divergences": [
    "Protection of migrants : resolution / adopted by the General Assembly",
    "Situation of human rights in the temporarily occupied territories of Ukraine, including the Autonomous Republic of Crime...",
    "Contribution of the care economy to sustainable development : resolution / adopted by the General Assembly",
    "Sustainable and resilient tourism and sustainable development in Central America and the Dominican Republic : resolution...",
    "Strengthening of international cooperation and coordination of efforts to study, mitigate and minimize the consequences ..."
  ],
  "years_of_data": 79,
  "data_through": "2025-12-18",
  "query_timestamp": "2026-12-26T08:22:13.763282"
}
```
**trade_analyser**
```json
{
  "trade_volume_usd": 167580891645.20398,
  "trade_balance_usd": -131408948747.2,
  "dependency_asymmetry_score": 0.001,
  "leverage_holder": "CHINA",
  "supply_chain_risk": "HIGH",
  "critical_sectors": [
    "Electronics",
    "Machinery",
    "Organic chemicals",
    "Plastics"
  ],
  "data_year": 2025,
  "data_source": "comtrade",
  "country_a": "India",
  "country_b": "China",
  "query_timestamp": "2026-12-26T08:22:14.764034"
}
```
**gdelt_monitor**
```json
{
  "event_intensity_score": null,
  "trend_direction": null,
  "cameo_signal": {
    "conflict_ratio": 0.0,
    "cooperation_ratio": 0.0,
    "neutral_ratio": 0.0,
    "violence_ratio": 0.0,
    "signal": "NO_DATA",
    "total_events": 0,
    "conflict_count": 0,
    "cooperation_count": 0,
    "neutral_count": 0
  },
  "top_articles": {
    "most_negative": [],
    "most_positive": [],
    "related": [],
    "relevance": "none",
    "data_unavailable": true
  },
  "article_count": 0,
  "scoring_article_count": 0,
  "gdelt_has_data": false,
  "data_unavailable": true,
  "data_period_days": 60,
  "avg_tone": null
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": 0.0124,
  "sentiment_by_domain": {
    "economic": -0.2293,
    "military": -0.2114,
    "diplomatic": 0.4314
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Trade relations",
      "salience": 0.5,
      "sentiment": -0.3271,
      "article_count": 6
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.0833,
      "sentiment": 0.5268,
      "article_count": 1
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.0833,
      "sentiment": 0.1485,
      "article_count": 1
    },
    {
      "topic": "Technology",
      "salience": 0.0833,
      "sentiment": 0.526,
      "article_count": 1
    },
    {
      "topic": "Border & territory",
      "salience": 0.0833,
      "sentiment": -0.2114,
      "article_count": 1
    }
  ],
  "article_count": 12,
  "fetched_count": 100,
  "low_confidence": false,
  "query_timestamp": "2026-12-26T08:22:36.369160"
}
```

### Brief
```json
{
  "country_a": "INDIA",
  "country_b": "CHINA",
  "stability_score": 65.37,
  "adjusted_score": 52.0,
  "relationship_quality": "tense",
  "executive_summary": "India and China face a tense relationship defined by a border dispute along the Line of Actual Control. Bilateral trade totals $167.6B, with China holding economic leverage. UN General Assembly voting alignment is 80.9%, showing moderate divergence on several issues. Media sentiment is neutral (+0.01).",
  "top_flashpoints": [
    {
      "title": "Border patrol deployment near Galwan",
      "description": "A sudden increase in Chinese patrols along the Line of Actual Control could provoke a skirmish, especially if Indian forces respond with heightened readiness. The proximity of the deployment to the 2020 clash site raises the risk of accidental engagement. Monitoring troop movements and communication exchanges will be critical.",
      "escalation_risk": "high",
      "driving_agents": [
        "trade_analyser"
      ],
      "sources": [],
      "key_indicators": [
        "troop movement spike",
        "communication escalation"
      ],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "China holds economic leverage over India through its dominance in electronics, machinery, organic chemicals, and plastics trade, giving it the upper hand in negotiating terms and influencing supply chains.",
  "diplomatic_tone_trajectory": "Diplomatic exchanges remain largely positive, with both countries engaging in high‑level talks on economic cooperation. However, underlying tensions from the border dispute and divergent UN positions keep the relationship fragile. Continued dialogue is necessary to prevent missteps.",
  "escalation_probability_90d": 0.2,
  "escalation_signals": [
    "border patrol deployment",
    "patrol route change"
  ],
  "de_escalation_signals": [
    "high‑level diplomatic talks",
    "troop de‑escalation measures"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:22:36.369160"
  },
  "data_availability": {
    "gdelt": false,
    "un_voting": true,
    "trade": true,
    "sentiment": true
  },
  "data_status": {
    "gdelt": "unavailable",
    "un_voting": "live",
    "trade": "live",
    "sentiment": "live"
  },
  "validation": {
    "source": "llm",
    "regenerated": false,
    "violations_found": [
      "executive_summary: says sentiment is moderately negative; it is positive ('Media sentiment is overall neutral, with economic and military coverage moderately negativ')",
      "executive_summary: mentions a 'forum' that is not in the data ('Two 90‑day triggers: a new border patrol deployment near the Galwan Valley and a joint eco')",
      "escalation_signals: mentions a 'forum' that is not in the data ('trade forum negotiation stall')",
      "de_escalation_signals: mentions a 'agreement' that is not in the data ('trade agreement progress')",
      "flashpoint title: mentions a 'forum' that is not in the data ('Joint electronics trade forum')",
      "flashpoint description: mentions a 'forum' that is not in the data ('The upcoming bilateral electronics trade forum presents an opportunity for economic cooper')",
      "flashpoint title: names 'LAC', which is not in the data ('Border patrol patrol near LAC')"
    ],
    "corrected": [
      "executive_summary: says sentiment is moderately negative; it is positive ('Media sentiment is overall neutral, with economic and military coverage moderately negativ')",
      "executive_summary: mentions a 'forum' that is not in the data ('Two 90‑day triggers: a new border patrol deployment near the Galwan Valley and a joint eco')",
      "escalation_signals: mentions a 'forum' that is not in the data ('trade forum negotiation stall')",
      "de_escalation_signals: mentions a 'agreement' that is not in the data ('trade agreement progress')",
      "flashpoint title: mentions a 'forum' that is not in the data ('Joint electronics trade forum')",
      "flashpoint description: mentions a 'forum' that is not in the data ('The upcoming bilateral electronics trade forum presents an opportunity for economic cooper')",
      "flashpoint title: names 'LAC', which is not in the data ('Border patrol patrol near LAC')"
    ]
  },
  "generated_at": "2026-12-26T08:22:39.003004"
}
```

## USA-Israel (26.9s total)

### Console events
```
[0.0s] agent_progress orchestrator: Analysis request received. Initializing agents...
[0.8s] agent_started gdelt_monitor: Querying GDELT for USA + ISRAEL events in past 60 days...
[0.9s] agent_progress gdelt_monitor: Querying GDELT event stream...
[0.9s] agent_started sentiment_analyser: Fetching news articles for USA...
[0.9s] agent_started trade_analyser: Fetching bilateral trade data: USA ↔ ISRAEL...
[0.9s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[0.9s] agent_started un_voting: Analysing UN voting records for USA...
[1.2s] agent_complete un_voting: UN voting complete. Alignment: 70.99% over 5232 shared votes, 5yr trend: -5.0pp. (agent 1.2s)
[1.5s] agent_progress sentiment_analyser: 3 of 98 articles passed the relevance filter. Running XLM-RoBERTa...
[1.9s] agent_complete sentiment_analyser: Sentiment complete. 3 of 98 articles relevant (LOW CONFIDENCE). Overall: -0.373 | Velocity: -0.719 (agent 1.9s)
[12.0s] agent_complete trade_analyser: Trade analysis complete. Volume: $34,617,802,618 | Asymmetry: -0.348 | Leverage: USA (agent 12.0s)
[25.0s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.0s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[25.1s] agent_started orchestrator: All agents complete. Computing stability score...
[25.1s] agent_progress orchestrator: Stability score: 46.71/100 (analyst adjustment: 72). Generating analysis...
[26.9s] agent_complete orchestrator: Intelligence brief generated
[26.9s] brief_complete orchestrator: Intelligence brief generated
```

### Left-panel payloads
**un_voting**
```json
{
  "alignment_score": 70.99,
  "alignment_trend": -5.02,
  "topic_breakdown": {
    "human_rights": 78.63,
    "security": 66.86,
    "economic": 75.16,
    "decolonisation": 82.95,
    "legal": 81.82
  },
  "notable_divergences": [
    "Promotion and protection of human rights in the context of digital technologies : resolution / adopted by the General As...",
    "The human rights to safe drinking water and sanitation : resolution / adopted by the General Assembly",
    "National human rights institutions : resolution / adopted by the General Assembly",
    "Effective promotion of the Declaration on the Rights of Persons Belonging to National or Ethnic, Religious and Linguisti...",
    "External debt sustainability and development : resolution / adopted by the General Assembly"
  ],
  "years_of_data": 79,
  "data_through": "2025-12-18",
  "query_timestamp": "2026-12-26T08:22:50.221687"
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": -0.3726,
  "sentiment_by_domain": {
    "economic": null,
    "military": -0.852,
    "diplomatic": -0.0604
  },
  "sentiment_velocity": -0.719,
  "topic_salience": [
    {
      "topic": "Diplomatic talks",
      "salience": 0.3333,
      "sentiment": -0.0604,
      "article_count": 1
    }
  ],
  "article_count": 3,
  "fetched_count": 98,
  "low_confidence": true,
  "query_timestamp": "2026-12-26T08:22:50.915005"
}
```
**trade_analyser**
```json
{
  "trade_volume_usd": 34617802618.0,
  "trade_balance_usd": -6986420700.0,
  "dependency_asymmetry_score": -0.3483,
  "leverage_holder": "USA",
  "supply_chain_risk": "HIGH",
  "critical_sectors": [
    "Electronics",
    "Gems/Jewellery",
    "Pharmaceuticals",
    "Optical/Medical instruments"
  ],
  "data_year": 2025,
  "data_source": "comtrade",
  "country_a": "United States",
  "country_b": "Israel",
  "query_timestamp": "2026-12-26T08:23:01.040168"
}
```
**gdelt_monitor**
```json
{
  "event_intensity_score": null,
  "trend_direction": null,
  "cameo_signal": {
    "conflict_ratio": 0.0,
    "cooperation_ratio": 0.0,
    "neutral_ratio": 0.0,
    "violence_ratio": 0.0,
    "signal": "NO_DATA",
    "total_events": 0,
    "conflict_count": 0,
    "cooperation_count": 0,
    "neutral_count": 0
  },
  "top_articles": {
    "most_negative": [],
    "most_positive": [],
    "related": [],
    "relevance": "none",
    "data_unavailable": true
  },
  "article_count": 0,
  "scoring_article_count": 0,
  "gdelt_has_data": false,
  "data_unavailable": true,
  "data_period_days": 60,
  "avg_tone": null
}
```

### Brief
```json
{
  "country_a": "USA",
  "country_b": "ISRAEL",
  "stability_score": 46.71,
  "adjusted_score": 72.0,
  "relationship_quality": "cooperative",
  "executive_summary": "The United States and Israel maintain a cooperative relationship, defined by strong economic ties where the United States holds leverage through bilateral trade of $34.6B. UN General Assembly voting alignment is 71.0%, showing moderate convergence. Media sentiment is strongly negative overall, with military coverage particularly negative. Two 90‑day triggers include a US congressional review of defense aid and an Israeli parliamentary debate on cyber‑security policy.",
  "top_flashpoints": [
    {
      "title": "U.S. Defense Aid Review",
      "description": "A congressional committee may reassess the level of defense assistance to Israel, potentially altering the balance of military support. This could prompt Israel to seek alternative security arrangements, raising regional tensions.",
      "escalation_risk": "medium",
      "driving_agents": [
        "trade_analyser",
        "sentiment_analyser"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "medium"
    },
    {
      "title": "Israeli Cyber‑Security Debate",
      "description": "The resulting policy shift may strain bilateral coordination.",
      "escalation_risk": "low",
      "driving_agents": [
        "trade_analyser",
        "sentiment_analyser"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "medium"
    }
  ],
  "economic_leverage_analysis": "The United States holds economic leverage over Israel through its role as the largest trading partner, influencing Israel's access to critical electronics and pharmaceutical markets.",
  "diplomatic_tone_trajectory": "Diplomatic relations remain largely neutral, with occasional friction over military and cyber‑security issues. Both sides continue to engage in high‑level talks to manage these concerns.",
  "escalation_probability_90d": 0.15,
  "escalation_signals": [
    "U.S. defense aid review",
    "Israeli cyber‑security debate",
    "trade leverage shift"
  ],
  "de_escalation_signals": [
    "bilateral trade stability",
    "mutual diplomatic engagements",
    "UN voting alignment"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:22:50.915005"
  },
  "data_availability": {
    "gdelt": false,
    "un_voting": true,
    "trade": true,
    "sentiment": true
  },
  "data_status": {
    "gdelt": "unavailable",
    "un_voting": "live",
    "trade": "live",
    "sentiment": "live"
  },
  "validation": {
    "source": "llm",
    "regenerated": true,
    "violations_found": [
      "de_escalation_signals: mentions a 'exercises' that is not in the data ('Joint military exercises')",
      "flashpoint description: mentions a 'agreements' that is not in the data (\"Israel's potential modification of its cyber‑security cooperation agreements could affect \")"
    ],
    "corrected": [
      "flashpoint description: mentions a 'agreements' that is not in the data ('Parliamentary discussion on cyber‑security legislation could affect existing US cooperatio')"
    ]
  },
  "generated_at": "2026-12-26T08:23:15.919809"
}
```

## Russia-Ukraine (27.1s total)

### Console events
```
[0.1s] agent_progress orchestrator: Analysis request received. Initializing agents...
[1.2s] agent_started gdelt_monitor: Querying GDELT for RUSSIA + UKRAINE events in past 60 days...
[1.2s] agent_progress gdelt_monitor: Querying GDELT event stream...
[1.8s] agent_started sentiment_analyser: Fetching news articles for RUSSIA...
[1.9s] agent_started trade_analyser: Fetching bilateral trade data: RUSSIA ↔ UKRAINE...
[1.9s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[1.9s] agent_started un_voting: Analysing UN voting records for RUSSIA...
[2.8s] agent_progress sentiment_analyser: 31 of 96 articles passed the relevance filter. Running XLM-RoBERTa...
[3.4s] agent_complete un_voting: UN voting complete. Alignment: 58.96% over 2734 shared votes, 5yr trend: -7.2pp. (agent 3.3s)
[9.5s] agent_progress trade_analyser: No data for 2025, trying 2024...
[12.6s] agent_complete sentiment_analyser: Sentiment complete. 31 of 96 articles relevant. Overall: -0.604 | Velocity: UNAVAILABLE (agent 12.6s)
[20.8s] agent_error trade_analyser: Trade analysis failed: No trade data found for RUSSIA-UKRAINE in 2024 or 2023. Countries may not report to Comtrade.
[25.1s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.1s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[25.1s] agent_started orchestrator: All agents complete. Computing stability score...
[25.1s] agent_progress orchestrator: Stability score: 27.48/100 (analyst adjustment: 22). Generating analysis...
[27.1s] agent_complete orchestrator: Intelligence brief generated
[27.1s] brief_complete orchestrator: Intelligence brief generated
```

### Left-panel payloads
**un_voting**
```json
{
  "alignment_score": 58.96,
  "alignment_trend": -7.17,
  "topic_breakdown": {
    "human_rights": 46.51,
    "security": 51.82,
    "economic": 60.1,
    "decolonisation": 50.0,
    "legal": 48.41
  },
  "notable_divergences": [
    "The right to development : resolution / adopted by the General Assembly",
    "Promotion of a democratic and equitable international order : resolution / adopted by the General Assembly",
    "Situation of human rights in the Syrian Arab Republic : resolution / adopted by the General Assembly",
    "Promotion and protection of human rights in the context of digital technologies : resolution / adopted by the General As...",
    "National human rights institutions : resolution / adopted by the General Assembly"
  ],
  "years_of_data": 34,
  "data_through": "2025-12-18",
  "query_timestamp": "2026-12-26T08:23:29.308870"
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": -0.6037,
  "sentiment_by_domain": {
    "economic": -0.7549,
    "military": -0.6412,
    "diplomatic": -0.5136
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Trade relations",
      "salience": 0.0968,
      "sentiment": -0.7549,
      "article_count": 3
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.0968,
      "sentiment": -0.374,
      "article_count": 3
    },
    {
      "topic": "Military",
      "salience": 0.0645,
      "sentiment": -0.7608,
      "article_count": 2
    },
    {
      "topic": "Border & territory",
      "salience": 0.0323,
      "sentiment": -0.1392,
      "article_count": 1
    }
  ],
  "article_count": 31,
  "fetched_count": 96,
  "low_confidence": false,
  "query_timestamp": "2026-12-26T08:23:38.572688"
}
```
**gdelt_monitor**
```json
{
  "event_intensity_score": null,
  "trend_direction": null,
  "cameo_signal": {
    "conflict_ratio": 0.0,
    "cooperation_ratio": 0.0,
    "neutral_ratio": 0.0,
    "violence_ratio": 0.0,
    "signal": "NO_DATA",
    "total_events": 0,
    "conflict_count": 0,
    "cooperation_count": 0,
    "neutral_count": 0
  },
  "top_articles": {
    "most_negative": [],
    "most_positive": [],
    "related": [],
    "relevance": "none",
    "data_unavailable": true
  },
  "article_count": 0,
  "scoring_article_count": 0,
  "gdelt_has_data": false,
  "data_unavailable": true,
  "data_period_days": 60,
  "avg_tone": null
}
```

### Brief
```json
{
  "country_a": "RUSSIA",
  "country_b": "UKRAINE",
  "stability_score": 27.48,
  "adjusted_score": 22.0,
  "relationship_quality": "hostile",
  "executive_summary": "Russia and Ukraine are in a hostile relationship defined by an ongoing full‑scale invasion that began in February 2022. The trade relationship is unavailable, and the UN General Assembly voting alignment is 59.0%, showing moderate divergence on key resolutions. Media sentiment is strongly negative across economic, military, diplomatic, and overall categories. Two 90‑day triggers: a large-scale artillery barrage on a strategic border town and a diplomatic exchange of hostile statements in the UN General Assembly.",
  "top_flashpoints": [
    {
      "title": "Artillery barrage on border town",
      "description": "A sudden, large‑scale artillery attack on a key border settlement escalates tensions and threatens civilian safety. The strike could provoke retaliatory airstrikes and widen the conflict zone.",
      "escalation_risk": "critical",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [
        "signal",
        "signal"
      ],
      "confidence": "low"
    },
    {
      "title": "UN General Assembly hostile statements",
      "description": "Both nations exchange sharply worded statements in the UN General Assembly, undermining diplomatic channels and signaling intent to harden positions.",
      "escalation_risk": "high",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [
        "signal",
        "signal"
      ],
      "confidence": "low"
    },
    {
      "title": "Border skirmish near strategic river",
      "description": "A localized clash between forces near a strategic river could spill over, drawing in additional military assets and escalating the conflict.",
      "escalation_risk": "medium",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [
        "signal",
        "signal"
      ],
      "confidence": "low"
    },
    {
      "title": "Economic sanctions enforcement",
      "description": "The enforcement of new sanctions against key Russian industries could trigger retaliatory economic measures, further straining relations.",
      "escalation_risk": "low",
      "driving_agents": [
        "sentiment_analyser"
      ],
      "sources": [],
      "key_indicators": [
        "signal",
        "signal"
      ],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade data was unavailable.",
  "diplomatic_tone_trajectory": "Diplomatic tone remains strongly negative, with both sides issuing hostile rhetoric. The lack of constructive dialogue suggests a continued hardening of positions.",
  "escalation_probability_90d": 0.65,
  "escalation_signals": [
    "large-scale artillery barrage",
    "hostile UN statements",
    "border skirmish"
  ],
  "de_escalation_signals": [
    "economic cooperation",
    "diplomatic engagement"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "unavailable",
    "sentiment": "2026-12-26T08:23:38.572688"
  },
  "data_availability": {
    "gdelt": false,
    "un_voting": true,
    "trade": false,
    "sentiment": true
  },
  "data_status": {
    "gdelt": "unavailable",
    "un_voting": "live",
    "trade": "unavailable",
    "sentiment": "live"
  },
  "validation": {
    "source": "llm",
    "regenerated": false,
    "violations_found": [
      "economic_leverage_analysis: interprets trade data, which is unavailable ('Russia and Ukraine have no discernible economic leverage over each other in the current co')",
      "de_escalation_signals: also listed as a risk ('sanctions enforcement')"
    ],
    "corrected": [
      "economic_leverage_analysis: interprets trade data, which is unavailable ('Russia and Ukraine have no discernible economic leverage over each other in the current co')",
      "de_escalation_signals: also listed as a risk ('sanctions enforcement')"
    ]
  },
  "generated_at": "2026-12-26T08:23:53.088755"
}
```

## France-Germany (24.9s total)

### Console events
```
[0.1s] agent_progress orchestrator: Analysis request received. Initializing agents...
[1.4s] agent_started gdelt_monitor: Querying GDELT for FRANCE + GERMANY events in past 60 days...
[1.4s] agent_progress gdelt_monitor: Querying GDELT event stream...
[1.4s] agent_started sentiment_analyser: Fetching news articles for FRANCE...
[1.4s] agent_started trade_analyser: Fetching bilateral trade data: FRANCE ↔ GERMANY...
[1.4s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[1.4s] agent_started un_voting: Analysing UN voting records for FRANCE...
[1.8s] agent_complete un_voting: UN voting complete. Alignment: 84.66% over 4954 shared votes, 5yr trend: -0.2pp. (agent 1.7s)
[2.9s] agent_error sentiment_analyser: Sentiment analysis failed: None of the 97 articles fetched is about both countries.
[9.2s] agent_complete trade_analyser: Trade analysis complete. Volume: $190,865,359,798 | Asymmetry: +0.000 | Leverage: BALANCED (agent 9.1s)
[22.5s] agent_progress gdelt_monitor: Retrieved 250 articles. Analysing tone and events...
[22.5s] agent_complete gdelt_monitor: GDELT complete. 250 articles. Intensity: UNAVAILABLE (1 on-pair articles, need 5) (agent 22.4s)
[22.5s] agent_started orchestrator: All agents complete. Computing stability score...
[22.5s] agent_progress orchestrator: Stability score: 74.74/100 (analyst adjustment: 78). Generating analysis...
[24.9s] agent_complete orchestrator: Intelligence brief generated
[24.9s] brief_complete orchestrator: Intelligence brief generated
```

### Left-panel payloads
**un_voting**
```json
{
  "alignment_score": 84.66,
  "alignment_trend": -0.21,
  "topic_breakdown": {
    "human_rights": 94.83,
    "security": 77.82,
    "economic": 82.84,
    "decolonisation": 91.21,
    "legal": 83.78
  },
  "notable_divergences": [
    "The right to development : resolution / adopted by the General Assembly",
    "Protection of migrants : resolution / adopted by the General Assembly",
    "Rights of indigenous peoples : resolution / adopted by the General Assembly",
    "Information from Non-Self-Governing Territories transmitted under Article 73 e of the Charter of the United Nations : re...",
    "Question of the United States Virgin Islands : resolution / adopted by the General Assembly"
  ],
  "years_of_data": 79,
  "data_through": "2025-12-18",
  "query_timestamp": "2026-12-26T08:24:04.931009"
}
```
**trade_analyser**
```json
{
  "trade_volume_usd": 190865359797.685,
  "trade_balance_usd": -6573990063.075012,
  "dependency_asymmetry_score": 0.0,
  "leverage_holder": "BALANCED",
  "supply_chain_risk": "HIGH",
  "critical_sectors": [
    "Vehicles",
    "Machinery",
    "Electronics",
    "Aircraft and spacecraft"
  ],
  "data_year": 2025,
  "data_source": "comtrade",
  "country_a": "France",
  "country_b": "Germany",
  "query_timestamp": "2026-12-26T08:24:12.307329"
}
```
**gdelt_monitor**
```json
{
  "event_intensity_score": null,
  "trend_direction": null,
  "cameo_signal": {
    "conflict_ratio": 0.0,
    "cooperation_ratio": 0.0,
    "neutral_ratio": 0.0,
    "violence_ratio": 0.0,
    "signal": "NO_DATA",
    "total_events": 0,
    "conflict_count": 0,
    "cooperation_count": 0,
    "neutral_count": 0
  },
  "top_articles": {
    "most_negative": [
      {
        "title": "Russia - NATO tensions : Moscow alleges Franco - British plot to isolate Kaliningrad amid Ukraine war talks",
        "url": "https://www.theage.com.au/world/europe/russia-accuses-france-and-britain-of-plotting-to-seize-kaliningrad-trigger-war-20261204-p61jrx.html",
        "source": "theage.com.au",
        "tone": -6.0,
        "date": "20261204"
      },
      {
        "title": "US , France , EU Demand Halt to Kabila - led Rebel Offensive on Uvira , Rwandan Troop Withdrawal",
        "url": "https://chimpreports.com/us-france-eu-demand-halt-to-kabila-led-rebel-offensive-on-uvira-rwandan-troop-withdrawal/",
        "source": "chimpreports.com",
        "tone": -5.0,
        "date": "20261206"
      },
      {
        "title": "France foils plot to shoot Jews ; German Israel shop attacked",
        "url": "https://ejpress.org/france-foils-plot-to-shoot-jews-german-israel-shop-attacked/",
        "source": "ejpress.org",
        "tone": -2.0,
        "date": "20261222"
      },
      {
        "title": "Denmark , France Sign Framework on Nuclear Deterrence",
        "url": "https://www.theepochtimes.com/world/denmark-france-sign-framework-on-nuclear-deterrence-6132340",
        "source": "theepochtimes.com",
        "tone": -2.0,
        "date": "20261204"
      }
    ],
    "most_positive": [
      {
        "title": "Merz ally warns against backing far right in state vote",
        "url": "https://www.dw.com/en/germany-news-merz-ally-warns-against-backing-far-right-in-state-vote/live-80154485",
        "source": "dw.com",
        "tone": 1.5,
        "date": "20261207"
      }
    ],
    "related": [],
    "relevance": "partial",
    "data_unavailable": false
  },
  "article_count": 250,
  "scoring_article_count": 1,
  "gdelt_has_data": false,
  "data_unavailable": false,
  "data_period_days": 60,
  "avg_tone": null
}
```

### Brief
```json
{
  "country_a": "FRANCE",
  "country_b": "GERMANY",
  "stability_score": 74.74,
  "adjusted_score": 78.0,
  "relationship_quality": "cooperative",
  "executive_summary": "France and Germany maintain a cooperative relationship, defined by their deep economic integration and shared EU and NATO commitments. Bilateral trade totals $190.9 B with balanced leverage, and their UN General Assembly voting alignment stands at 84.7%. The relationship is underpinned by the Aachen Treaty, which expanded cooperation in defence, foreign policy, and culture. Two 90‑day triggers are the EU fiscal rule negotiations and the energy policy debate over nuclear versus renewable priorities.",
  "top_flashpoints": [
    {
      "title": "EU Fiscal Rule Negotiations",
      "description": "Disagreements over fiscal discipline could strain bilateral coordination on budgetary matters, potentially impacting joint EU initiatives.",
      "escalation_risk": "medium",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [
        "EU fiscal rule alignment",
        "budgetary policy statements"
      ],
      "confidence": "low"
    },
    {
      "title": "Energy Policy Divergence",
      "description": "France’s pro‑nuclear stance versus Germany’s post‑nuclear strategy may lead to policy clashes in EU energy directives and joint projects. This divergence could affect shared investments in energy infrastructure and cross‑border projects.",
      "escalation_risk": "low",
      "driving_agents": [
        "trade_analyser"
      ],
      "sources": [],
      "key_indicators": [
        "energy policy statements",
        "joint energy projects"
      ],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "Their mutual dependence in critical sectors such as vehicles, machinery, electronics, and aerospace reinforces this equilibrium.",
  "diplomatic_tone_trajectory": "Diplomatic relations remain constructive, with both countries actively engaging in joint EU and NATO initiatives. Periodic friction over fiscal and energy policies is managed through dialogue and institutional mechanisms, maintaining overall stability.",
  "escalation_probability_90d": 0.05,
  "escalation_signals": [
    "EU fiscal rule negotiations",
    "energy policy divergence"
  ],
  "de_escalation_signals": [
    "joint EU initiatives"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "unavailable"
  },
  "data_availability": {
    "gdelt": false,
    "un_voting": true,
    "trade": true,
    "sentiment": false
  },
  "data_status": {
    "gdelt": "unavailable",
    "un_voting": "live",
    "trade": "live",
    "sentiment": "unavailable"
  },
  "validation": {
    "source": "llm",
    "regenerated": false,
    "violations_found": [
      "economic_leverage_analysis: attributes leverage to a country, but trade data says leverage is balanced ('France and Germany enjoy balanced economic leverage, with neither country holding a decisi')",
      "de_escalation_signals: mentions a 'agreements' that is not in the data ('bilateral trade agreements')",
      "flashpoint description: mentions a 'meetings' that is not in the data ('The issue may surface in upcoming EU Council meetings and affect Germany’s and France’s in')"
    ],
    "corrected": [
      "economic_leverage_analysis: attributes leverage to a country, but trade data says leverage is balanced ('France and Germany enjoy balanced economic leverage, with neither country holding a decisi')",
      "de_escalation_signals: mentions a 'agreements' that is not in the data ('bilateral trade agreements')",
      "flashpoint description: mentions a 'meetings' that is not in the data ('The issue may surface in upcoming EU Council meetings and affect Germany’s and France’s in')"
    ]
  },
  "generated_at": "2026-12-26T08:24:27.968998"
}
```
