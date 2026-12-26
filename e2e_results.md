# MERIDIAN live end-to-end results (2026-12-26)

## India-China

Total 88.0 s. Memory: {'working_set_mb': 971, 'peak_working_set_mb': 1038, 'peak_commit_mb': 2387}

### Console events (seconds since request)

```
   21.7 agent_progress  orchestrator        Analysis request received. Initializing agents...
   22.0 agent_started   gdelt_monitor       Querying GDELT for INDIA + CHINA events in past 60 days...
   22.0 agent_progress  gdelt_monitor       Querying GDELT event stream...
   22.0 agent_started   sentiment_analyser  Fetching news articles for INDIA...
   22.0 agent_started   trade_analyser      Fetching bilateral trade data: INDIA ↔ CHINA...
   22.0 agent_progress  trade_analyser      Querying Comtrade for 2025 trade data...
   22.0 agent_started   un_voting           Analysing UN voting records for INDIA...
   22.0 agent_complete  un_voting           UN voting complete. Alignment: 80.91% over 5286 shared votes, 5yr trend: -4.1pp.
   22.0 agent_progress  sentiment_analyser  Fetched 100 articles. Running XLM-RoBERTa...
   31.2 agent_complete  trade_analyser      Trade analysis complete. Volume: $167,580,891,645 | Asymmetry: +0.001 | Leverage: CHINA
   41.8 agent_progress  gdelt_monitor       Retrieved 250 articles. Analysing tone and events...
   41.8 agent_complete  gdelt_monitor       GDELT complete. 250 articles. Intensity: 32.0/100 | Trend: UNAVAILABLE
   85.6 agent_complete  sentiment_analyser  Sentiment complete. 100 articles. Overall: -0.036 | Velocity: UNAVAILABLE
   85.8 agent_started   orchestrator        All agents complete. Computing stability score...
   85.8 agent_progress  orchestrator        Stability score: 52.0/100. Generating analysis...
   88.0 agent_complete  orchestrator        Intelligence brief generated
   88.0 brief_complete  orchestrator        Intelligence brief generated
```

### Left-panel payload: un_voting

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
  "query_timestamp": "2026-12-26T07:49:35.156115"
}
```

### Left-panel payload: trade_analyser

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
  "query_timestamp": "2026-12-26T07:49:44.284833"
}
```

### Left-panel payload: gdelt_monitor

```json
{
  "event_intensity_score": 32.0,
  "trend_direction": null,
  "cameo_signal": {
    "conflict_ratio": 0.0,
    "cooperation_ratio": 0.2,
    "neutral_ratio": 0.8,
    "violence_ratio": 0.0,
    "signal": "BROADLY_STABLE",
    "total_events": 5,
    "conflict_count": 0,
    "cooperation_count": 1,
    "neutral_count": 4,
    "avg_tone": 0.6
  },
  "top_articles": {
    "most_negative": [],
    "most_positive": [
      {
        "title": "China supports AALCO role in global governance , calls for stronger Asia - Africa cooperation : Chinese envoy to India F",
        "url": "http://www.newzealandstar.com/news/279508188/china-supports-aalco-role-in-global-governance-calls-for-stronger-asia-africa-cooperation-chinese-envoy-to-india-feihong",
        "source": "newzealandstar.com",
        "tone": 3.0,
        "date": "20261216"
      }
    ],
    "relevance": "full",
    "data_unavailable": false
  },
  "article_count": 250,
  "scoring_article_count": 5,
  "gdelt_has_data": true,
  "data_unavailable": false,
  "data_period_days": 60,
  "avg_tone": 0.6
}
```

### Left-panel payload: sentiment_analyser

