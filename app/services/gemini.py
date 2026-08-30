"""
Google Gemini LLM Integration Service for Vyaparmitra.
Powered by Gemini 3.6 Flash.

Provides:
- Scheme Eligibility Natural Language Explanations (multilingual: English, Hindi, etc.)
- Free-form Conversational WhatsApp Survey Response NLU (Hindi / Hinglish / English)
- Grounded Hyperlocal Business Strategy & SWOT Enhancement
- Market Intelligence Executive Briefs
"""
import json
import logging
import re
from typing import Any, Dict, List, Optional
import httpx

from app.config import get_settings

logger = logging.getLogger("gemini_service")


def call_gemini_llm(prompt: str, system_instruction: Optional[str] = None) -> Optional[str]:
    """
    Executes a prompt against Google Gemini with automatic model fallback if rate limited.
    Returns text response or None on failure.
    """
    settings = get_settings()
    if not settings.gemini_api_key:
        logger.debug("GEMINI_API_KEY not configured - skipping LLM generation.")
        return None

    # Prioritize fast, active models and avoid rate-limited gemini-3.6-flash
    models = ["gemini-flash-lite-latest", "gemini-flash-latest"]
    if settings.gemini_model and settings.gemini_model != "gemini-3.6-flash" and settings.gemini_model not in models:
        models.insert(0, settings.gemini_model)

    payload: Dict[str, Any] = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.6,
            "maxOutputTokens": 1000,
        },
    }

    if system_instruction:
        payload["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }

    for model in models:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            f"?key={settings.gemini_api_key}"
        )
        try:
            response = httpx.post(url, json=payload, timeout=8.0)
            if response.status_code == 200:
                data = response.json()
                candidates = data.get("candidates", [])
                if candidates and "content" in candidates[0]:
                    parts = candidates[0]["content"].get("parts", [])
                    if parts and "text" in parts[0]:
                        return parts[0]["text"].strip()
            elif response.status_code == 429:
                logger.warning("Gemini model %s rate limited (429), trying fallback model...", model)
                continue
            else:
                logger.warning("Gemini API error on %s (%s): %s", model, response.status_code, response.text[:200])
        except Exception as exc:
            logger.warning("Gemini API call exception on %s: %s", model, exc)

    return None


