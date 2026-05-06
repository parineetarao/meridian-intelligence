"""
Groq client for structured intelligence brief generation.
Uses Llama 3.3 70B — free tier, no credit card required.
Produces identical output structure to the GPT-4o version.
"""

import os
import sys
import json
import re
import asyncio
import httpx
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from groq import AsyncGroq
from dotenv import load_dotenv
load_dotenv()

try:
    client = AsyncGroq(
        api_key=os.getenv("GROQ_API_KEY", ""),
        http_client=httpx.AsyncClient(timeout=30.0)
    )
except TypeError:
    client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY", ""))


# Define known relationship contexts
KNOWN_CONTEXTS = {
    frozenset(['north korea', 'usa']):
        "KNOWN CONTEXT: North Korea and USA have no diplomatic "
        "relations. North Korea has an active nuclear weapons "
        "programme with multiple ICBM tests. Maximum US sanctions "
        "in place. Korean War never formally ended. This is one "
        "of the most hostile bilateral relationships globally.",

    frozenset(['russia', 'ukraine']):
        "KNOWN CONTEXT: Russia launched full-scale invasion of "
        "Ukraine in February 2022. Active war ongoing. Thousands "
        "of casualties. Western sanctions on Russia. NATO supplying "
        "weapons to Ukraine. This is an active armed conflict.",

    frozenset(['israel', 'iran']):
        "KNOWN CONTEXT: Israel and Iran have no "
        "diplomatic relations. Iran's Supreme Leader "
        "publicly calls for elimination of Israel. Iran "
        "provides weapons to Hamas, Hezbollah, and "
        "Palestinian Islamic Jihad as proxy forces. In "
        "April 2024, Iran launched direct missile and "
        "drone attack on Israeli territory for the first "
        "time — Israel retaliated with strikes on Isfahan. "
        "Israel has conducted multiple strikes on Iranian "
        "assets in Syria and Lebanon. Nuclear programme: "
        "Iran enriching uranium to 60%, Israel has "
        "threatened military strikes on Natanz and Fordow. "
        "Sentiment -0.5071 must be described as "
        "'very strongly negative' — not mildly negative.",
    frozenset(['brazil', 'argentina']):
        "KNOWN CONTEXT: Brazil and Argentina are the "
        "two largest economies in South America and "
        "founding members of Mercosur (1991). Their "
        "relationship is characterised by deep economic "
        "integration, significant bilateral trade (~$20B), "
        "and shared regional governance. Political "
        "differences exist — Brazil under Lula is "
        "centre-left, Argentina under Milei is far-right "
        "libertarian — creating friction over Mercosur-EU "
        "trade deal and regional economic policy. NO "
        "military rivalry. NO border disputes. NO active "
        "conflict. Relationship framing: cooperative "
        "economic partners with current political "
        "divergence. Do NOT frame as rivals.",
    frozenset(['france', 'germany']):
        "KNOWN CONTEXT: France and Germany are the "
        "founding axis of the European Union and NATO "
        "allies since 1955. Their bilateral relationship "
        "is the most economically integrated in Europe "
        "with ~$180B annual trade. The Aachen Treaty "
        "(2019) deepened cooperation on defence, foreign "
        "policy, and culture. Current friction points: "
        "disagreements on EU fiscal rules, energy policy "
        "(France pro-nuclear, Germany post-nuclear), and "
        "defence spending priorities. NO border disputes. "
        "NO military tension. Sentiment may be mildly "
        "negative due to EU policy discourse in news — "
        "this is institutional disagreement not conflict. "
        "Escalation probability must be below 0.05.",
    frozenset(['south korea', 'north korea']):
        "KNOWN CONTEXT: Korea has been technically at "
        "war since 1950 — the Korean War ended with an "
        "armistice not a peace treaty. North Korea "
        "regularly conducts ICBM and SLBM tests. The "
        "DMZ is one of the most heavily militarised "
        "borders globally. North Korea demolished the "
        "inter-Korean liaison office in 2020. Kim Jong-un "
        "declared South Korea a 'principal enemy state' "
        "in 2023. Zero trade under UNSC Chapter VII "
        "mandatory sanctions (Resolution 1718 onwards). "
        "UN voting alignment 44% reflects developing-world "
        "bloc positioning on procedural votes, not "
        "bilateral relations. Escalation probability "
        "must be above 0.60.",
    frozenset(['usa', 'cuba']):
        "KNOWN CONTEXT: The US embargo on Cuba has been "
        "in place since 1962 under the Helms-Burton Act "
        "framework. Cuba is designated a State Sponsor of "
        "Terrorism by the USA. Limited trade exists under "
        "agricultural exemptions (~$800M). Obama-era "
        "normalisation was reversed by Trump. Biden made "
        "partial concessions on remittances. Cuba's UN "
        "voting alignment with USA is very low (~14%) "
        "reflecting Cold War-era alignment with G77 and "
        "Russia. Trade volume is approximately $800 million "
        "not $800 billion — always write '$800M' or "
        "'$0.8B', never confuse millions with billions.",

    frozenset(['india', 'pakistan']):
        "KNOWN CONTEXT: Nuclear-armed rivals. Three major wars "
        "fought. Ongoing Kashmir territorial dispute. Regular "
        "ceasefire violations at Line of Control. State-sponsored "
        "terrorism allegations. No normalised trade.",

    frozenset(['india', 'china']):
        "KNOWN CONTEXT: Ongoing border dispute at LAC. 2020 Galwan "
        "Valley clash killed soldiers on both sides. Military "
        "standoff ongoing at multiple points. Economic rivalry "
        "growing. Both nuclear-armed.",

    frozenset(['usa', 'iran']):
        "KNOWN CONTEXT: No diplomatic relations since 1979. "
        "Maximum sanctions. Iran nuclear programme under scrutiny. "
        "US killed Iranian General Soleimani in 2020. Proxy "
        "conflicts across Middle East. Highly adversarial.",

    frozenset(['north korea', 'south korea']):
        "KNOWN CONTEXT: Technically still at war (1950-present). "
        "North Korea conducts regular missile tests toward Japan Sea. "
        "No civilian contact. DMZ is one of most militarised borders. "
        "North Korea demolished inter-Korean liaison office in 2020.",

    frozenset(['china', 'taiwan']):
        "KNOWN CONTEXT: China claims Taiwan as its territory. "
        "Regular PLA military exercises around Taiwan. USA sells "
        "weapons to Taiwan. Risk of military conflict assessed as "
        "significant by multiple intelligence agencies.",

    frozenset(['saudi arabia', 'iran']):
        "KNOWN CONTEXT: Regional rivals for Middle East dominance. "
        "Proxy wars in Yemen, Syria, Lebanon. Saudi Arabia executed "
        "Shia cleric Nimr al-Nimr in 2016 causing diplomatic rupture. "
        "Relations partially restored via China in 2023.",

    frozenset(['france', 'germany']):
        "KNOWN CONTEXT: Closest allies in European Union. "
        "Franco-German axis is foundation of EU. No conflicts. "
        "Strong economic integration. NATO partners.",

    frozenset(['usa', 'canada']):
        "KNOWN CONTEXT: Closest allies. Largest bilateral trade "
        "relationship in world. NATO partners. Shared defence "
        "via NORAD. No significant disputes.",

    frozenset(['cuba', 'usa']):
        "KNOWN CONTEXT: US embargo since 1962. No diplomatic "
        "relations for most of Cold War. Obama-era normalisation "
        "partially reversed by Trump. Cuba designated state sponsor "
        "of terrorism by USA.",

    frozenset(['greece', 'turkey']):
        "KNOWN CONTEXT: NATO allies but historical rivals. "
        "Aegean Sea territorial disputes. Cyprus divided since "
        "1974 Turkish invasion. Regular aerial incidents. "
        "Competing claims in Eastern Mediterranean.",
    frozenset(['russia', 'china']):
        "KNOWN CONTEXT: Russia-China bilateral trade \
        exceeded $240B in 2024, the highest in history. \
        China is Russia's largest trading partner. \
        Russia supplies energy; China supplies \
        electronics, machinery, and dual-use goods. \
        Strategic partnership deepened after 2022 \
        Western sanctions on Russia. Xi and Putin \
        declared 'no limits' partnership in Feb 2022. \
        Historical tensions exist over Russian Far East \
        and Central Asia influence but are currently \
        managed. NOT hostile. Classification should be \
        TENSE-to-COOPERATIVE depending on data. \
        NEVER say zero trade — trade is $240B.",

    frozenset(['usa', 'saudi arabia']):
        "KNOWN CONTEXT: USA-Saudi Arabia relationship \
        is defined by the oil-for-security framework \
        since 1945 (Quincy Pact). USA is Saudi Arabia's \
        primary security guarantor and arms supplier \
        ($100B+ in arms sales). Saudi Arabia is a key \
        oil supplier and OPEC swing producer. Current \
        friction: Jamal Khashoggi murder straining \
        Congressional relations, Saudi-Russia OPEC+ \
        coordination sometimes against US interests, \
        Saudi normalisation talks with Israel. \
        Classification: COOPERATIVE 65-70. \
        UN alignment 18% reflects Saudi bloc voting \
        on human rights — does NOT define relationship. \
        Leverage is BALANCED — USA provides security, \
        Saudi provides oil price stability.",

    frozenset(['nigeria', 'south africa']):
        "KNOWN CONTEXT: Nigeria and South Africa are \
        the two largest economies in Africa. Both are \
        African Union members and G20/G77 partners. \
        Bilateral trade ~$4.5B. Tensions exist over \
        xenophobic attacks on Nigerian migrants in \
        South Africa (2019, 2023 incidents). Economic \
        rivalry for African continental leadership. \
        NO military conflict. NO sanctions. \
        Boko Haram is a Nigerian domestic issue, \
        NOT a bilateral trigger with South Africa. \
        Do NOT cite Boko Haram as a bilateral trigger. \
        90-day triggers must involve both countries \
        specifically.",

    frozenset(['iran', 'russia']):
        "KNOWN CONTEXT: Iran-Russia relationship \
        deepened significantly after 2022. Iran \
        supplied Shahed-136 drones used by Russia \
        in Ukraine. Russia and Iran share anti-Western \
        alignment. Russia has invested in Iran's \
        nuclear programme (Bushehr plant). Trade \
        growing but limited by sanctions on both. \
        NOT hostile to each other — strategic partners. \
        Classification: TENSE-to-COOPERATIVE 58-65.",
}