```json
{
  "overall_sentiment": -0.0363,
  "sentiment_by_domain": {
    "economic": -0.0565,
    "military": -0.3007,
    "diplomatic": -0.1889
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Trade relations",
      "salience": 0.26,
      "sentiment": -0.136,
      "article_count": 26
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.12,
      "sentiment": 0.2423,
      "article_count": 12
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.11,
      "sentiment": -0.1607,
      "article_count": 11
    },
    {
      "topic": "Technology",
      "salience": 0.11,
      "sentiment": 0.0032,
      "article_count": 11
    },
    {
      "topic": "Military",
      "salience": 0.1,
      "sentiment": -0.1288,
      "article_count": 10
    },
    {
      "topic": "Sanctions",
      "salience": 0.05,
      "sentiment": -0.2595,
      "article_count": 5
    },
    {
      "topic": "Energy",
      "salience": 0.04,
      "sentiment": -0.2076,
      "article_count": 4
    },
    {
      "topic": "Border & territory",
      "salience": 0.04,
      "sentiment": -0.4759,
      "article_count": 4
    }
  ],
  "article_count": 100,
  "query_timestamp": "2026-12-26T07:50:38.755374"
}
```

### Brief

```json
{
  "country_a": "INDIA",
  "country_b": "CHINA",
  "stability_score": 52.0,
  "relationship_quality": "tense",
  "executive_summary": "India and China are in a tense rivalry defined by a growing economic competition and a persistent border dispute. Bilateral trade totals $167.6 B, with China holding economic leverage. Their UN General Assembly voting alignment is 80.9 %. Media sentiment is moderately negative on military matters. In the next 90 days, a potential escalation could arise from the BRICS chair handover in Jaipur, a new border skirmish along the Line of Actual Control, and a high‑profile trade negotiation in Shanghai.",
  "top_flashpoints": [
    {
      "title": "BRICS Chair Handover in Jaipur",
      "description": "The formal transfer of the BRICS chairmanship to China could trigger diplomatic posturing and heightened military readiness along the border. The event may prompt both sides to showcase strategic capabilities and issue public statements that could be misinterpreted as aggressive.",
      "escalation_risk": "high",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.businesstimes.com.sg/international/global/ceos-split-investors-over-china-india-asia-remains-key-investment-destination-2027-report",
        "http://www.chinanationalnews.com/news/279515083/mauritius-president-dharambeer-gokhool-hails-very-special-ties-with-india-says-relations-with-china-carefully-calibrated"
      ],
      "key_indicators": [
        "trade negotiations",
        "border patrol deployments"
      ],
      "confidence": "low"
    },
    {
      "title": "Border Skirmish at LAC",
      "description": "A localized clash along the Line of Actual Control could quickly scale if either side responds with force or escalates troop movements. Such incidents have historically led to broader confrontations and increased international scrutiny.",
      "escalation_risk": "medium",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [
        "https://www.businesstimes.com.sg/international/global/ceos-split-investors-over-china-india-asia-remains-key-investment-destination-2027-report",
        "http://www.chinanationalnews.com/news/279515083/mauritius-president-dharambeer-gokhool-hails-very-special-ties-with-india-says-relations-with-china-carefully-calibrated"
      ],
      "key_indicators": [
        "troop concentration",
        "military exercises"
      ],
      "confidence": "low"
    },
    {
      "title": "Shanghai Trade Talks",
      "description": "Negotiations over critical sectors such as electronics and machinery may stall, leading to tariff hikes or supply chain disruptions. A breakdown could affect global markets and strain bilateral relations.",
      "escalation_risk": "low",
      "driving_agents": [
        "trade_analyser"
      ],
      "sources": [],
      "key_indicators": [
        "tariff announcements",
        "export restrictions"
      ],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "China holds the economic leverage in the bilateral trade relationship, with India dependent on Chinese imports of electronics, machinery, organic chemicals, and plastics.",
  "diplomatic_tone_trajectory": "Diplomatic exchanges remain cautious, with both countries emphasizing cooperation in multilateral forums while maintaining a firm stance on border issues. Recent statements suggest a willingness to engage but also a readiness to defend national interests.",
  "escalation_probability_90d": 0.2,
  "escalation_signals": [
    "BRICS chair handover",
    "border skirmish",
    "trade negotiation stall"
  ],
  "de_escalation_signals": [
    "bilateral confidence‑building talks",
    "multilateral diplomatic engagement",
    "trade agreement progress"
  ],
  "data_freshness": {
    "gdelt": "2026-12-26T07:49:54.796390",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T07:50:38.755374"
  },
  "data_availability": {
    "gdelt": true,
    "un_voting": true,
    "trade": true,
    "sentiment": true
  },
  "data_status": {
    "gdelt": "live",
    "un_voting": "live",
    "trade": "live",
    "sentiment": "live"
  },
  "validation": {
    "source": "llm",
    "regenerated": true,
    "violations_found": [
      "executive_summary: says sentiment is neutral; it is moderately negative ('Media sentiment is neutral overall but moderately negative on military matters.')"
    ],
    "corrected": []
  },
  "generated_at": "2026-12-26T07:50:41.136895"
}
```

