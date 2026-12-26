# MERIDIAN live results, fourth run, data-built briefs (2026-12-26)

One request per pair. Produced by the code as committed before this file was written.

## India-China (28.3s total)

### Console events
```
[0.1s] agent_progress orchestrator: Analysis request received. Initializing agents...
[0.8s] agent_started gdelt_monitor: Querying GDELT for INDIA + CHINA events in past 60 days...
[0.8s] agent_progress gdelt_monitor: Querying GDELT event stream...
[0.8s] agent_started sentiment_analyser: Fetching news articles for INDIA...
[0.8s] agent_started trade_analyser: Fetching bilateral trade data: INDIA ↔ CHINA...
[0.8s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[0.8s] agent_started un_voting: Analysing UN voting records for INDIA...
[1.5s] agent_progress sentiment_analyser: 17 of 100 articles passed the relevance filter. Running XLM-RoBERTa...
[4.7s] agent_complete un_voting: UN voting complete. Alignment: 80.91% over 5286 shared votes, 5yr trend: -4.1pp. (agent 4.6s)
[16.5s] agent_complete trade_analyser: Trade analysis complete. Volume: $167,580,891,645 | Asymmetry: +0.001 | Leverage: CHINA (agent 16.5s)
[20.9s] agent_complete sentiment_analyser: Sentiment complete. 17 of 100 articles relevant. Overall: +0.094 | Velocity: UNAVAILABLE (agent 20.8s)
[25.1s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.1s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[25.2s] agent_started orchestrator: All agents complete. Computing stability score...
[25.2s] agent_progress orchestrator: Stability score: 52/100 (model score 66.32, analyst adjustment applied). Building the brief...
[28.3s] agent_complete orchestrator: Intelligence brief generated
[28.3s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:48:29.249154"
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
  "query_timestamp": "2026-12-26T08:48:41.133661"
}
```
**sentiment_analyser**
```json
{
  "overall_sentiment": 0.0943,
  "sentiment_by_domain": {
    "economic": -0.0292,
    "military": 0.0798,
    "diplomatic": 0.3679
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Trade relations",
      "salience": 0.5882,
      "sentiment": -0.0588,
      "article_count": 10
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.1176,
      "sentiment": 0.3838,
      "article_count": 2
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.1176,
      "sentiment": 0.1142,
      "article_count": 2
    },
    {
      "topic": "Technology",
      "salience": 0.0588,
      "sentiment": 0.526,
      "article_count": 1
    },
    {
      "topic": "Border & territory",
      "salience": 0.0588,
      "sentiment": 0.0798,
      "article_count": 1
    },
    {
      "topic": "Human rights",
      "salience": 0.0588,
      "sentiment": 0.0798,
      "article_count": 1
    }
  ],
  "article_count": 17,
  "fetched_count": 100,
  "low_confidence": false,
  "query_timestamp": "2026-12-26T08:48:45.507355"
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
  "country_a": "INDIA",
  "country_b": "CHINA",
  "stability_score": 52.0,
  "model_score": 66.32,
  "relationship_quality": "tense",
  "executive_summary": "The India-China relationship scores 52/100 on the stability index and is classified TENSE. Unavailable for this brief: conflict monitoring. Bilateral trade is $167.6B. India runs a goods trade deficit of $131.4B with China. China holds the economic leverage. UN General Assembly voting alignment is 80.9%, down 4.1 points over five years. Media sentiment is neutral overall (+0.09). Economic sentiment is neutral (-0.03). Military sentiment is neutral (+0.08). Diplomatic sentiment is positive (+0.37).",
  "analysis": "",
  "selected_headlines": [],
  "top_flashpoints": [
    {
      "title": "Standing background issue",
      "description": "Background: \"Ongoing border dispute along the Line of Actual Control.\"",
      "escalation_risk": "medium",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "context"
    },
    {
      "title": "Standing background issue",
      "description": "Background: \"The 2020 Galwan Valley clash killed soldiers on both sides.\"",
      "escalation_risk": "medium",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "context"
    },
    {
      "title": "UN voting divergence",
      "description": "UN vote split: \"Protection of migrants : resolution / adopted by the General Assembly\"",
      "escalation_risk": "low",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "un_divergence"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade is $167.6B. India runs a goods trade deficit of $131.4B with China. China holds the economic leverage.",
  "diplomatic_tone_trajectory": "UN General Assembly voting alignment is 80.9%, down 4.1 points over five years. Media sentiment is neutral overall (+0.09). Economic sentiment is neutral (-0.03). Military sentiment is neutral (+0.08). Diplomatic sentiment is positive (+0.37).",
  "escalation_probability_90d": 0.2,
  "escalation_signals": [
    "Background: \"Ongoing border dispute along the Line of Actual Control.\"",
    "Background: \"The 2020 Galwan Valley clash killed soldiers on both sides.\"",
    "UN vote split: \"Protection of migrants : resolution / adopted by the General Assembly\""
  ],
  "de_escalation_signals": [],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:48:45.507355"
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
    "analysis": "left out: uses words that are not in the facts: neutral, positive, remain, sentiments",
    "statement_failures": []
  },
  "generated_at": "2026-12-26T08:48:52.903951"
}
```

