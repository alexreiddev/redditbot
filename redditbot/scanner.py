import os
import praw
from dataclasses import dataclass

KERALA_SUBREDDITS = [
    "Kerala",
    "Kochi",
    "Trivandrum",
    "Kozhikode",
    "Calicut",
    "Thrissur",
]

KERALA_CITIES = [
    "kerala", "kochi", "cochin", "trivandrum", "thiruvananthapuram",
    "thrissur", "trichur", "kozhikode", "calicut", "kannur", "cannanore",
    "kollam", "quilon", "palakkad", "palghat", "malappuram", "alappuzha",
    "alleppey", "ernakulam", "kasaragod",
]

SIGNAL_PHRASES = [
    "where can i find", "where to find", "where to get", "where do i get",
    "does anyone sell", "does anyone deliver", "does anyone provide",
    "anyone know where", "anyone know of a", "looking for a",
    "looking for someone", "need a good", "need someone who",
    "can't find", "cannot find", "couldn't find",
    "i wish there was", "i wish there were", "someone should",
    "why isn't there", "why is there no", "why don't we have",
    "there should be", "we need a", "we need someone",
    "recommend a", "suggest a", "any recommendations",
    "willing to pay", "how much does it cost", "how much would it cost",
    "no good option", "no option available", "nobody offers",
    "no delivery", "not available here", "not available in kerala",
    "how do i get", "is there a service", "is there anyone",
    "any shop", "any store", "any place",
]


@dataclass
class RedditPost:
    post_id: str
    subreddit: str
    title: str
    body: str
    url: str
    permalink: str
    score: int
    num_comments: int
    signal_phrase_count: int


def create_reddit_client() -> praw.Reddit:
    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ["REDDIT_USER_AGENT"],
    )


def _count_signal_phrases(text: str) -> int:
    lower = text.lower()
    count = sum(1 for phrase in SIGNAL_PHRASES if phrase in lower)
    # Bonus for Kerala city mentions (geo-validation)
    count += sum(1 for city in KERALA_CITIES if city in lower)
    return count


def _is_kerala_relevant(text: str) -> bool:
    lower = text.lower()
    return any(city in lower for city in KERALA_CITIES)


def pre_filter_post(title: str, body: str) -> bool:
    combined = f"{title} {body}".lower()
    has_signal = any(phrase in combined for phrase in SIGNAL_PHRASES)
    return has_signal


def _make_post(submission, subreddit_name: str) -> RedditPost:
    body = submission.selftext or ""
    combined = f"{submission.title} {body}"
    return RedditPost(
        post_id=submission.id,
        subreddit=subreddit_name,
        title=submission.title,
        body=body[:2000],
        url=f"https://reddit.com{submission.permalink}",
        permalink=submission.permalink,
        score=submission.score,
        num_comments=submission.num_comments,
        signal_phrase_count=_count_signal_phrases(combined),
    )


def scan_subreddits(
    reddit: praw.Reddit,
    subreddits: list[str] | None = None,
    limit: int = 50,
) -> list[RedditPost]:
    targets = subreddits or KERALA_SUBREDDITS
    posts: list[RedditPost] = []
    seen_ids: set[str] = set()

    for name in targets:
        try:
            sub = reddit.subreddit(name)
            feeds = [
                sub.hot(limit=limit),
                sub.new(limit=limit),
                sub.top(time_filter="week", limit=limit // 2),
            ]
            for feed in feeds:
                for submission in feed:
                    if submission.id in seen_ids:
                        continue
                    seen_ids.add(submission.id)
                    if not pre_filter_post(submission.title, submission.selftext or ""):
                        continue
                    posts.append(_make_post(submission, name))
        except Exception as exc:
            print(f"[scanner] Skipping r/{name}: {exc}")

    # Also search r/india for Kerala-specific posts
    try:
        india = reddit.subreddit("india")
        for query in ["Kerala service", "Kerala product", "Kerala delivery", "Kerala where"]:
            for submission in india.search(query, limit=25, time_filter="month"):
                if submission.id in seen_ids:
                    continue
                body = submission.selftext or ""
                if not _is_kerala_relevant(f"{submission.title} {body}"):
                    continue
                if not pre_filter_post(submission.title, body):
                    continue
                seen_ids.add(submission.id)
                posts.append(_make_post(submission, "india"))
    except Exception as exc:
        print(f"[scanner] Skipping r/india search: {exc}")

    return posts