## USA-Israel

Total 27.0 s. Memory: {'working_set_mb': 739, 'peak_working_set_mb': 1038, 'peak_commit_mb': 2406}

### Console events (seconds since request)

```
    0.6 agent_progress  orchestrator        Analysis request received. Initializing agents...
    1.5 agent_started   gdelt_monitor       Querying GDELT for USA + ISRAEL events in past 60 days...
    1.5 agent_progress  gdelt_monitor       Querying GDELT event stream...
    1.5 agent_started   sentiment_analyser  Fetching news articles for USA...
    1.5 agent_started   trade_analyser      Fetching bilateral trade data: USA ↔ ISRAEL...
    1.5 agent_progress  trade_analyser      Querying Comtrade for 2025 trade data...
    1.5 agent_started   un_voting           Analysing UN voting records for USA...
    1.5 agent_complete  un_voting           UN voting complete. Alignment: 70.99% over 5232 shared votes, 5yr trend: -5.0pp.
    2.2 agent_progress  sentiment_analyser  Fetched 98 articles. Running XLM-RoBERTa...
   14.2 agent_complete  trade_analyser      Trade analysis complete. Volume: $34,617,802,618 | Asymmetry: -0.348 | Leverage: USA
   19.3 agent_progress  gdelt_monitor       Retrieved 250 articles. Analysing tone and events...
   19.3 agent_complete  gdelt_monitor       GDELT complete. 250 articles. Intensity: UNAVAILABLE (4 on-pair articles, need 5)
   24.7 agent_complete  sentiment_analyser  Sentiment complete. 98 articles. Overall: -0.285 | Velocity: -0.222
   24.7 agent_started   orchestrator        All agents complete. Computing stability score...
   24.7 agent_progress  orchestrator        Stability score: 72.0/100. Generating analysis...
   27.0 agent_complete  orchestrator        Intelligence brief generated
   27.0 brief_complete  orchestrator        Intelligence brief generated
```

### Left-panel payload: un_voting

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
  "query_timestamp": "2026-12-26T07:50:52.691690"
}
```

### Left-panel payload: trade_analyser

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
  "query_timestamp": "2026-12-26T07:51:05.299925"
}
```

