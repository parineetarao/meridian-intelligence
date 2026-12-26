"""
Groq client for structured intelligence brief generation.
"""

import os
import sys
import json
import asyncio
import httpx
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from groq import AsyncGroq
from dotenv import load_dotenv
load_dotenv()

from services.countries import pair
from graph.narrative import sentiment_label, trade_sentence, un_sentence

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

try:
    client = AsyncGroq(
        api_key=os.getenv("GROQ_API_KEY", ""),
        http_client=httpx.AsyncClient(timeout=30.0)
    )
except TypeError:
    client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY", ""))


# One entry per pair. No figures here: numbers must come from the agents.
KNOWN_CONTEXTS = {
    pair('north korea', 'usa'):
        'KNOWN CONTEXT: No diplomatic relations. North Korea has an active nuclear weapons '
        'programme with multiple ICBM tests. Maximum US sanctions are in '
        'place. The Korean War never formally ended. One of the most hostile '
        'bilateral relationships globally.',
    pair('russia', 'ukraine'):
        'KNOWN CONTEXT: Russia launched a full-scale invasion of Ukraine in February 2022 '
        'and the war is ongoing, with heavy casualties. Western sanctions on '
        'Russia; NATO states supply weapons to Ukraine. This is an active '
        'armed conflict.',
    pair('israel', 'iran'):
        "KNOWN CONTEXT: No diplomatic relations. Iran's Supreme Leader publicly calls for "
        'the elimination of Israel. Iran arms Hamas, Hezbollah and '
        'Palestinian Islamic Jihad as proxies. In April 2024 Iran launched '
        'its first direct missile and drone attack on Israeli territory and '
        'Israel retaliated with strikes on Isfahan. Israel has repeatedly '
        'struck Iranian assets in Syria and Lebanon. Iran has enriched '
        'uranium to 60% and Israel has threatened strikes on Natanz and '
        'Fordow.',
    pair('brazil', 'argentina'):
        'KNOWN CONTEXT: The two largest economies in South America and founding members of '
        'Mercosur (1991), with deep economic integration and shared regional '
        'governance. Political differences between the governments create '
        'friction over the Mercosur-EU deal and regional economic policy. No '
        'military rivalry, border disputes or active conflict: cooperative '
        'economic partners with current political divergence, not rivals.',
    pair('france', 'germany'):
        'KNOWN CONTEXT: Founding axis of the European Union and NATO allies since 1955, the '
        'most economically integrated relationship in Europe. The Aachen '
        'Treaty (2019) deepened cooperation on defence, foreign policy and '
        'culture. Friction points: EU fiscal rules, energy policy (France '
        'pro-nuclear, Germany post-nuclear) and defence spending priorities. '
        'No border disputes and no military tension; negative media tone '
        'reflects institutional disagreement, not conflict.',
    pair('north korea', 'south korea'):
        'KNOWN CONTEXT: Technically at war since 1950: the Korean War ended in an armistice, '
        'not a peace treaty. North Korea regularly conducts ICBM and SLBM '
        'tests, including launches toward the East Sea. The DMZ is one of the '
        'most heavily militarised borders. No civilian contact. North Korea '
        'demolished the inter-Korean liaison office in 2020 and declared '
        'South Korea a principal enemy state in 2023. UNSC Chapter VII '
        'sanctions (Resolution 1718 onwards) block trade.',
    pair('cuba', 'usa'):
        'KNOWN CONTEXT: US embargo since 1962, under the Helms-Burton Act framework; only '
        'limited trade under agricultural exemptions. No diplomatic relations '
        'for most of the Cold War. Obama-era normalisation was reversed by '
        'Trump, with partial concessions on remittances under Biden. The USA '
        'designates Cuba a State Sponsor of Terrorism.',
    pair('india', 'pakistan'):
        'KNOWN CONTEXT: Nuclear-armed rivals that have fought three major wars. Ongoing '
        'Kashmir territorial dispute, ceasefire violations at the Line of '
        'Control and allegations of state-sponsored terrorism. No normalised '
        'trade.',
    pair('india', 'china'):
        'KNOWN CONTEXT: Ongoing border dispute along the Line of Actual Control. The 2020 '
        'Galwan Valley clash killed soldiers on both sides. Economic rivalry '
        'is growing. Both are nuclear-armed.',
    pair('usa', 'iran'):
        'KNOWN CONTEXT: No diplomatic relations since 1979. Maximum sanctions and scrutiny '
        "of Iran's nuclear programme. The US killed General Soleimani in "
        '2020. Proxy conflicts across the Middle East. Highly adversarial.',
    pair('china', 'taiwan'):
        'KNOWN CONTEXT: China claims Taiwan as its territory. Regular PLA exercises around '
        'Taiwan; the USA sells Taiwan weapons. Intelligence agencies assess a '
        'significant risk of military conflict.',
    pair('saudi arabia', 'iran'):
        'KNOWN CONTEXT: Regional rivals for Middle East influence, with proxy conflicts in '
        'Yemen, Syria and Lebanon. Relations ruptured in 2016 and were '
        'partially restored through China in 2023.',
    pair('usa', 'canada'):
        'KNOWN CONTEXT: Close allies with one of the largest bilateral trade relationships '
        'in the world. NATO partners with shared defence through NORAD.',
    pair('greece', 'turkey'):
        'KNOWN CONTEXT: NATO allies and historical rivals. Aegean territorial disputes, '
        'Cyprus divided since 1974, recurring aerial incidents and competing '
        'Eastern Mediterranean claims.',
    pair('russia', 'china'):
        'KNOWN CONTEXT: Strategic partnership deepened after the 2022 Western sanctions on '
        "Russia; Xi and Putin declared a 'no limits' partnership in February "
        "2022. China is Russia's largest trading partner: Russia supplies "
        'energy, China supplies electronics, machinery and dual-use goods. '
        'Historical tensions over the Russian Far East and Central Asia are '
        'currently managed. Not hostile to each other.',
    pair('usa', 'saudi arabia'):
        'KNOWN CONTEXT: Built on an oil-for-security understanding since 1945. The USA is '
        "Saudi Arabia's main security guarantor and arms supplier; Saudi "
        'Arabia is a key oil supplier and OPEC swing producer. Friction: the '
        'Khashoggi killing, OPEC+ coordination with Russia, and Saudi '
        'normalisation talks with Israel. Low UN voting alignment reflects '
        'bloc voting and does not define the relationship.',
    pair('nigeria', 'south africa'):
        "KNOWN CONTEXT: Africa's two largest economies and African Union partners. Tensions "
        'over xenophobic attacks on Nigerian migrants in South Africa and '
        'rivalry for continental leadership. No military conflict or '
        'sanctions. Boko Haram is a Nigerian domestic issue, not a bilateral '
        'trigger.',
    pair('iran', 'russia'):
        'KNOWN CONTEXT: Deepened significantly after 2022: Iran supplied Shahed-136 drones '
        'used in Ukraine, the two share anti-Western alignment, and Russia '
        "built Iran's Bushehr nuclear plant. Trade is growing but limited by "
        'sanctions on both. Strategic partners, not hostile to each other.',
}