## USA-Israel (45.0s total)

### Console events
```
[0.4s] agent_progress orchestrator: Analysis request received. Initializing agents...
[1.8s] agent_started gdelt_monitor: Querying GDELT for USA + ISRAEL events in past 60 days...
[1.8s] agent_progress gdelt_monitor: Querying GDELT event stream...
[2.8s] agent_started sentiment_analyser: Fetching news articles for USA...
[3.8s] agent_started trade_analyser: Fetching bilateral trade data: USA ↔ ISRAEL...
[4.3s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[5.7s] agent_started un_voting: Analysing UN voting records for USA...
[5.8s] agent_progress sentiment_analyser: 9 of 98 articles passed the relevance filter. Running XLM-RoBERTa...
[6.8s] agent_complete un_voting: UN voting complete. Alignment: 70.99% over 5232 shared votes, 5yr trend: -5.0pp. (agent 6.4s)
[14.1s] agent_complete trade_analyser: Trade analysis complete. Volume: $34,617,802,618 | Asymmetry: -0.348 | Leverage: USA (agent 13.7s)
[25.7s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.8s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.3s)
[43.1s] agent_complete sentiment_analyser: Sentiment complete. 9 of 98 articles relevant (LOW CONFIDENCE). Overall: -0.310 | Velocity: +0.001 (agent 42.8s)
[43.2s] agent_started orchestrator: All agents complete. Computing stability score...
[43.2s] agent_progress orchestrator: Stability score: 72/100 (model score 47.43, analyst adjustment applied). Building the brief...
[45.0s] agent_complete orchestrator: Intelligence brief generated
[45.0s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:49:09.704058"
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
  "query_timestamp": "2026-12-26T08:49:17.013047"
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
  "query_timestamp": "2026-12-26T08:49:46.075051"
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
  "executive_summary": "The United States-Israel relationship scores 72/100 on the stability index and is classified COOPERATIVE. Unavailable for this brief: conflict monitoring. Bilateral trade is $34.6B. United States runs a goods trade deficit of $7.0B with Israel. United States holds the economic leverage. UN General Assembly voting alignment is 71.0%, down 5.0 points over five years. Media sentiment is moderately negative overall (-0.31). Economic sentiment is mildly negative (-0.12). Military sentiment is strongly negative (-0.59). Diplomatic sentiment is neutral (-0.00). Media sentiment is low confidence: only 9 relevant articles were found.",
  "analysis": "",
  "selected_headlines": [],
  "top_flashpoints": [
    {
      "title": "UN voting divergence",
      "description": "UN vote split: \"Promotion and protection of human rights in the context of digital technologies : resolution / adopted by the General As...\"",
      "escalation_risk": "low",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "un_divergence"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade is $34.6B. United States runs a goods trade deficit of $7.0B with Israel. United States holds the economic leverage.",
  "diplomatic_tone_trajectory": "UN General Assembly voting alignment is 71.0%, down 5.0 points over five years. Media sentiment is moderately negative overall (-0.31). Economic sentiment is mildly negative (-0.12). Military sentiment is strongly negative (-0.59). Diplomatic sentiment is neutral (-0.00). Media sentiment is low confidence: only 9 relevant articles were found.",
  "escalation_probability_90d": 0.1,
  "escalation_signals": [
    "UN vote split: \"Promotion and protection of human rights in the context of digital technologies : resolution / adopted by the General As...\""
  ],
  "de_escalation_signals": [],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:49:46.075051"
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
    "analysis": "left out: uses words that are not in the facts: negative, strongly",
    "statement_failures": []
  },
  "generated_at": "2026-12-26T08:49:47.885768"
}
```

