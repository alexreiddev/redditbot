import math
from .scanner import RedditPost


def score_opportunity(
    claude_confidence: int,
    upvotes: int,
    num_comments: int,
    signal_phrase_count: int,
) -> float:
    engagement_score = min(math.log1p(max(upvotes, 0)) * 6, 25)
    comment_score = min(math.log1p(max(num_comments, 0)) * 4, 20)
    signal_score = min(signal_phrase_count * 2, 10)
    total = claude_confidence * 0.45 + engagement_score + comment_score + signal_score
    return round(min(total, 100), 1)


def score_post(post: RedditPost, analysis: dict) -> float:
    if not analysis.get("is_opportunity"):
        return 0.0
    return score_opportunity(
        claude_confidence=analysis.get("confidence", 0),
        upvotes=post.score,
        num_comments=post.num_comments,
        signal_phrase_count=post.signal_phrase_count,
    )