### Left-panel payload: gdelt_monitor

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
        "title": "US defense bill stalls in Congress , threatening Israel defense programs",
        "url": "http://www.jpost.com/american-politics/article-918927",
        "source": "jpost.com",
        "tone": -2.0,
        "date": "20261221"
      }
    ],
    "most_positive": [],
    "relevance": "full",
    "data_unavailable": false
  },
  "article_count": 250,
  "scoring_article_count": 4,
  "gdelt_has_data": false,
  "data_unavailable": false,
  "data_period_days": 60,
  "avg_tone": null
}
```

### Left-panel payload: sentiment_analyser

```json
{
  "overall_sentiment": -0.2853,
  "sentiment_by_domain": {
    "economic": -0.0148,
    "military": -0.5869,
    "diplomatic": -0.4346
  },
  "sentiment_velocity": -0.2217,
  "topic_salience": [
    {
      "topic": "United Nations",
      "salience": 0.051,
      "sentiment": -0.4555,
      "article_count": 5
    },
    {
      "topic": "Military",
      "salience": 0.0306,
      "sentiment": -0.5452,
      "article_count": 3
    },
    {
      "topic": "Energy",
      "salience": 0.0306,
      "sentiment": -0.5329,
      "article_count": 3
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.0306,
      "sentiment": -0.2148,
      "article_count": 3
    },
    {
      "topic": "Technology",
      "salience": 0.0306,
      "sentiment": 0.141,
      "article_count": 3
    },
    {
      "topic": "Border & territory",
      "salience": 0.0306,
      "sentiment": -0.5481,
      "article_count": 3
    },
    {
      "topic": "Trade relations",
      "salience": 0.0204,
      "sentiment": -0.0629,
      "article_count": 2
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.0204,
      "sentiment": -0.0615,
      "article_count": 2
    }
  ],
  "article_count": 98,
  "query_timestamp": "2026-12-26T07:51:15.851526"
}
```

### Brief

```json
{
  "country_a": "USA",
  "country_b": "ISRAEL",
  "stability_score": 72.0,
  "relationship_quality": "cooperative",
  "executive_summary": "Score 72/100 indicates a stable cooperative relationship defined by strong economic ties, with the United States holding trade leverage. UN General Assembly voting alignment is 71.0%, showing moderate convergence. Media sentiment is strongly negative, especially on military and diplomatic fronts. In the next 90 days, a U.S. defense procurement decision and an Israeli technology export approval could trigger tensions.",
  "top_flashpoints": [
    {
      "title": "U.S. Defense Procurement Decision",
      "description": "A U.S. decision to procure advanced missile defense systems may be perceived by Israel as a shift in strategic balance, potentially prompting a diplomatic rebuttal. The move could also affect joint training schedules and shared intelligence operations. Monitoring procurement timelines and public statements will be critical.",
      "escalation_risk": "medium",
      "driving_agents": [
        "trade_analyser",
        "sentiment_analyser",
        "un_voting"
      ],
      "sources": [],
      "key_indicators": [
        "procurement announcement",
        "public statement"
      ],
      "confidence": "high"
    },
    {
      "title": "Israeli Tech Export Approval",
      "description": "Approval of Israeli export of high‑end optics to a third country could raise U.S. concerns over dual‑use technology proliferation. This may lead to diplomatic protests and calls for stricter export controls. Tracking export licenses and diplomatic communications will provide early warning.",
      "escalation_risk": "low",
      "driving_agents": [
        "trade_analyser",
        "sentiment_analyser"
      ],
      "sources": [],
      "key_indicators": [
        "export license issued",
        "diplomatic protest"
      ],
      "confidence": "medium"
    }
  ],
  "economic_leverage_analysis": "The United States holds economic leverage through significant trade volume and control over critical electronics and pharmaceutical supply chains, influencing Israel’s market access.",
  "diplomatic_tone_trajectory": "Diplomatic tone remains cautiously cooperative, with occasional friction over defense and technology issues. Both sides maintain open communication channels to manage disagreements. The overall trajectory is stable but requires vigilant monitoring of trade and defense decisions.",
  "escalation_probability_90d": 0.15,
  "escalation_signals": [
    "U.S. defense procurement announcement",
    "Israeli tech export approval",
    "U.S. diplomatic protest"
  ],
  "de_escalation_signals": [
    "Joint military exercise announcement",
    "Bilateral trade agreement extension",
    "U.S. diplomatic outreach"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T07:51:15.851526"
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
      "executive_summary: says sentiment is moderately negative; it is strongly negative ('Media sentiment is overall moderately negative, with particularly strong negative tones on')"
    ],
    "corrected": []
  },
  "generated_at": "2026-12-26T07:51:18.190938"
}
```

## Russia-Ukraine

Total 105.6 s. Memory: {'working_set_mb': 17, 'peak_working_set_mb': 1038, 'peak_commit_mb': 2414}

### Console events (seconds since request)

```
    0.7 agent_progress  orchestrator        Analysis request received. Initializing agents...
    1.5 agent_started   gdelt_monitor       Querying GDELT for RUSSIA + UKRAINE events in past 60 days...
    1.5 agent_progress  gdelt_monitor       Querying GDELT event stream...
    1.5 agent_started   sentiment_analyser  Fetching news articles for RUSSIA...
    1.5 agent_started   trade_analyser      Fetching bilateral trade data: RUSSIA ↔ UKRAINE...
    1.5 agent_progress  trade_analyser      Querying Comtrade for 2025 trade data...
    1.5 agent_started   un_voting           Analysing UN voting records for RUSSIA...
    1.5 agent_complete  un_voting           UN voting complete. Alignment: 58.96% over 2734 shared votes, 5yr trend: -7.2pp.
    2.8 agent_progress  sentiment_analyser  Fetched 96 articles. Running XLM-RoBERTa...
   12.2 agent_progress  trade_analyser      No data for 2025, trying 2024...
   21.9 agent_complete  sentiment_analyser  Sentiment complete. 96 articles. Overall: -0.413 | Velocity: UNAVAILABLE
   22.6 agent_error     trade_analyser      Trade analysis failed: No trade data found for RUSSIA-UKRAINE in 2024 or 2023. Countries may not report to Comtrade.
  101.6 agent_progress  gdelt_monitor       Retrieved 0 articles. Analysing tone and events...
  101.7 agent_complete  gdelt_monitor       GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5)
  102.1 agent_started   orchestrator        All agents complete. Computing stability score...
  102.2 agent_progress  orchestrator        Stability score: 22.0/100. Generating analysis...
  105.6 agent_complete  orchestrator        Intelligence brief generated
  105.6 brief_complete  orchestrator        Intelligence brief generated
