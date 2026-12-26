# MERIDIAN live results, third and final run (2026-12-26)

One request per pair. Produced by the code as committed before this file was written.

## India-China (54.5s total)

### Console events
```
[0.7s] agent_progress orchestrator: Analysis request received. Initializing agents...
[1.4s] agent_started gdelt_monitor: Querying GDELT for INDIA + CHINA events in past 60 days...
[1.4s] agent_progress gdelt_monitor: Querying GDELT event stream...
[1.4s] agent_started sentiment_analyser: Fetching news articles for INDIA...
[1.4s] agent_started trade_analyser: Fetching bilateral trade data: INDIA ↔ CHINA...
[1.4s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[1.4s] agent_started un_voting: Analysing UN voting records for INDIA...
[1.5s] agent_complete un_voting: UN voting complete. Alignment: 80.91% over 5286 shared votes, 5yr trend: -4.1pp. (agent 0.8s)
[1.9s] agent_progress sentiment_analyser: 18 of 100 articles passed the relevance filter. Running XLM-RoBERTa...
[10.0s] agent_complete trade_analyser: Trade analysis complete. Volume: $167,580,891,645 | Asymmetry: +0.001 | Leverage: CHINA (agent 9.3s)
[25.7s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.8s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[52.2s] agent_complete sentiment_analyser: Sentiment complete. 18 of 100 articles relevant. Overall: +0.077 | Velocity: UNAVAILABLE (agent 51.5s)
[52.4s] agent_started orchestrator: All agents complete. Computing stability score...
[52.4s] agent_progress orchestrator: Stability score: 52.0/100 (model score 66.12, analyst adjustment applied). Generating analysis...
[54.5s] agent_complete orchestrator: Intelligence brief generated
[54.5s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:38:37.297981"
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
  "query_timestamp": "2026-12-26T08:38:45.802634"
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
  "stale_age_hours": null,
  "avg_tone": null
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": 0.0773,
  "sentiment_by_domain": {
    "economic": -0.0422,
    "military": -0.0658,
    "diplomatic": 0.3679
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Trade relations",
      "salience": 0.6111,
      "sentiment": -0.0726,
      "article_count": 11
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.1111,
      "sentiment": 0.3838,
      "article_count": 2
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.1111,
      "sentiment": 0.1142,
      "article_count": 2
    },
    {
      "topic": "Border & territory",
      "salience": 0.1111,
      "sentiment": -0.0658,
      "article_count": 2
    },
    {
      "topic": "Technology",
      "salience": 0.0556,
      "sentiment": 0.526,
      "article_count": 1
    },
    {
      "topic": "Human rights",
      "salience": 0.0556,
      "sentiment": 0.0798,
      "article_count": 1
    }
  ],
  "article_count": 18,
  "fetched_count": 100,
  "low_confidence": false,
  "query_timestamp": "2026-12-26T08:39:27.998529"
}
```

### Brief
```json
{
  "country_a": "INDIA",
  "country_b": "CHINA",
  "stability_score": 52.0,
  "model_score": 66.12,
  "relationship_quality": "tense",
  "executive_summary": "Score 52/100, TENSE, defined by ongoing border dispute. Bilateral trade $167.6B, China holds economic leverage. UN General Assembly alignment 80.9%. Sentiment overall neutral, diplomatic positive.",
  "top_flashpoints": [
    {
      "title": "Border skirmishes at Line of Actual Control",
      "description": "Incidents along the Line of Actual Control can rapidly intensify, especially after the 2020 Galwan Valley clash. Both sides have deployed additional troops and artillery, raising the risk of accidental escalation.",
      "escalation_risk": "high",
      "driving_agents": [
        "trade_analyser",
        "sentiment_analyser"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "medium"
    },
    {
      "title": "Economic rivalry in critical sectors",
      "description": "China’s dominance in electronics, machinery, organic chemicals and plastics gives it leverage that India may contest. Disruptions in supply chains could strain bilateral relations.",
      "escalation_risk": "medium",
      "driving_agents": [
        "trade_analyser"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low"
    },
    {
      "title": "Nuclear posturing amid tensions",
      "description": "Both countries are nuclear-armed and have increased missile deployments near contested areas. Any miscalculation could trigger a dangerous escalation.",
      "escalation_risk": "low",
      "driving_agents": [
        "trade_analyser"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "China holds economic leverage through its dominance in key trade sectors, while India remains a significant but secondary partner.",
  "diplomatic_tone_trajectory": "Diplomatic tone remains cautiously positive, with limited high-level engagement. Recent statements emphasize cooperation but also underline strategic competition.",
  "escalation_probability_90d": 0.2,
  "escalation_signals": [],
  "de_escalation_signals": [],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:39:27.998529"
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
      "diplomatic_tone_trajectory: mentions a 'talks' that is not in the data ('Diplomatic exchanges remain largely positive, with ongoing talks and economic cooperation.')"
    ],
    "corrected": [],
    "uncited_dropped": [
      "escalation_signals: Increase in patrols along LAC",
      "escalation_signals: New trade restrictions on electronics",
      "de_escalation_signals: Joint military exercises",
      "de_escalation_signals: Bilateral trade talks",
      "escalation_signals: New troop deployments near LAC",
      "escalation_signals: Supply chain disruptions in electronics",
      "de_escalation_signals: Joint economic forums"
    ]
  },
  "generated_at": "2026-12-26T08:39:30.289003"
}
```