## Russia-Ukraine (49.7s total)

### Console events
```
[1.3s] agent_progress orchestrator: Analysis request received. Initializing agents...
[1.3s] agent_started gdelt_monitor: Querying GDELT for RUSSIA + UKRAINE events in past 60 days...
[1.3s] agent_progress gdelt_monitor: Querying GDELT event stream...
[1.3s] agent_progress gdelt_monitor: Retrieved 250 articles. Analysing tone and events...
[3.6s] agent_complete gdelt_monitor: GDELT complete. 250 articles. Intensity: 63.2/100 | Trend: stable (agent 0.7s)
[3.6s] agent_started sentiment_analyser: Fetching news articles for RUSSIA...
[3.6s] agent_started trade_analyser: Fetching bilateral trade data: RUSSIA ↔ UKRAINE...
[3.6s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[3.6s] agent_started un_voting: Analysing UN voting records for RUSSIA...
[7.8s] agent_progress sentiment_analyser: 44 of 96 articles passed the relevance filter. Running XLM-RoBERTa...
[9.7s] agent_complete un_voting: UN voting complete. Alignment: 58.96% over 2734 shared votes, 5yr trend: -7.2pp. (agent 8.4s)
[24.1s] agent_progress trade_analyser: No data for 2025, trying 2024...
[35.8s] agent_error trade_analyser: Trade analysis failed: No trade data found for RUSSIA-UKRAINE in 2024 or 2023. Countries may not report to Comtrade.
[48.0s] agent_complete sentiment_analyser: Sentiment complete. 44 of 96 articles relevant. Overall: -0.557 | Velocity: UNAVAILABLE (agent 46.8s)
[48.1s] agent_started orchestrator: All agents complete. Computing stability score...
[48.1s] agent_progress orchestrator: Stability score: 22/100 (model score 32.3, analyst adjustment applied). Building the brief...
[49.7s] agent_complete orchestrator: Intelligence brief generated
[49.7s] brief_complete orchestrator: Intelligence brief generated
```