async def generate_intelligence_brief(
    country_a: str,
    country_b: str | None,
    stability_score: float,
    gdelt_summary: dict,
    un_voting_summary: dict,
    trade_summary: dict,
    sentiment_summary: dict,
    data_availability: dict,
) -> dict:
    """
    Calls Llama 3.3 70B via Groq with all four agent outputs as context.
    """
    prompt = ""
    # --- INPUT TRUNCATION & SUMMARIZATION ---
    # Limit top events, sectors, divergences, topics
    gdelt_summary = dict(gdelt_summary)
    un_voting_summary = dict(un_voting_summary)
    trade_summary = dict(trade_summary)
    sentiment_summary = dict(sentiment_summary)

    if "top_events" in gdelt_summary:
        if len(gdelt_summary["top_events"]) > 5:
            print("[LLM] Truncating GDELT top_events to 5 (was", len(gdelt_summary["top_events"]), ")")
            gdelt_summary["top_events"] = gdelt_summary["top_events"][:5]
    if "critical_sectors" in trade_summary:
        if len(trade_summary["critical_sectors"]) > 4:
            print("[LLM] Truncating trade critical_sectors to 4 (was", len(trade_summary["critical_sectors"]), ")")
            trade_summary["critical_sectors"] = trade_summary["critical_sectors"][:4]
    if "notable_divergences" in un_voting_summary:
        if len(un_voting_summary["notable_divergences"]) > 4:
            print("[LLM] Truncating UN notable_divergences to 4 (was", len(un_voting_summary["notable_divergences"]), ")")
            un_voting_summary["notable_divergences"] = un_voting_summary["notable_divergences"][:4]
    if "topic_salience" in sentiment_summary:
        if len(sentiment_summary["topic_salience"]) > 5:
            print("[LLM] Truncating sentiment topic_salience to 5 (was", len(sentiment_summary["topic_salience"]), ")")
            sentiment_summary["topic_salience"] = sentiment_summary["topic_salience"][:5]

    if not os.getenv("GROQ_API_KEY", "").strip():
        raise RuntimeError("GROQ_API_KEY is not configured")

    # In generate_intelligence_brief function, add context lookup
    pair_key = frozenset([country_a.lower(),
                          (country_b or '').lower()])
    known_context = KNOWN_CONTEXTS.get(pair_key, '')

    if known_context:
        geopolitical_context_block = f"\nGEOPOLITICAL CONTEXT:\n{known_context}\n"
    else:
        geopolitical_context_block = "\nGEOPOLITICAL CONTEXT: Use your training knowledge about this country pair to inform the analysis.\n"

    # --- PROMPT CONSTRUCTION ---
    context = f"""
GEOPOLITICAL INTELLIGENCE BRIEF REQUEST
========================================
Countries: {country_a}{f' and {country_b}' if country_b else ''}
Composite Stability Score: {stability_score}/100
(100 = perfectly stable, 0 = active conflict)

DATA AVAILABILITY:
{chr(10).join(f'  - {k}: {"available" if v else "UNAVAILABLE"}' for k, v in data_availability.items())}
{geopolitical_context_block}

AGENT 1 — GDELT CONFLICT MONITOR (weight 0.35 in formula):
    Event Intensity Score: {gdelt_summary.get('event_intensity_score', 'N/A')}/100
    Trend Direction: {gdelt_summary.get('trend_direction', 'N/A')}
    CAMEO Distribution: {gdelt_summary.get('cameo_distribution', {})}
    Top Events:
{chr(10).join(f"    - [{ev.get('goldstein_scale', 0):+.1f}] {ev.get('event_description', '')[:120]}" for ev in gdelt_summary.get('top_events', [])[:2])}

    # GDELT data quality note (CHANGE 4)
    if not gdelt_summary or gdelt_summary.get('event_intensity_score', 0) == 0:
        context += "\nGDELT NOTE: Conflict monitoring data unavailable "
        context += "due to API rate limiting. Do NOT invent conflict "
        context += "events. Acknowledge the data gap explicitly in the "
        context += "executive summary if citing conflict signals.\n"

AGENT 2 — UN VOTING ALIGNMENT (weight 0.25 in formula):
    Alignment Score: {un_voting_summary.get('alignment_score', 'N/A')}%
    5-Year Trend: {un_voting_summary.get('alignment_trend', 'N/A')} percentage points
    Topic Breakdown: {un_voting_summary.get('topic_breakdown', {})}
    Notable Divergences:
{chr(10).join(f"    - {d}" for d in un_voting_summary.get('notable_divergences', [])[:3])}

AGENT 3 — ECONOMIC DEPENDENCY (weight 0.25 in formula):
    Trade Volume: ${trade_summary.get('trade_volume_usd', 0):,.0f} USD
    Trade Balance: ${trade_summary.get('trade_balance_usd', 0):,.0f} USD
    Dependency Asymmetry Score: {trade_summary.get('dependency_asymmetry_score', 'N/A')}
    Leverage Holder: {trade_summary.get('leverage_holder', 'N/A')}
    Critical Sectors: {trade_summary.get('critical_sectors', [])}

AGENT 4 — DIPLOMATIC SENTIMENT (weight 0.15 in formula):
    Overall Sentiment: {sentiment_summary.get('overall_sentiment', 'N/A')} (-1 to +1)
    Sentiment by Domain: {sentiment_summary.get('sentiment_by_domain', {})}
    Sentiment Velocity (7d vs prior 23d): {sentiment_summary.get('sentiment_velocity', 'N/A')}
    Top Topics: {[t.get('topic') for t in sentiment_summary.get('topic_salience', [])[:5]]}
"""

    prompt = f"""
Produce an intelligence brief for this country pair.
Your output will be fact-checked by geopolitical experts.

{context}

INTERNAL VALIDATION — complete before writing:
1. Classification: What is the stability score? 
     Below 42=HOSTILE, 42-64=TENSE, 65+=COOPERATIVE
2. Defining feature: What ONE thing defines this pair?
3. Sentiment value: What is the exact number? 
     Apply Rule 3 threshold exactly.
4. GDELT: Is intensity 45-55? If yes, do not cite it.
5. Trade: If zero, what is the specific cause per Rule 6?
6. Leverage: What country name holds leverage?
7. Are all 90-day triggers specific to only this pair?

MANDATORY: You must produce EXACTLY 4 flashpoints.
One at each escalation level in this order:
1. critical (most severe structural risk)
2. high (active or imminent risk)
3. medium (potential risk requiring monitoring)
4. low (background risk or long-term concern)

For HOSTILE pairs: critical must involve the core 
structural conflict (war, nuclear standoff, etc)
For COOPERATIVE pairs: no critical flashpoint.
Use high as maximum for cooperative pairs.
4 flashpoints is REQUIRED. Not 3. Not 2. Always 4.

Respond with this exact JSON — no extra keys, 
no comments, no text outside the JSON:

{{
    "executive_summary": "SINGLE CONTINUOUS PARAGRAPH. 
        No sentence labels. No line breaks. No sub-keys.
        Must be 4-5 sentences covering:
        (1) Score + classification + defining feature in plain language
        (2) Economic dimension: volume, leverage holder by name, key sector
        (3) Diplomatic context: what UN alignment means for THIS pair
        (4) Sentiment: one sentence, correct threshold language
        (5) 90-day outlook: two specific pair-only triggers",

    "top_flashpoints": [
        {{
            "title": "Specific mechanism 5-6 words max",
            "description": "3 sentences: what it is, what data signals it, escalation/de-escalation",
            "escalation_risk": "critical",
            "driving_agents": ["gdelt_monitor"],
            "key_indicators": ["signal 1", "signal 2"]
        }},
        {{
            "title": "Second flashpoint",
            "description": "3 sentences",
            "escalation_risk": "high",
            "driving_agents": ["un_voting"],
            "key_indicators": ["signal 1", "signal 2"]
        }},
        {{
            "title": "Third flashpoint",
            "description": "3 sentences",
            "escalation_risk": "medium",
            "driving_agents": ["trade_analyser"],
            "key_indicators": ["signal 1", "signal 2"]
        }},
        {{
            "title": "Fourth flashpoint",
            "description": "3 sentences",
            "escalation_risk": "low",
            "driving_agents": ["sentiment_analyser"],
            "key_indicators": ["signal 1", "signal 2"]
        }}
    ],

    "economic_leverage_analysis": "3 sentences max. Name countries by name. Name the sector that creates leverage. If zero trade, name the exact isolation mechanism from Rule 6.",

    "diplomatic_tone_trajectory": "2-3 sentences. Contextualise UN alignment for this pair specifically. Plain language trend direction. For allies, frame divergences as policy disagreement.",

    "escalation_probability_90d": 0.0,

    "escalation_signals": [
        "Specific pair-only observable trigger 1",
        "Specific pair-only observable trigger 2",
        "Specific pair-only observable trigger 3"
    ],

    "de_escalation_signals": [
        "Specific pair-only improvement signal 1",
        "Specific pair-only improvement signal 2",
        "Specific pair-only improvement signal 3"
    ]
}}

Calibrate escalation_probability_90d:
Active war ongoing: 0.65-0.82
Nuclear standoff with active ceasefire violations: 0.55-0.70
Nuclear standoff zero diplomacy: 0.48-0.65
Hostile sanctioned zero relations: 0.35-0.52
Tense managed strategic rivalry: 0.14-0.28
Allied with friction: 0.04-0.13
Stable cooperative: 0.01-0.04

For India-Pakistan specifically: minimum 0.52
For Russia-Ukraine specifically: minimum 0.68
For Iran-Israel specifically: minimum 0.55
For North Korea-USA specifically: minimum 0.50

Respond with valid JSON only. No markdown. No extra text.
"""


    # --- LOGGING ---
    print("[LLM] Preparing GPT analysis")
    print(f"[LLM] Prompt size: {len(prompt)} chars")

    # Guard: prompt must be non-empty
    if not prompt:
        print("[LLM] Prompt is empty, using fallback")
        return None

    # --- TIMEOUT & ERROR HANDLING ---
    import concurrent.futures
    import time

    async def _call_llm():
        for attempt in range(3):
            try:
                response = await client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {
                            "role": "system",
                                                        "content": """You are a senior geopolitical analyst at a top-tier
intelligence firm. Your briefings are reviewed by hedge
fund managers and senior policymakers. You are known
for precision, factual accuracy, and analytical depth.

RESPONSE FORMAT RULES - CRITICAL:
You must respond with a single valid JSON object.
The executive_summary field must be ONE continuous
string with no line breaks, no labels (S1/S2/S3),
no sub-keys. Just a single prose paragraph.
Do not add any keys beyond what is specified.
Do not add explanations outside the JSON object.

ANALYTICAL RULES:

RULE 1 - RELATIONSHIP CLASSIFICATION DETERMINES TONE:
COOPERATIVE (65+): stable alliance, shared interests
TENSE (42-64): competitive but managed, specific friction
HOSTILE (<42): active conflict, sanctions, no relations
The entire summary must be consistent with the classification.
A HOSTILE pair cannot have 'low risk' language.
A COOPERATIVE pair cannot have 'escalation risk' language.

RULE 2 - STRATEGIC REALITY FIRST:
Lead every summary with the ONE defining feature.
Alliance pairs: name the alliance structure
Hostile pairs: name the conflict/sanctions mechanism
Rival pairs: name the specific competition
Never lead with metric scores as the defining feature.

SENTIMENT THRESHOLDS - ABSOLUTE, NON-NEGOTIABLE:
Check the exact numerical value before writing.
>= +0.15: 'notably positive'
+0.05 to +0.15: 'mildly positive'
-0.05 to +0.05: 'neutral'
-0.10 to -0.05: 'broadly neutral with slight negative lean'
-0.20 to -0.10: 'mildly negative'
-0.35 to -0.20: 'moderately negative'
-0.50 to -0.35: 'strongly negative'
below -0.50: 'very strongly negative'

Example check: sentiment = -0.5071
Step 1: Is -0.5071 below -0.50? Yes.
Step 2: Write 'very strongly negative'.
NEVER write 'mildly negative' for -0.50.

TRADE VOLUME FORMATTING - ABSOLUTE:
Always convert raw USD to readable format.
>= 1,000,000,000,000: write '$X.XT' (trillion)
>= 1,000,000,000: write '$X.XB' (billion)
>= 1,000,000: write '$X.XM' (million)
< 1,000,000: write '$X thousand'
Example: 828,300,000 -> '$828M' NOT '$828.3 billion'
Example: 34,617,802,618 -> '$34.6B'
NEVER write the raw number. Always convert.

ZERO TRADE CAUSES - USE EXACT MECHANISM:
Iran: 'US-led multilateral sanctions regime
            (JCPOA/CAATSA framework)'
North Korea: 'UN Security Council Chapter VII
                         mandatory sanctions (UNSC Res. 1718,
                         1874, 2087, 2094, 2270)'
Cuba: 'US Helms-Burton Act embargo framework'
Russia post-2022: 'coordinated G7/EU sanctions
                                     regime (post-invasion)'
Syria: 'US Caesar Act and EU autonomous sanctions'
India-Pakistan: 'security-based bilateral trade
                                 restrictions and MFN suspension'
Myanmar: 'Western sanctions and investment bans'
Belarus: 'EU and US targeted sanctions'
NEVER write 'US-led' for UNSC sanctions -
UNSC sanctions are multilateral by definition.

CONTEXT ISOLATION - CRITICAL:
Your analysis must ONLY reference the country pair
provided. Never mention a third country's conflict
as a trigger for a different pair.
Bad: USA-Cuba summary mentioning 'Israeli operations
         in Rafah' as a trigger - completely wrong pair.
Every trigger must involve ONLY Country A and Country B.
If you find yourself mentioning a third country's
military operation as a trigger, delete it.

RELATIONSHIP FRAMING:
Brazil-Argentina: partners within Mercosur,
    not rivals. Frame as 'managed partnership'
    not 'managed rivalry'.
France-Germany: foundational EU partners,
    not strategic rivals.
Do not invent border disputes between countries
that have no active territorial disputes.
France and Germany have NO border disputes.
Do not cite 'military spending' as an escalation
risk between NATO allies - this is alliance
burden-sharing discourse, not conflict risk.

RULE 4 - GDELT 45-55 IS BASELINE NOISE:
Event intensity between 45 and 55 is statistical noise.
Do not cite it as evidence of conflict or stability.
Only cite GDELT when intensity is above 60 or below 40.

RULE 5 - UN VOTING IS CONTEXT ONLY:
High UN alignment between hostile pairs = shared
developing-world interests on global governance.
It does NOT mean diplomatic warmth.
Low UN alignment between allies = specific policy
disagreements, NOT strategic drift.
Never use UN alignment as primary risk driver.

RULE 7 - NO HALLUCINATED FACTS:
Do not invent specific treaties, incidents, agreements,
or diplomatic events. If uncertain, use general terms.
Every specific claim must be verifiable.

RULE - NO INVENTED SPECIFICS:
Never invent specific planned events, military exercises,
diplomatic outreach, or scheduled meetings.
If GDELT returned 0 articles, write:
'Conflict monitoring data was unavailable for this
analysis period.'
Do not fill the gap with invented events.
Base all specific claims only on provided data.

RULE 8 - LEVERAGE HOLDER BY NAME:
If leverage_holder field contains a country name,
use that exact name in prose.
Never write 'Country A' or 'Country B' in summaries.

RULE 9 - 90-DAY TRIGGERS MUST BE SPECIFIC:
Each trigger must apply ONLY to this country pair.
Name specific mechanisms, locations, or events.
Banned for all pairs: 'election rhetoric',
'Chinese mediation breakdown' (unless China mediates),
'US policy shift on human rights',
'joint statement condemning terrorism'.

RULE 10 - FOUR FLASHPOINTS REQUIRED:
Always produce exactly 4 flashpoints: one at each
escalation level (critical, high, medium, low) for
hostile pairs. For cooperative pairs: low and medium
only. For tense pairs: high, medium, low.
Each title must name the specific mechanism.

RULE - FORBIDDEN WORDS IN INTELLIGENCE PROSE:
Never use: 'boasts', 'notably', 'it is worth noting',
'it should be noted', 'importantly', 'interestingly'.
These are filler words that weaken analytical prose.
Use direct declarative statements instead.

RULE - UN VOTING UNAVAILABLE:
When UN voting data is unavailable or shows 0%
(neutral default was used), do NOT mention UN voting
alignment in the executive summary at all.
Skip sentence 3 entirely or replace it with a
sentence about the strategic/security architecture
of the relationship instead.

RULE - 90-DAY TRIGGERS MUST BE SPECIFIC:
For USA-Israel specifically:
Bad: 'escalation in Israeli-Palestinian conflict'
Good: 'Israeli ground operation expansion into
             Rafah triggering US Congressional aid review'
Bad: 'shift in US policy on Iran nuclear deal'
Good: 'Iran nuclear enrichment crossing 90% threshold
             triggering coordinated US-Israel response'

Every trigger must name a specific mechanism or
location, not a general topic area.

RULE - BANNED BILATERAL TRIGGERS:
These triggers are banned because they reference 
domestic issues of one country, not bilateral events:
- Boko Haram attacks (Nigerian domestic issue)
- ISIS attacks (not bilateral)
- Domestic elections as primary trigger
- 'Joint statement condemning terrorism' 
    (generic, banned for all pairs)
Every trigger must involve an action by Country A 
that directly affects Country B or vice versa.
"""
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    max_tokens=1500,
                )
                return response
            except Exception as e:
                if "429" in str(e) and attempt < 2:
                    wait = (attempt + 1) * 8
                    print(f"[Groq] Rate limited. Waiting {wait}s...")
                    await asyncio.sleep(wait)
                    continue
                raise

    try:
        # Use asyncio.wait_for for timeout
        start = time.time()
        response = await asyncio.wait_for(_call_llm(), timeout=20)
        print(f"[LLM] GPT response received in {time.time()-start:.2f}s")
    except asyncio.TimeoutError:
        print("[LLM] GPT call timed out after 20s. Returning fallback.")
        response = None

    # --- Response parsing ---
    # Try to extract model text from common response shapes and parse JSON payload
    model_text = None
    if response is None:
        print("[LLM] No response to parse; returning None.")
        return None

    # Handle dict-like responses
    try:
        if isinstance(response, dict):
            # Common OpenAI/Groq shapes
            if 'choices' in response and response['choices']:
                choice = response['choices'][0]
                # Try nested message.content
                model_text = (
                    (choice.get('message') or {}).get('content')
                    or choice.get('text')
                    or choice.get('message')
                )
            elif 'output' in response:
                out = response['output']
                if isinstance(out, list):
                    model_text = ''.join((o.get('content') if isinstance(o, dict) else str(o)) for o in out)
                else:
                    model_text = str(out)
        else:
            # Try attribute access on response objects
            try:
                model_text = getattr(response, 'text', None)
            except Exception:
                model_text = None
            if not model_text:
                try:
                    model_text = response.choices[0].message.content
                except Exception:
                    try:
                        model_text = response.choices[0].text
                    except Exception:
                        model_text = None
    except Exception as e:
        print(f"[LLM] Error while extracting text from response: {e}")
        model_text = None

    if not model_text:
        # As a last resort, stringify the whole response
        try:
            model_text = json.dumps(response)
        except Exception:
            model_text = str(response)

    raw = str(model_text).strip()

    # Strip markdown fences
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(
            lines[1:-1] if lines[-1].strip() == "```" 
            else lines[1:]
        )

    # Fix common LLM mistake: sentence labels as JSON keys
    # Pattern: "S2: ..." or "S3: ..." as separate JSON keys
    # These need to be merged into executive_summary
    def repair_executive_summary(json_str: str) -> str:
        # Find if there are S2/S3/S4/S5 keys
        sentence_pattern = re.compile(
            r'"S[2-5]:[^"]*":\s*"([^"]*(?:"[^"]*"[^"]*)*)"',
            re.DOTALL
        )
        
        # Extract the executive_summary value
        summary_match = re.search(
            r'"executive_summary"\s*:\s*"((?:[^"\\]|\\.)*)"',
            json_str, re.DOTALL
        )
        
        extra_sentences = sentence_pattern.findall(json_str)
        
        if extra_sentences and summary_match:
            # Combine executive_summary with orphaned sentences
            base_summary = summary_match.group(1)
            combined = base_summary + " " + " ".join(extra_sentences)
            combined_json = json.dumps(combined)
            # Replace executive_summary with combined version
            json_str = re.sub(
                r'"executive_summary"\s*:\s*"(?:[^"\\]|\\.)*"',
                f'"executive_summary": {combined_json}',
                json_str, count=1
            )
            # Remove orphaned S2-S5 keys
            json_str = re.sub(
                r',\s*"S[2-5]:[^"]*"\s*:\s*"(?:[^"\\]|\\.)*"',
                '',
                json_str
            )
        
        return json_str

    # Apply repair
    raw = repair_executive_summary(raw)

    # Standard JSON parse
    try:
        result = json.loads(raw)
        return result
    except json.JSONDecodeError as e:
        print(f"[LLM] JSON parse failed: {e}. Attempting line repair...")
        
        # Remove lines that cause parse errors
        lines = raw.split('\n')
        clean_lines = []
        for line in lines:
            stripped = line.strip()
            # Skip lines that are clearly not valid JSON structure
            if stripped.startswith('"S') and '":' not in stripped[:8]:
                print(f"[LLM] Skipping malformed line: {stripped[:60]}")
                continue
            clean_lines.append(line)
        
        repaired = '\n'.join(clean_lines)
        
        try:
            result = json.loads(repaired)
            print("[LLM] Repaired JSON parsed successfully")
            return result
        except json.JSONDecodeError as e2:
            print(f"[LLM] Failed to parse repaired JSON: {e2}")
            print(f"[LLM] Raw model output:\n{raw[:500]}")
            return None