## USA-Israel (27.2s total)

### Console events
```
[0.0s] agent_progress orchestrator: Analysis request received. Initializing agents...
[0.5s] agent_started gdelt_monitor: Querying GDELT for USA + ISRAEL events in past 60 days...
[0.8s] agent_progress gdelt_monitor: Querying GDELT event stream...
[0.8s] agent_started sentiment_analyser: Fetching news articles for USA...
[0.8s] agent_started trade_analyser: Fetching bilateral trade data: USA ↔ ISRAEL...
[0.8s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[0.8s] agent_started un_voting: Analysing UN voting records for USA...
[1.2s] agent_complete un_voting: UN voting complete. Alignment: 70.99% over 5232 shared votes, 5yr trend: -5.0pp. (agent 1.1s)
[1.5s] agent_progress sentiment_analyser: 9 of 98 articles passed the relevance filter. Running XLM-RoBERTa...
[3.5s] agent_complete sentiment_analyser: Sentiment complete. 9 of 98 articles relevant (LOW CONFIDENCE). Overall: -0.310 | Velocity: +0.001 (agent 3.5s)
[4.7s] agent_complete trade_analyser: Trade analysis complete. Volume: $34,617,802,618 | Asymmetry: -0.348 | Leverage: USA (agent 4.6s)
[25.2s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.2s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.1s)
[25.3s] agent_started orchestrator: All agents complete. Computing stability score...
[25.3s] agent_progress orchestrator: Stability score: 72.0/100 (model score 47.43, analyst adjustment applied). Generating analysis...
[27.2s] agent_complete orchestrator: Intelligence brief generated
[27.2s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:39:41.496270"
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": -0.3103,
  "sentiment_by_domain": {
    "economic": -0.1246,
    "military": -0.5944,
    "diplomatic": -0.0012
  },
  "sentiment_velocity": 0.001,
  "topic_salience": [
    {
      "topic": "Diplomatic talks",
      "salience": 0.2222,
      "sentiment": 0.0862,
      "article_count": 2
    },
    {
      "topic": "United Nations",
      "salience": 0.2222,
      "sentiment": -0.4168,
      "article_count": 2
    },
    {
      "topic": "Border & territory",
      "salience": 0.1111,
      "sentiment": -0.8065,
      "article_count": 1
    }
  ],
  "article_count": 9,
  "fetched_count": 98,
  "low_confidence": true,
  "query_timestamp": "2026-12-26T08:39:43.885254"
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
  "query_timestamp": "2026-12-26T08:39:44.995686"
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
  "stale_age_hours": null,
  "avg_tone": null
}
```

### Brief
```json
{
  "country_a": "USA",
  "country_b": "ISRAEL",
  "stability_score": 72.0,
  "model_score": 47.43,
  "relationship_quality": "cooperative",
  "executive_summary": "Score 72/100 indicates a stable cooperative relationship defined by strong economic ties; United States holds trade leverage. UN General Assembly voting alignment is 71.0%. Media sentiment is moderately negative overall, with strong negative military coverage. Media sentiment is low confidence: only 9 relevant articles were found.",
  "top_flashpoints": [],
  "economic_leverage_analysis": "United States holds economic leverage through bilateral trade of $34.6B, especially in electronics, gems/jewellery, pharmaceuticals, and optical/medical instruments.",
  "diplomatic_tone_trajectory": "Diplomatic tone remains neutral, with limited public engagement beyond routine exchanges.",
  "escalation_probability_90d": 0.15,
  "escalation_signals": [],
  "de_escalation_signals": [],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:39:43.885254"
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
      "executive_summary: mentions a 'agreement' that is not in the data ('UN General Assembly voting alignment stands at 71.0%, reflecting broad agreement on many i')",
      "diplomatic_tone_trajectory: mentions a 'talks' that is not in the data ('Diplomatic interactions remain largely neutral, with occasional high‑profile talks reinfor')"
    ],
    "corrected": [],
    "uncited_dropped": [
      "escalation_signals: US arms shipment increase",
      "de_escalation_signals: Joint cyber‑security initiatives",
      "flashpoint: US arms sales to Israel"
    ]
  },
  "generated_at": "2026-12-26T08:40:07.538257"
}
```