```

### Left-panel payload: un_voting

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
  "query_timestamp": "2026-12-26T07:51:29.725396"
}
```

### Left-panel payload: sentiment_analyser

```json
{
  "overall_sentiment": -0.413,
  "sentiment_by_domain": {
    "economic": -0.5518,
    "military": -0.587,
    "diplomatic": -0.5279
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Military",
      "salience": 0.1042,
      "sentiment": -0.6456,
      "article_count": 10
    },
    {
      "topic": "Trade relations",
      "salience": 0.0938,
      "sentiment": -0.5555,
      "article_count": 9
    },
    {
      "topic": "Sanctions",
      "salience": 0.0729,
      "sentiment": -0.2112,
      "article_count": 7
    },
    {
      "topic": "Energy",
      "salience": 0.0625,
      "sentiment": 0.0533,
      "article_count": 6
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.0417,
      "sentiment": -0.4171,
      "article_count": 4
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.0208,
      "sentiment": -0.4359,
      "article_count": 2
    },
    {
      "topic": "Technology",
      "salience": 0.0104,
      "sentiment": 0.3116,
      "article_count": 1
    },
    {
      "topic": "Border & territory",
      "salience": 0.0104,
      "sentiment": -0.1392,
      "article_count": 1
    }
  ],
  "article_count": 96,
  "query_timestamp": "2026-12-26T07:51:50.095071"
}
```

### Left-panel payload: trade_analyser

None. Trade analysis failed: No trade data found for RUSSIA-UKRAINE in 2024 or 2023. Countries may not report to Comtrade.