### Left-panel payloads
**gdelt_monitor**
```json
{
  "event_intensity_score": 63.19,
  "trend_direction": "stable",
  "cameo_signal": {
    "conflict_ratio": 0.522,
    "cooperation_ratio": 0.087,
    "neutral_ratio": 0.391,
    "violence_ratio": 0.0,
    "signal": "MODERATE_TENSION",
    "total_events": 46,
    "conflict_count": 9,
    "cooperation_count": 4,
    "neutral_count": 18,
    "avg_tone": -1.098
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
        "title": "A ceasefire between Russia and Ukraine is in effect",
        "url": "https://www.plenglish.com/news/2026/12/24/a-ceasefire-between-russia-and-ukraine-is-in-effect/",
        "source": "plenglish.com",
        "tone": 1.5,
        "date": "20261224"
      },
      {
        "title": "Russia and Ukraine accuse each other of violating Christmas ceasefire – Ghanamma . com",
        "url": "https://www.ghanamma.com/2026/12/24/russia-and-ukraine-accuse-each-other-of-violating-christmas-ceasefire-2/",
        "source": "ghanamma.com",
        "tone": 0.5,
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
        "title": "Ukraine , Russia trade blame amid Christmas truce",
        "url": "https://www.dailyliberal.com.au/story/9414037/ukraine-russia-trade-blame-amid-christmas-truce/",
        "source": "dailyliberal.com.au",
        "tone": 0.0,
        "date": "20261225"
      },
      {
        "title": "Ukraine and Russia trade blame over violations as Christmas truce begins",
        "url": "https://www.yahoo.com/news/articles/us-monitor-christmas-ceasefire-ukraine-075154359.html",
        "source": "yahoo.com",
        "tone": 0.0,
        "date": "20261224"
      },
      {
        "title": "A US - brokered Christmas truce begins between Russia and Ukraine",
        "url": "https://www.asiaone.com/world/us-brokered-christmas-truce-begins-between-russia-and-ukraine",
        "source": "asiaone.com",
        "tone": 0.0,
        "date": "20261224"
      },
      {
        "title": "Arab News | Ukraine receives 251 bodies in swap with Russia",
        "url": "https://www.arabnews.com/world/ukraine-receives-251-bodies-in-swap-with-russia-3017672",
        "source": "arabnews.com",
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
  "avg_tone": -1.098
}
```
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
  "query_timestamp": "2026-12-26T08:50:07.638797"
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
  "query_timestamp": "2026-12-26T08:50:46.078936"
}
```

### Brief
```json
{
  "country_a": "RUSSIA",
  "country_b": "UKRAINE",
  "stability_score": 22.0,
  "model_score": 32.3,
  "relationship_quality": "hostile",
  "executive_summary": "The Russia-Ukraine relationship scores 22/100 on the stability index and is classified HOSTILE. Unavailable for this brief: trade dependency. UN General Assembly voting alignment is 59.0%, down 7.2 points over five years. Headline-based conflict intensity is 63/100. Media sentiment is strongly negative overall (-0.56). Economic sentiment is strongly negative (-0.77). Military sentiment is strongly negative (-0.60). Diplomatic sentiment is strongly negative (-0.57).",
  "analysis": "Two are a hostile relationship with a stability index. Conflict intensity shows a picture.",
  "selected_headlines": [
    {
      "title": "Russia kills 4 in Ukraine as Kyiv attacks Crimea Kerch Bridge with 200 drones and missiles",
      "url": "https://www.wral.com/news/ap/1c181-russia-kills-4-in-ukraine-as-kyiv-attacks-crimeas-kerch-bridge-with-200-drones-and-missiles/"
    }
  ],
  "top_flashpoints": [
    {
      "title": "Reported headline",
      "description": "Headline: \"Russia kills 4 in Ukraine as Kyiv attacks Crimea Kerch Bridge with 200 drones and missiles\"",
      "escalation_risk": "medium",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.wral.com/news/ap/1c181-russia-kills-4-in-ukraine-as-kyiv-attacks-crimeas-kerch-bridge-with-200-drones-and-missiles/"
      ],
      "key_indicators": [],
      "confidence": "medium",
      "evidence_type": "headline"
    },
    {
      "title": "Reported headline",
      "description": "Headline: \"4 dead and dozens injured following Russian strikes on Ukrainian city\"",
      "escalation_risk": "high",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.politico.eu/article/4-dead-dozens-injured-following-russian-strikes-ukrainian-city/"
      ],
      "key_indicators": [],
      "confidence": "medium",
      "evidence_type": "headline"
    },
    {
      "title": "Standing background issue",
      "description": "Background: \"Russia launched a full-scale invasion of Ukraine in February 2022 and the war is ongoing, with heavy casualties.\"",
      "escalation_risk": "medium",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "context"
    },
    {
      "title": "Standing background issue",
      "description": "Background: \"Western sanctions on Russia; NATO states supply weapons to Ukraine.\"",
      "escalation_risk": "medium",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "context"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade data was unavailable.",
  "diplomatic_tone_trajectory": "UN General Assembly voting alignment is 59.0%, down 7.2 points over five years. Media sentiment is strongly negative overall (-0.56). Economic sentiment is strongly negative (-0.77). Military sentiment is strongly negative (-0.60). Diplomatic sentiment is strongly negative (-0.57).",
  "escalation_probability_90d": 0.65,
  "escalation_signals": [
    "Headline: \"Russia kills 4 in Ukraine as Kyiv attacks Crimea Kerch Bridge with 200 drones and missiles\"",
    "Headline: \"4 dead and dozens injured following Russian strikes on Ukrainian city\"",
    "Background: \"Russia launched a full-scale invasion of Ukraine in February 2022 and the war is ongoing, with heavy casualties.\"",
    "Background: \"Western sanctions on Russia; NATO states supply weapons to Ukraine.\""
  ],
  "de_escalation_signals": [
    "Headline: \"Trump announces three ceasefire agreements between Russia and Ukraine\"",
    "Headline: \"Kushner : US is not putting pressure on either Ukraine or Russia in peace talks\""
  ],
  "data_freshness": {
    "gdelt": "2026-12-26T08:40:36.717506",
    "un_voting": "2025-12-18",
    "trade": "unavailable",
    "sentiment": "2026-12-26T08:50:46.078936"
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
    "analysis": "accepted",
    "statement_failures": []
  },
  "generated_at": "2026-12-26T08:50:47.724956"
}
```

## France-Germany (27.1s total)

### Console events
```
[0.0s] agent_progress orchestrator: Analysis request received. Initializing agents...
[0.7s] agent_started gdelt_monitor: Querying GDELT for FRANCE + GERMANY events in past 60 days...
[0.8s] agent_progress gdelt_monitor: Querying GDELT event stream...
[0.8s] agent_started sentiment_analyser: Fetching news articles for FRANCE...
[0.8s] agent_started trade_analyser: Fetching bilateral trade data: FRANCE ↔ GERMANY...
[0.8s] agent_progress trade_analyser: Querying Comtrade for 2025 trade data...
[0.8s] agent_started un_voting: Analysing UN voting records for FRANCE...
[1.3s] agent_complete un_voting: UN voting complete. Alignment: 84.66% over 4954 shared votes, 5yr trend: -0.2pp. (agent 1.3s)
[1.8s] agent_progress sentiment_analyser: 5 of 97 articles passed the relevance filter. Running XLM-RoBERTa...
[2.8s] agent_complete sentiment_analyser: Sentiment complete. 5 of 97 articles relevant (LOW CONFIDENCE). Overall: -0.417 | Velocity: UNAVAILABLE (agent 2.7s)
[7.6s] agent_complete trade_analyser: Trade analysis complete. Volume: $190,865,359,798 | Asymmetry: +0.078 | Leverage: BALANCED (agent 7.5s)
[25.0s] agent_progress gdelt_monitor: Retrieved 0 articles. Analysing tone and events...
[25.1s] agent_complete gdelt_monitor: GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5) (agent 25.0s)
[25.1s] agent_started orchestrator: All agents complete. Computing stability score...
[25.1s] agent_progress orchestrator: Stability score: 78/100 (model score 61.21, analyst adjustment applied). Building the brief...
[27.1s] agent_complete orchestrator: Intelligence brief generated
[27.1s] brief_complete orchestrator: Intelligence brief generated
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
  "query_timestamp": "2026-12-26T08:50:59.035256"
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
  "query_timestamp": "2026-12-26T08:51:00.517722"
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
  "query_timestamp": "2026-12-26T08:51:05.311500"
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
  "executive_summary": "The France-Germany relationship scores 78/100 on the stability index and is classified COOPERATIVE. Unavailable for this brief: conflict monitoring. Bilateral trade is $190.9B. France runs a goods trade deficit of $6.6B with Germany. Economic leverage is balanced. UN General Assembly voting alignment is 84.7%, down 0.2 points over five years. Media sentiment is strongly negative overall (-0.42). Economic sentiment is strongly negative (-0.39). Military sentiment is strongly negative (-0.66). Diplomatic sentiment is neutral (+0.09). Media sentiment is low confidence: only 5 relevant articles were found.",
  "analysis": "",
  "selected_headlines": [],
  "top_flashpoints": [
    {
      "title": "Standing background issue",
      "description": "Background: \"Friction points: EU fiscal rules, energy policy (France pro-nuclear, Germany post-nuclear) and defence spending priorities.\"",
      "escalation_risk": "medium",
      "driving_agents": [],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "context"
    },
    {
      "title": "UN voting divergence",
      "description": "UN vote split: \"The right to development : resolution / adopted by the General Assembly\"",
      "escalation_risk": "low",
      "driving_agents": [
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [],
      "confidence": "low",
      "evidence_type": "un_divergence"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade is $190.9B. France runs a goods trade deficit of $6.6B with Germany. Economic leverage is balanced.",
  "diplomatic_tone_trajectory": "UN General Assembly voting alignment is 84.7%, down 0.2 points over five years. Media sentiment is strongly negative overall (-0.42). Economic sentiment is strongly negative (-0.39). Military sentiment is strongly negative (-0.66). Diplomatic sentiment is neutral (+0.09). Media sentiment is low confidence: only 5 relevant articles were found.",
  "escalation_probability_90d": 0.1,
  "escalation_signals": [
    "Background: \"Friction points: EU fiscal rules, energy policy (France pro-nuclear, Germany post-nuclear) and defence spending priorities.\"",
    "UN vote split: \"The right to development : resolution / adopted by the General Assembly\""
  ],
  "de_escalation_signals": [
    "Background: \"Founding axis of the European Union and NATO allies since 1955, the most economically integrated relationship in Europe.\"",
    "Background: \"The Aachen Treaty (2019) deepened cooperation on defence, foreign policy and culture.\""
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T08:51:00.517722"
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
    "analysis": "left out: names a country; say 'the two countries'",
    "statement_failures": []
  },
  "generated_at": "2026-12-26T08:51:24.849763"
}
```