## Russia-Ukraine (22.4s total)

### Console events
```
[0.8s] agent_progress orchestrator: Analysis request received. Initializing agents...
[2.5s] agent_started gdelt_monitor: Querying GDELT for RUSSIA + UKRAINE events in past 60 days...
[2.5s] agent_progress gdelt_monitor: Querying GDELT event stream...
[2.5s] agent_started sentiment_analyser: Fetching news articles for RUSSIA...
[2.5s] agent_started trade_analyser: Fetching bilateral trade data: RUSSIA ↔ UKRAINE...
[2.5s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[2.6s] agent_started un_voting: Analysing UN voting records for RUSSIA...
[3.7s] agent_progress sentiment_analyser: 44 of 96 articles passed the relevance filter. Running XLM-RoBERTa...
[4.2s] agent_complete un_voting: UN voting complete. Alignment: 58.96% over 2734 shared votes, 5yr trend: -7.2pp. (agent 3.4s)
[10.6s] agent_progress trade_analyser: No data for 2025, trying 2024...
[18.9s] agent_complete sentiment_analyser: Sentiment complete. 44 of 96 articles relevant. Overall: -0.557 | Velocity: UNAVAILABLE (agent 18.1s)
[19.0s] agent_progress gdelt_monitor: Retrieved 250 articles. Analysing tone and events...
[19.0s] agent_complete gdelt_monitor: GDELT complete. 250 articles. Intensity: 59.1/100 | Trend: de_escalating (agent 18.3s)
[20.7s] agent_error trade_analyser: Trade analysis failed: No trade data found for RUSSIA-UKRAINE in 2024 or 2023. Countries may not report to Comtrade.
[20.7s] agent_started orchestrator: All agents complete. Computing stability score...
[20.7s] agent_progress orchestrator: Stability score: 22.0/100 (model score 34.22, analyst adjustment applied). Generating analysis...
[22.4s] agent_complete orchestrator: Intelligence brief generated
[22.4s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:40:21.869209"
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": -0.5572,
  "sentiment_by_domain": {
    "economic": -0.7724,
    "military": -0.6013,
    "diplomatic": -0.5668
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Trade relations",
      "salience": 0.0682,
      "sentiment": -0.7549,
      "article_count": 3
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.0682,
      "sentiment": -0.374,
      "article_count": 3
    },
    {
      "topic": "Military",
      "salience": 0.0455,
      "sentiment": -0.7608,
      "article_count": 2
    },
    {
      "topic": "Sanctions",
      "salience": 0.0227,
      "sentiment": -0.8249,
      "article_count": 1
    },
    {
      "topic": "Border & territory",
      "salience": 0.0227,
      "sentiment": -0.1392,
      "article_count": 1
    }
  ],
  "article_count": 44,
  "fetched_count": 96,
  "low_confidence": false,
  "query_timestamp": "2026-12-26T08:40:36.613461"
}
```
**gdelt_monitor**
```json
{
  "event_intensity_score": 59.06,
  "trend_direction": "de_escalating",
  "cameo_signal": {
    "conflict_ratio": 0.391,
    "cooperation_ratio": 0.13,
    "neutral_ratio": 0.478,
    "violence_ratio": 0.0,
    "signal": "MODERATE_TENSION",
    "total_events": 46,
    "conflict_count": 9,
    "cooperation_count": 6,
    "neutral_count": 22,
    "avg_tone": -0.772
  },
  "top_articles": {
    "most_negative": [
      {
        "title": "Putin  Novichok  spook unit in frame for Serbia explosives factory blast that killed 17 and injured 1 , 700",
        "url": "https://www.mirror.co.uk/news/world-news/russia-gru-moscow-ukraine-serbia-37998894",
        "source": "mirror.co.uk",
        "tone": -4.0,
        "date": "20261221"
      },
      {
        "title": "Russia kills 4 in Ukraine as Kyiv attacks Crimea Kerch Bridge with 200 drones and missiles",
        "url": "https://www.wral.com/news/ap/1c181-russia-kills-4-in-ukraine-as-kyiv-attacks-crimeas-kerch-bridge-with-200-drones-and-missiles/",
        "source": "wral.com",
        "tone": -4.0,
        "date": "20261220"
      },
      {
        "title": "4 dead and dozens injured following Russian strikes on Ukrainian city",
        "url": "https://www.politico.eu/article/4-dead-dozens-injured-following-russian-strikes-ukrainian-city/",
        "source": "politico.eu",
        "tone": -4.0,
        "date": "20261220"
      },
      {
        "title": "Ukraine launches drone attack on Russia Arctic zone",
        "url": "https://en.apa.az/cis-countries/ukraine-launches-drone-attack-on-russias-arctic-zone-542827",
        "source": "en.apa.az",
        "tone": -4.0,
        "date": "20261217"
      },
      {
        "title": "Russia and Ukraine to swap 3 , 000 prisoners in largest exchange of war",
        "url": "https://www.bbc.com/news/articles/cm4gn138dl9wo",
        "source": "bbc.com",
        "tone": -4.0,
        "date": "20261215"
      }
    ],
    "most_positive": [
      {
        "title": "Trump announces three ceasefire agreements between Russia and Ukraine",
        "url": "https://en.apa.az/america/trump-announces-three-ceasefire-agreements-between-russia-and-ukraine-542175",
        "source": "en.apa.az",
        "tone": 3.0,
        "date": "20261214"
      },
      {
        "title": "Kushner : US is not putting pressure on either Ukraine or Russia in peace talks",
        "url": "https://en.apa.az/america/kushner-us-is-not-putting-pressure-on-either-ukraine-or-russia-in-peace-talks-542750",
        "source": "en.apa.az",
        "tone": 1.5,
        "date": "20261216"
      },
      {
        "title": "Holiday travel faces major chaos . And , temporary ceasefire begins in Ukraine , Russia – Ghanamma . com",
        "url": "https://www.ghanamma.com/2026/12/24/holiday-travel-faces-major-chaos-and-temporary-ceasefire-begins-in-ukraine-russia-9/",
        "source": "ghanamma.com",
        "tone": 1.5,
        "date": "20261224"
      },
      {
        "title": "An hourslong Russian barrage on the eve of a Christmas ceasefire kills 17 in Ukraine",
        "url": "https://www.eldoradonews.com/news/2026/dec/23/an-hourslong-russian-barrage-on-the-eve-of-a/",
        "source": "eldoradonews.com",
        "tone": 1.5,
        "date": "20261224"
      },
      {
        "title": "A ceasefire between Russia and Ukraine is in effect",
        "url": "https://www.plenglish.com/news/2026/12/24/a-ceasefire-between-russia-and-ukraine-is-in-effect/",
        "source": "plenglish.com",
        "tone": 1.5,
        "date": "20261224"
      }
    ],
    "related": [
      {
        "title": "Russia and Ukraine Christmas truce holds but Kremlin resists calls to extend it",
        "url": "https://akipress.com/news:938729:Russia_and_Ukraine_Christmas_truce_holds_but_Kremlin_resists_calls_to_extend_it/",
        "source": "akipress.com",
        "tone": 0.0,
        "date": "20261226"
      },
      {
        "title": "Russian missiles pummel Ukraine as Christmas truce ends",
        "url": "https://www.wisn.com/article/russian-missiles-drones-ukraine-christmas-truce-ends/74795279",
        "source": "wisn.com",
        "tone": 0.0,
        "date": "20261226"
      },
      {
        "title": "Ukraine , Russia trade blame amid Christmas truce",
        "url": "https://www.dailyliberal.com.au/story/9414037/ukraine-russia-trade-blame-amid-christmas-truce/",
        "source": "dailyliberal.com.au",
        "tone": 0.0,
        "date": "20261225"
      },
      {
        "title": "Ukraine FP - 7 : The homegrown ballistic missile that gives Kyiv much - needed boost",
        "url": "https://www.independent.co.uk/news/world/europe/ukraine-ballistic-missile-fp-7-russia-strike-b3108330.html",
        "source": "independent.co.uk",
        "tone": 0.0,
        "date": "20261225"
      },
      {
        "title": "Ukraine and Russia trade blame over violations as Christmas truce begins",
        "url": "https://www.yahoo.com/news/articles/us-monitor-christmas-ceasefire-ukraine-075154359.html",
        "source": "yahoo.com",
        "tone": 0.0,
        "date": "20261224"
      }
    ],
    "relevance": "full",
    "data_unavailable": false
  },
  "article_count": 250,
  "scoring_article_count": 46,
  "gdelt_has_data": true,
  "data_unavailable": false,
  "data_period_days": 60,
  "stale_age_hours": null,
  "avg_tone": -0.772
}
```