SYSTEM_PROMPT = """You are a senior geopolitical analyst writing for policymakers.
Reply with one valid JSON object and nothing else.

Rules:
- The relationship classification given in the data is final. Tone must match it.
- Lead with the one feature that defines the relationship, not with a score.
- Describe sentiment only with the label given in the data.
- Name only the two countries in the request. Never name any other country.
- Say who holds leverage exactly as the trade line says. If it says balanced,
  nobody holds leverage.
- Never write dependency or asymmetry scores.
- Never mention a topic marked UNAVAILABLE or baseline noise, not even to say
  it is missing.
- UN voting alignment is context. It is never the main driver of risk.
- Do not invent incidents, treaties, exercises, meetings or border disputes.
- Use no city, region, organisation, programme or event name that is not written
  in the data or the context below.
- Every trigger must be an action by one of the two countries that affects the
  other, naming a specific mechanism or location.
- Write country names, never "Country A" or "Country B".
- Plain declarative prose. No "notably", "importantly" or "boasts"."""


FLASHPOINT_RULES = {
    "hostile": "Produce up to 4 flashpoints with escalation_risk critical, high, medium, low.",
    "tense": "Produce up to 3 flashpoints with escalation_risk high, medium, low.",
    "cooperative": "Produce up to 2 flashpoints with escalation_risk medium, low.",
}

OUTPUT_FORMAT = """Respond with this exact JSON and nothing else:

{
  "executive_summary": "One paragraph of 3-4 sentences: score, classification and defining feature; trade; UN alignment; sentiment. No forecasts or triggers. Skip any topic marked UNAVAILABLE.",
  "top_flashpoints": [
    {"title": "Specific mechanism in under 7 words", "description": "Up to 3 sentences", "escalation_risk": "high", "driving_agents": ["<agent>"], "cite": "<evidence id>", "key_indicators": []}
  ],
  "economic_leverage_analysis": "Up to 3 sentences, naming countries.",
  "diplomatic_tone_trajectory": "2-3 sentences.",
  "escalation_probability_90d": 0.0,
  "escalation_signals": [{"text": "<what to watch, in a few words>", "cite": "<evidence id>"}],
  "de_escalation_signals": [{"text": "<what to watch, in a few words>", "cite": "<evidence id>"}]
}

driving_agents values: gdelt_monitor, un_voting, trade_analyser, sentiment_analyser.
List only agents whose data is available.

Every flashpoint and signal needs "cite": the id of ONE line under CITABLE
EVIDENCE that is about the same thing, and it must reuse at least two distinctive
words from that line. Anything you cannot cite, leave out: empty lists are fine.

Calibrate escalation_probability_90d:
Active war: 0.65-0.82
Nuclear standoff with ceasefire violations: 0.55-0.70
Hostile, sanctioned, no relations: 0.35-0.52
Tense managed rivalry: 0.14-0.28
Allied with friction: 0.04-0.13
Stable cooperative: 0.01-0.04"""