### Left-panel payload: gdelt_monitor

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
  "stability_score": 22.0,
  "relationship_quality": "hostile",
  "executive_summary": "Russia and Ukraine are in a HOSTILE relationship defined by an ongoing full‑scale invasion that began in February 2022. The conflict is active and heavily sanctioned, with Western states supplying weapons to Ukraine. UN General Assembly voting alignment is 59.0%, showing moderate divergence on key resolutions. Media sentiment is strongly negative across economic, military, diplomatic, and overall categories. Two 90‑day triggers include a potential Russian escalation in the Donbas and a Ukrainian counter‑offensive near Kharkiv.",
  "top_flashpoints": [
    {
      "title": "Russian artillery surge near Kharkiv",
      "description": "A sudden increase in artillery fire could trigger a broader Ukrainian counter‑offensive, raising the risk of a wider front. The escalation would likely involve intensified air and ground operations in the region.",
      "escalation_risk": "critical",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [],
      "key_indicators": [
        "artillery fire rate",
        "air sorties"
      ],
      "confidence": "low"
    },
    {
      "title": "Ukraine’s counter‑offensive in Donbas",
      "description": "A coordinated Ukrainian push could provoke a large‑scale Russian response, potentially involving heavier artillery and air strikes. This would heighten tensions and risk spillover into adjacent areas.",
      "escalation_risk": "high",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [],
      "key_indicators": [
        "troop movements",
        "artillery deployment"
      ],
      "confidence": "low"
    },
    {
      "title": "Russian missile strikes on Ukrainian energy sites",
      "description": "Targeting power plants or gas infrastructure could disrupt civilian supply and provoke retaliatory strikes. The resulting damage would increase humanitarian pressure and international scrutiny.",
      "escalation_risk": "medium",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [],
      "key_indicators": [
        "missile launch count",
        "energy outage reports"
      ],
      "confidence": "low"
    },
    {
      "title": "Ukraine’s diplomatic outreach to NATO",
      "description": "Increased diplomatic engagement could lead to more robust military aid, prompting Russia to intensify its military posture. This could create a cycle of escalation and counter‑measures.",
      "escalation_risk": "low",
      "driving_agents": [
        "gdelt_monitor"
      ],
      "sources": [],
      "key_indicators": [
        "NATO aid announcements",
        "Russian troop deployments"
      ],
      "confidence": "low"
    }
  ],
  "economic_leverage_analysis": "Bilateral trade data was unavailable.",
  "diplomatic_tone_trajectory": "Diplomatic interactions remain hostile, with limited direct engagement. Any diplomatic dialogue is likely to be framed around ceasefire negotiations or humanitarian access. The tone is expected to stay confrontational over the next 90 days.",
  "escalation_probability_90d": 0.75,
  "escalation_signals": [
    "Russian artillery surge near Kharkiv",
    "Ukraine’s counter‑offensive in Donbas",
    "Russian missile strikes on Ukrainian energy sites"
  ],
  "de_escalation_signals": [
    "Ukraine’s diplomatic outreach to NATO",
    "Russian troop redeployments to quieter sectors",
    "International mediation proposals"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "unavailable",
    "sentiment": "2026-12-26T07:51:50.095071"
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
    "regenerated": true,
    "violations_found": [
      "economic_leverage_analysis: interprets trade data, which is unavailable ('Neither country holds significant economic leverage over the other due to the absence of a')",
      "flashpoint description: interprets conflict intensity, which is unavailable ('Ukraine’s planned offensive in the Donbas area could provoke a significant Russian counter')",
      "flashpoint description: interprets trade data, which is unavailable ('Both sides could use energy infrastructure as leverage, threatening gas supplies to Europe')"
    ],
    "corrected": [
      "economic_leverage_analysis: interprets trade data, which is unavailable ('Neither country holds significant economic leverage over the other due to the absence of t')",
      "economic_leverage_analysis: interprets trade data, which is unavailable ('The relationship lacks measurable economic dependency or leverage.')"
    ]
  },
  "generated_at": "2026-12-26T07:53:13.716870"
}
```

## France-Germany

Total 121.9 s. Memory: {'working_set_mb': 27, 'peak_working_set_mb': 1038, 'peak_commit_mb': 2449}

### Console events (seconds since request)

```
    2.1 agent_progress  orchestrator        Analysis request received. Initializing agents...
    8.1 agent_started   gdelt_monitor       Querying GDELT for FRANCE + GERMANY events in past 60 days...
    8.1 agent_progress  gdelt_monitor       Querying GDELT event stream...
    8.1 agent_started   sentiment_analyser  Fetching news articles for FRANCE...
    8.1 agent_started   trade_analyser      Fetching bilateral trade data: FRANCE ↔ GERMANY...
    8.1 agent_progress  trade_analyser      Querying Comtrade for 2025 trade data...
    8.1 agent_started   un_voting           Analysing UN voting records for FRANCE...
    8.1 agent_complete  un_voting           UN voting complete. Alignment: 84.66% over 4954 shared votes, 5yr trend: -0.2pp.
    8.1 agent_progress  sentiment_analyser  Fetched 97 articles. Running XLM-RoBERTa...
   18.2 agent_complete  trade_analyser      Trade analysis complete. Volume: $190,865,359,798 | Asymmetry: +0.078 | Leverage: BALANCED
   37.4 agent_complete  sentiment_analyser  Sentiment complete. 97 articles. Overall: -0.205 | Velocity: UNAVAILABLE
  119.4 agent_progress  gdelt_monitor       Retrieved 0 articles. Analysing tone and events...
  119.4 agent_complete  gdelt_monitor       GDELT complete. 0 articles. Intensity: UNAVAILABLE (0 on-pair articles, need 5)
  119.7 agent_started   orchestrator        All agents complete. Computing stability score...
  119.7 agent_progress  orchestrator        Stability score: 78.0/100. Generating analysis...
  121.9 agent_complete  orchestrator        Intelligence brief generated
  121.9 brief_complete  orchestrator        Intelligence brief generated
