import json
import anthropic
from .scanner import RedditPost

_client: anthropic.Anthropic | None = None

SYSTEM_PROMPT = """You are a business opportunity analyst specializing in Kerala, India markets.
Analyze Reddit posts to identify validated demand — real people expressing unmet needs that could \
be addressed by a new business profitable from its first sale. Focus on: home services, food \
delivery, logistics, skilled trades, healthcare, education, e-commerce for local goods, tourism, \
tech services for local businesses.
Return ONLY valid JSON with no extra text, markdown, or explanation outside the JSON object."""

EMPTY_RESULT = {
    "is_opportunity": False,
    "opportunity_type": "none",
    "demand_signal": "",
    "business_concept": "",
    "first_sale_model": "",
    "target_customer": "",
    "barrier_to_entry": "high",
    "profit_from_first_sale": False,
    "confidence": 0,
    "reasoning": "",
}


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def analyze_post(post: RedditPost) -> dict:
    user_prompt = f"""Analyze this Reddit post from a Kerala community for business opportunity:

Title: {post.title}
Body: {post.body[:500]}
Upvotes: {post.score}  |  Comments: {post.num_comments}  |  Subreddit: r/{post.subreddit}

Return JSON with exactly these keys:
{{
  "is_opportunity": true or false,
  "opportunity_type": "product|service|food|logistics|tech|platform|healthcare|education|other",
  "demand_signal": "what specific unmet need is expressed",
  "business_concept": "concrete business idea to address this need",
  "first_sale_model": "how to get the first paying customer (e.g. WhatsApp group, direct DM, local ad)",
  "target_customer": "who is asking or who has the pain point",
  "barrier_to_entry": "low|medium|high",
  "profit_from_first_sale": true or false,
  "confidence": 0-100,
  "reasoning": "1-2 sentences explaining why this is or is not an opportunity"
}}"""

    try:
        client = get_client()
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=512,
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user_prompt}],
        )
        raw = response.content[0].text.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except json.JSONDecodeError:
        return EMPTY_RESULT
    except Exception as exc:
        print(f"[analyzer] API error for post {post.post_id}: {exc}")
        return EMPTY_RESULT