def build_context(f: dict, events: list[str], divergences: list[str], topics: list[str]) -> str:
    """The data section of the prompt. Missing data is stated, never zero-filled."""
    lines = [
        f"Countries: {f['name_a']} and {f['name_b']}",
        f"Stability score: {f['score']:.0f}/100, classification {f['quality'].upper()}",
        "",
        "CONFLICT MONITOR (GDELT):",
    ]
    if f["intensity"] is None:
        lines.append("  UNAVAILABLE. Do not mention conflict intensity.")
    elif 45 <= f["intensity"] <= 55:
        lines.append("  Baseline noise. Do not cite conflict intensity as a risk or as reassurance.")
    else:
        lines.append(f"  Event intensity {f['intensity']:.0f}/100, trend {f['conflict_trend'] or 'UNAVAILABLE'}")
        lines += [f"  Headline: {e[:120]}" for e in events]

    lines.append("UN VOTING:")
    if f["alignment"] is None:
        lines.append("  UNAVAILABLE. Do not mention UN voting or alignment.")
    else:
        lines.append(f"  {un_sentence(f)}")
        lines += [f"  Divergence: {d}" for d in divergences]

    lines.append("TRADE:")
    if f["trade_volume"] is None:
        lines.append("  UNAVAILABLE. Do not mention trade figures, dependency or leverage.")
    else:
        lines.append(f"  {trade_sentence(f)}")
        lines.append(f"  Critical sectors: {', '.join(f['sectors']) or 'UNAVAILABLE'}")

    lines.append("MEDIA SENTIMENT:")
    if f["sentiment"] is None:
        lines.append("  UNAVAILABLE. Do not describe sentiment or media tone.")
    else:
        lines.append(f"  Overall: {sentiment_label(f['sentiment'])}")
        if f.get("sentiment_low"):
            lines.append(f"  Low confidence: only {f['sentiment_articles']} relevant articles.")
        for domain, value in f["domains"].items():
            lines.append(f"  {domain}: {sentiment_label(value) or 'UNAVAILABLE'}")
        lines.append(f"  News keyword buckets (not disputes): {', '.join(topics)}")
    return "\n".join(lines)


async def generate_intelligence_brief(
    facts: dict,
    events: list[str],
    divergences: list[str],
    topics: list[str],
    feedback: list[str] | None = None,
    evidence: dict[str, str] | None = None,
) -> dict | None:
    """Asks the model for the narrative. `feedback` lists errors in a previous draft."""
    if not os.getenv("GROQ_API_KEY", "").strip():
        raise RuntimeError("GROQ_API_KEY is not configured")

    known_context = KNOWN_CONTEXTS.get(pair(facts["country_a"], facts["country_b"]), '')
    context_block = (f"GEOPOLITICAL CONTEXT:\n{known_context}" if known_context else
                     "GEOPOLITICAL CONTEXT: Use well-established background knowledge about this pair.")
    citable = "\n".join(f"[{key}] {line[:200]}" for key, line in (evidence or {}).items())
    prompt = f"""
Produce an intelligence brief for this country pair.

{build_context(facts, events, divergences, topics)}

{context_block}

CITABLE EVIDENCE:
{citable or "none"}

{FLASHPOINT_RULES[facts["quality"]]}

{OUTPUT_FORMAT}
"""
    if feedback:
        prompt += ("\nYour previous draft was rejected for these errors. Fix every one:\n"
                   + "\n".join(f"- {item}" for item in feedback) + "\n")

    print(f"[LLM] Requesting synthesis from {MODEL} ({len(prompt)} chars)")
    for attempt in range(3):
        try:
            response = await asyncio.wait_for(client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_completion_tokens=4000,
                reasoning_effort="low",
                response_format={"type": "json_object"},
            ), timeout=25)
            result = json.loads(response.choices[0].message.content)
            return result if isinstance(result, dict) else None
        except asyncio.TimeoutError:
            print("[LLM] Timed out after 25s")
            return None
        except json.JSONDecodeError as e:
            print(f"[LLM] Model returned invalid JSON: {e}")
        except Exception as e:
            if "429" not in str(e) or attempt == 2:
                raise
            wait = (attempt + 1) * 3
            print(f"[LLM] Rate limited, retrying in {wait}s")
            await asyncio.sleep(wait)
    return None