### Brief
```json
{
  "country_a": "RUSSIA",
  "country_b": "UKRAINE",
  "stability_score": 22.0,
  "model_score": 34.22,
  "relationship_quality": "hostile",
  "executive_summary": "Score 22/100, classification HOSTILE, defining feature full‑scale invasion. Trade unavailable. UN alignment 59.0% with recent divergences. Media sentiment strongly negative across all categories. Triggers to watch: Kerch Bridge drone attack.",
  "top_flashpoints": [
    {
      "title": "Kerch Bridge drone strike",
      "description": "Ukraine launched 200 drones and missiles against the Kerch Bridge, a critical Russian supply route, resulting in Russian casualties. The attack escalates maritime tensions and threatens Russian logistics.",
      "escalation_risk": "high",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.wral.com/news/ap/1c181-russia-kills-4-in-ukraine-as-kyiv-attacks-crimeas-kerch-bridge-with-200-drones-and-missiles/",
        "https://en.apa.az/cis-countries/ukraine-launches-drone-attack-on-russias-arctic-zone-542827"
      ],
      "key_indicators": [],
      "confidence": "low"
    },
    {
      "title": "Russian strikes on Ukrainian city",
      "description": "Russian forces inflicted civilian casualties in a Ukrainian city, intensifying local resistance and international condemnation. The incident heightens the risk of retaliatory strikes.",
      "escalation_risk": "medium",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.politico.eu/article/4-dead-dozens-injured-following-russian-strikes-ukrainian-city/"
      ],
      "key_indicators": [],
      "confidence": "low"
    },
    {
      "title": "Ukraine drone attack on Russian Arctic zone",
      "description": "Ukraine targeted a Russian Arctic zone with a drone strike, signaling willingness to extend conflict into strategic northern regions. This could provoke Russian defensive escalation.",
      "escalation_risk": "low",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low"
    },
    {
      "title": "Prisoner exchange agreement",
      "description": "Both sides agreed to swap 3,000 prisoners, a diplomatic gesture that may temporarily reduce tensions but does not alter the underlying conflict.",
      "escalation_risk": "low",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.bbc.com/news/articles/cm4gn138dl9wo"
      ],
      "key_indicators": [],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade data was unavailable.",
  "diplomatic_tone_trajectory": "Diplomatic interactions remain hostile, with sporadic ceasefire talks that have not produced lasting de-escalation. The tone is largely negative, reflecting ongoing military confrontations.",
  "escalation_probability_90d": 0.7,
  "escalation_signals": [
    "Kerch Bridge drone attack"
  ],
  "de_escalation_signals": [],
  "data_freshness": {
    "gdelt": "2026-12-26T08:40:36.717506",
    "un_voting": "2025-12-18",
    "trade": "unavailable",
    "sentiment": "2026-12-26T08:40:36.613461"
  },
  "data_availability": {
    "gdelt": true,
    "un_voting": true,
    "trade": false,
    "sentiment": true
  },
  "data_status": {
    "gdelt": "live",
    "un_voting": "live",
    "trade": "unavailable",
    "sentiment": "live"
  },
  "validation": {
    "source": "llm",
    "regenerated": false,
    "violations_found": [
      "economic_leverage_analysis: interprets trade data, which is unavailable ('No economic leverage data available.')",
      "de_escalation_signals: also listed as a risk ('Prisoner exchange')"
    ],
    "corrected": [
      "economic_leverage_analysis: interprets trade data, which is unavailable ('No economic leverage data available.')",
      "de_escalation_signals: also listed as a risk ('Prisoner exchange')"
    ],
    "uncited_dropped": [
      "escalation_signals: Russian civilian casualties"
    ]
  },
  "generated_at": "2026-12-26T08:40:40.120283"
}
```