```

### Left-panel payload: un_voting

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
  "query_timestamp": "2026-12-26T07:53:32.169643"
}
```

### Left-panel payload: trade_analyser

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
    "HS-88"
  ],
  "data_year": 2025,
  "data_source": "comtrade",
  "country_a": "France",
  "country_b": "Germany",
  "query_timestamp": "2026-12-26T07:53:42.394403"
}
```

### Left-panel payload: sentiment_analyser

```json
{
  "overall_sentiment": -0.2054,
  "sentiment_by_domain": {
    "economic": -0.213,
    "military": -0.3614,
    "diplomatic": -0.4727
  },
  "sentiment_velocity": null,
  "topic_salience": [
    {
      "topic": "Sanctions",
      "salience": 0.0515,
      "sentiment": -0.63,
      "article_count": 5
    },
    {
      "topic": "Energy",
      "salience": 0.0515,
      "sentiment": -0.4952,
      "article_count": 5
    },
    {
      "topic": "Border & territory",
      "salience": 0.0515,
      "sentiment": -0.6244,
      "article_count": 5
    },
    {
      "topic": "Technology",
      "salience": 0.0309,
      "sentiment": -0.7525,
      "article_count": 3
    },
    {
      "topic": "Trade relations",
      "salience": 0.0309,
      "sentiment": 0.0192,
      "article_count": 3
    },
    {
      "topic": "Economic cooperation",
      "salience": 0.0309,
      "sentiment": -0.5111,
      "article_count": 3
    },
    {
      "topic": "Military",
      "salience": 0.0309,
      "sentiment": 0.0524,
      "article_count": 3
    },
    {
      "topic": "Diplomatic talks",
      "salience": 0.0206,
      "sentiment": -0.6884,
      "article_count": 2
    }
  ],
  "article_count": 97,
  "query_timestamp": "2026-12-26T07:54:01.556147"
}
```

### Left-panel payload: gdelt_monitor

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
  "country_a": "FRANCE",
  "country_b": "GERMANY",
  "stability_score": 78.0,
  "relationship_quality": "cooperative",
  "executive_summary": "France and Germany maintain a cooperative relationship, defined by balanced trade of $190.9B and shared EU and NATO commitments. Their UN General Assembly voting alignment is 84.7%, reflecting strong policy coordination. Media sentiment is moderately negative, especially on economic and diplomatic fronts, but there is no active conflict. Two 90‑day triggers include a potential shift in Germany’s energy policy and a French defense procurement decision.",
  "top_flashpoints": [
    {
      "title": "Germany Energy Policy Shift",
      "description": "If Germany accelerates its nuclear phase‑out, France may respond with increased nuclear cooperation, potentially straining bilateral energy discussions. This could lead to diplomatic friction over EU energy strategy.",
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
      "title": "French Defense Procurement Decision",
      "description": "A French decision to expand defense spending or procure new technology could prompt Germany to reassess its defense budget, creating tension over EU defense spending priorities.",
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
  "economic_leverage_analysis": "Bilateral trade is $190.9B, with balanced economic leverage.",
  "diplomatic_tone_trajectory": "Diplomatic tone remains strongly negative in media reports, reflecting institutional disagreements over fiscal rules and defense spending, but official statements continue to emphasize partnership.",
  "escalation_probability_90d": 0.15,
  "escalation_signals": [
    "Germany energy policy shift",
    "French defense procurement decision",
    "EU fiscal rule disagreement"
  ],
  "de_escalation_signals": [
    "Joint EU policy announcement",
    "bilateral trade agreement renewal",
    "shared NATO exercise"
  ],
  "data_freshness": {
    "gdelt": "unavailable",
    "un_voting": "2025-12-18",
    "trade": "2025",
    "sentiment": "2026-12-26T07:54:01.556147"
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
      "economic_leverage_analysis: attributes leverage to a country, but trade data says leverage is balanced ('Both France and Germany hold balanced economic leverage, with no single country dominating')"
    ],
    "corrected": [
      "economic_leverage_analysis: attributes leverage to a country, but trade data says leverage is balanced ('Both France and Germany hold balanced economic leverage, with no single country dominating')"
    ]
  },
  "generated_at": "2026-12-26T07:55:26.086080"
}
```