def chat_with_advisor(
    user_message: str,
    context: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Conversational reasoning engine for the Vyaparmitra AI Advisor.
    Grounds answers in real-time geospatial POIs, competitor density,
    break-even metrics, and Indian MSME schemes.
    """
    system_instruction = (
        "You are 'Vyaparmitra AI', an expert, deeply thoughtful micro-enterprise business advisor and credit counselor "
        "for Indian small shopkeepers, micro-enterprises, and entrepreneurs.\n\n"
        "Your instructions:\n"
        "1. Think carefully and give specific, actionable, pragmatic business advice grounded in the entrepreneur's exact numbers and location.\n"
        "2. When discussing schemes, reference official Indian schemes like PMEGP (subsidy up to 35%), PM MUDRA (Shishu/Kishor/Tarun up to ₹10L), PMFME, or PM SVANidhi.\n"
        "3. Provide realistic tips on cashflow, supplier negotiation, digital payments (UPI), customer credit ledger (khata), and competitor differentiation.\n"
        "4. Respond naturally in clear English or Hinglish depending on how the user communicates. Use bullet points and bold text for easy reading.\n"
        "5. Keep responses insightful, direct, and encouraging without unnecessary filler."
    )

    ctx_str = ""
    if context:
        ctx_str = (
            f"\n\n--- Current Business Context ---\n"
            f"- Trade / Category: {context.get('category', 'General')}\n"
            f"- Location Coordinates: Lat {context.get('lat', 'N/A')}, Lng {context.get('lng', 'N/A')}\n"
            f"- Trade Catchment Radius: {context.get('radius_km', 5)} km\n"
            f"- Estimated Population in Radius: {context.get('population', 'Unknown')}\n"
            f"- Active Commercial Shops in Radius: {context.get('shops_count', 'Unknown')}\n"
            f"- Direct Competitors Detected: {context.get('competitors_count', 0)}\n"
            f"- Nearest Competitor Distance: {context.get('nearest_dist', 'N/A')}\n"
            f"- Monthly Fixed Costs (Rent/Salaries): ₹{context.get('fixed_cost', 20000):,}\n"
            f"- Unit Profit Margin: ₹{context.get('profit_per_unit', 100):,}\n"
            f"- Calculated Monthly Break-Even Units: {context.get('breakeven_units', 'N/A')}\n"
            f"- Daily Target Customers: {context.get('daily_target', 'N/A')}\n"
            f"--------------------------------\n"
        )

    prompt = f"{ctx_str}\nUser Question/Message: \"{user_message}\"\n\nProvide your thoughtful, strategic advice:"

    ai_response = call_gemini_llm(prompt, system_instruction=system_instruction)
    if ai_response:
        return ai_response

    # Grounded fallback if Gemini network is offline
    category = context.get('category', 'business') if context else 'business'
    return (
        f"Based on your {category} parameters, the key priorities are controlling initial fixed overhead "
        f"and maintaining a daily customer volume above your break-even threshold. Consider exploring "
        f"collateral-free credit under PM MUDRA or capital subsidies under PMEGP to protect working capital."
    )


def explain_scheme_eligibility_ai(
    profile: Dict[str, Any],
    evaluations: List[Dict[str, Any]],
    language: str = "english",
) -> str:
    """
    Synthesizes deterministic scheme match results into a natural, empathetic explanation.
    Never alters pass/fail determination — purely explains the deterministic output.
    """
    matched_names = [e["scheme_name"] for e in evaluations if e.get("passed")]
    failed_names = [e["scheme_name"] for e in evaluations if not e.get("passed")]

    summary_context = {
        "business_type": profile.get("business_type"),
        "project_cost": profile.get("project_cost"),
        "location": profile.get("location"),
        "category": profile.get("category"),
        "matched_schemes": matched_names,
        "failed_schemes": failed_names,
    }

    system_instruction = (
        "You are 'Vyaparmitra AI', an empathetic, encouraging government scheme advisor for Indian micro-entrepreneurs. "
        "Explain their scheme eligibility clearly and concisely. "
        "Always remind them gently that final sanction requires official government/bank verification."
    )

    lang_instruction = f"Respond in {language.capitalize()}." if language.lower() != "english" else "Respond in clear, accessible English."

    prompt = f"""
Here is the business profile and deterministic evaluation results:
{json.dumps(summary_context, indent=2)}

Please write a 2-3 paragraph personalized eligibility briefing for this entrepreneur.
1. Congratulate them on matching schemes and explain what benefits they receive (e.g. subsidy or collateral-free loan).
2. If any schemes did not match, explain why in simple terms without jargon.
3. Conclude with a helpful next step (documents needed: Aadhaar, Udyam, Project Report).
{lang_instruction}
"""
    ai_text = call_gemini_llm(prompt, system_instruction=system_instruction)
    if ai_text:
        return ai_text

    # Deterministic fallback if Gemini is offline
    if matched_names:
        return (
            f"Good news! Based on your profile for {profile.get('business_type')} in a {profile.get('location')} area, "
            f"you pre-qualify for: {', '.join(matched_names)}. "
            "These schemes offer margin subsidies and collateral-free working capital. "
            "Please note that final sanction is subject to official government and bank verification."
        )
    return (
        "Currently, your profile does not match the eligibility criteria for configured schemes. "
        "Consider reviewing your project cost or exploring local MSME support centers."
    )


def interpret_conversational_whatsapp(raw_message: str) -> Optional[Dict[str, str]]:
    """
    Uses Gemini NLU to parse conversational Hindi, Hinglish, or English WhatsApp replies
    into standardized sales_status, emi_status, and issue_status tokens.
    """
    system_instruction = (
        "You are an NLU engine analyzing WhatsApp survey replies from Indian small business owners. "
        "Extract 3 indicators into valid JSON: "
        "- sales_status: 'GOOD' or 'FALLING' "
        "- emi_status: 'ON_TIME' or 'MISSED' "
        "- issue_status: 'NO' or 'YES' "
        "- reasoning: brief one-line explanation."
    )

    prompt = f"""
Analyze this borrower WhatsApp message:
"{raw_message}"

Extract JSON in this exact structure:
{{
  "sales_status": "GOOD" or "FALLING",
  "emi_status": "ON_TIME" or "MISSED",
  "issue_status": "NO" or "YES",
  "reasoning": "brief description of how you classified it"
}}
Respond with ONLY the JSON object.
"""
    ai_text = call_gemini_llm(prompt, system_instruction=system_instruction)
    if not ai_text:
        return None

    try:
        # Clean markdown codeblocks if present
        clean_json = re.sub(r"^```json\s*", "", ai_text.strip(), flags=re.IGNORECASE)
        clean_json = re.sub(r"```$", "", clean_json.strip())
        parsed = json.loads(clean_json)

        sales = parsed.get("sales_status", "").upper()
        emi = parsed.get("emi_status", "").upper()
        issue = parsed.get("issue_status", "").upper()

        valid_sales = "FALLING" if "FALLING" in sales or "DOWN" in sales or "POOR" in sales else "GOOD"
        valid_emi = "MISSED" if "MISSED" in emi or "LATE" in emi or "DELAY" in emi else "ON_TIME"
        valid_issue = "YES" if "YES" in issue else "NO"

        return {
            "sales_status": valid_sales,
            "emi_status": valid_emi,
            "issue_status": valid_issue,
            "reasoning": parsed.get("reasoning", "Interpreted via Gemini NLU"),
        }
    except Exception as exc:
        logger.warning("Failed to parse Gemini WhatsApp NLU JSON: %s", exc)
        return None


def generate_swot_growth_strategy(
    category: str,
    population: int,
    competitors: int,
    fixed_cost: float,
    breakeven_units: float,
    nearest_km: Optional[float] = None,
) -> Optional[str]:
    """Generates tailored tactical advice using Gemini grounded in spatial facts."""
    system_instruction = (
        "You are an expert Indian MSME growth advisor for 'Vyaparmitra'. "
        "Provide direct, high-impact, actionable business advice grounded in real local data."
    )

    prompt = f"""
Category: {category}
Catchment Population: {population:,}
Direct Competitors in Radius: {competitors}
Nearest Competitor Distance: {nearest_km} km
Monthly Fixed Cost: ₹{fixed_cost:,.2f}
Monthly Break-Even Volume: {breakeven_units:,.0f} units

Provide 2-3 concise, actionable growth tactics for this store owner:
1. Customer Acquisition tactic for this specific population size.
2. Competitive Defense against the {competitors} existing competitors.
3. Cost Control / Working Capital preservation tip to safely exceed {breakeven_units:,.0f} units.
"""
    return call_gemini_llm(prompt, system_instruction=system_instruction)


def generate_market_intelligence_brief(
    category: str,
    population: int,
    shops: int,
    colleges: int,
    opportunity_score: float,
) -> str:
    """Generates an executive narrative of the hyperlocal market opportunity."""
    prompt = f"""
Hyperlocal Data:
- Target Business: {category}
- Catchment Population: {population:,}
- Total Existing Shops in Radius: {shops}
- Educational/Youth Institutions (Schools/Colleges): {colleges}
- Vyaparmitra Opportunity Score: {opportunity_score}/100

Generate a concise 2-paragraph executive market intelligence summary for an entrepreneur or loan officer.
Highlight footfall drivers, customer demographics, and commercial viability.
"""
    ai_text = call_gemini_llm(prompt)
    if ai_text:
        return ai_text

    return (
        f"The selected zone possesses an estimated catchment of {population:,} individuals with {shops} active commercial outlets. "
        f"Youth institutions ({colleges} colleges/schools) provide strong daily footfall. "
        f"With an Opportunity Score of {opportunity_score}/100, the locality demonstrates solid commercial prospects for {category}."
    )