## France-Germany (25.9s total)

### Console events
```
[0.1s] agent_progress orchestrator: Analysis request received. Initializing agents...
[0.6s] agent_started gdelt_monitor: Querying GDELT for FRANCE + GERMANY events in past 60 days...
[0.6s] agent_progress gdelt_monitor: Querying GDELT event stream...
[0.6s] agent_started sentiment_analyser: Fetching news articles for FRANCE...
[0.6s] agent_started trade_analyser: Fetching bilateral trade data: FRANCE ↔ GERMANY...
[0.6s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[0.6s] agent_started un_voting: Analysing UN voting records for FRANCE...
[0.9s] agent_complete un_voting: UN voting complete. Alignment: 84.66% over 4954 shared votes, 5yr trend: -0.2pp. (agent 0.8s)
[1.2s] agent_progress sentiment_analyser: 5 of 97 articles passed the relevance filter. Running XLM-RoBERTa...
[1.6s] agent_complete sentiment_analyser: Sentiment complete. 5 of 97 articles relevant (LOW CONFIDENCE). Overall: -0.417 | Velocity: UNAVAILABLE (agent 1.6s)
[4.7s] agent_complete trade_analyser: Trade analysis complete. Volume: $190,865,359,798 | Asymmetry: +0.078 | Leverage: BALANCED (agent 4.6s)
[25.1s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.1s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[25.1s] agent_started orchestrator: All agents complete. Computing stability score...
[25.1s] agent_progress orchestrator: Stability score: 78.0/100 (model score 61.21, analyst adjustment applied). Generating analysis...
[25.9s] agent_complete orchestrator: Intelligence brief generated
[25.9s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:40:51.048112"
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": -0.4175,
  "sentiment_by_domain": {
    "economic": -0.393,
    "military": -0.6623,
    "diplomatic": 0.0932
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Border & territory",
      "salience": 0.4,
      "sentiment": -0.6623,
      "article_count": 2
    },
    {
      "topic": "Sanctions",
      "salience": 0.2,
      "sentiment": -0.8791,
      "article_count": 1
    }
  ],
  "article_count": 5,
  "fetched_count": 97,
  "low_confidence": true,
  "query_timestamp": "2026-12-26T08:40:51.772490"
}
```
**trade_analyser**
```json
{
  "trade_volume_usd": 190865359797.685,
  "trade_balance_usd": -6573990063.075012,
  "dependency_asymmetry_score": 0.0781,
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
  "query_timestamp": "2026-12-26T08:40:54.798714"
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
  "stale_age_hours": null,
  "avg_tone": null
}
```

### Brief
```json
{
  "country_a": "FRANCE",
  "country_b": "GERMANY",
  "stability_score": 78.0,
  "model_score": 61.21,
  "relationship_quality": "cooperative",
  "executive_summary": "France and Germany maintain a cooperative relationship, defined by their status as founding EU and NATO allies and the deepened cooperation under the Aachen Treaty. Bilateral trade totals $190.9 B with balanced economic leverage. UN General Assembly voting alignment is 84.7 %. Media sentiment is strongly negative across economic, military, and diplomatic coverage. Triggers to watch: Energy policy divergence. Media sentiment is low confidence: only 5 relevant articles were found.",
  "top_flashpoints": [
    {
      "title": "EU fiscal rule disagreement",
      "description": "Disputes over EU fiscal rules create friction between France and Germany, potentially affecting budgetary cooperation and policy coordination. The disagreement could strain joint initiatives and lead to divergent positions in EU institutions.",
      "escalation_risk": "medium",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low"
    },
    {
      "title": "Energy policy divergence",
      "description": "France’s pro‑nuclear stance contrasts with Germany’s post‑nuclear strategy, leading to differing priorities in energy security and climate policy. This divergence may complicate joint energy projects and policy alignment within the EU.",
      "escalation_risk": "medium",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "France and Germany share balanced economic leverage, with no single country holding decisive influence over the other in trade relations.",
  "diplomatic_tone_trajectory": "Diplomatic tone remains neutral, with institutional disagreements reflected in media coverage but no escalation of conflict. Both countries continue to engage in joint initiatives under the Aachen Treaty, maintaining a stable cooperative stance.",
  "escalation_probability_90d": 0.3,
  "escalation_signals": [
    "Energy policy divergence"
  ],
  "de_escalation_signals": [
    "Aachen Treaty cooperation"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:40:51.772490"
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
    "violations_found": [],
    "corrected": [],
    "uncited_dropped": [
      "escalation_signals: EU fiscal rule disagreement"
    ]
  },
  "generated_at": "2026-12-26T08:41:16.087376"
}
```
