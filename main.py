#!/usr/bin/env python3
"""Kerala Reddit Business Opportunity Scanner.

Usage:
    python main.py [--limit N] [--min-score N] [--output FILE]
                   [--subreddits r1 r2 ...] [--no-cache]
"""
import argparse
import os
import sys
from dotenv import load_dotenv

load_dotenv()


def _check_env() -> None:
    missing = [k for k in ("REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET",
                            "REDDIT_USER_AGENT", "ANTHROPIC_API_KEY")
               if not os.environ.get(k)]
    if missing:
        print(f"Missing environment variables: {', '.join(missing)}")
        print("Copy .env.example to .env and fill in your credentials.")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan Reddit for Kerala business opportunities")
    parser.add_argument("--limit", type=int, default=50,
                        help="Posts per subreddit per feed (default: 50)")
    parser.add_argument("--min-score", type=float, default=40.0,
                        help="Minimum opportunity score to display (default: 40)")
    parser.add_argument("--output", type=str, default=None,
                        help="Custom JSON output file path")
    parser.add_argument("--subreddits", nargs="+", default=None,
                        help="Override default subreddit list")
    parser.add_argument("--no-cache", action="store_true",
                        help="Re-analyze posts even if already in database")
    args = parser.parse_args()

    _check_env()

    from redditbot.scanner import create_reddit_client, scan_subreddits
    from redditbot.analyzer import analyze_post
    from redditbot.scorer import score_post
    from redditbot.storage import init_db, is_already_scanned, save_result, get_top_opportunities
    from redditbot.reporter import print_table, save_json, print_summary

    print("Initializing...")
    conn = init_db()
    reddit = create_reddit_client()

    print(f"Scanning subreddits (limit={args.limit})...")
    posts = scan_subreddits(reddit, subreddits=args.subreddits, limit=args.limit)
    print(f"Found {len(posts)} candidate posts after pre-filtering.")

    analyzed = 0
    skipped = 0
    opportunities_found = 0

    for post in posts:
        if not args.no_cache and is_already_scanned(conn, post.post_id):
            skipped += 1
            continue

        analysis = analyze_post(post)
        opp_score = score_post(post, analysis)
        analyzed += 1

        save_result(
            conn,
            post_id=post.post_id,
            subreddit=post.subreddit,
            title=post.title,
            url=post.url,
            reddit_score=post.score,
            num_comments=post.num_comments,
            opportunity_score=opp_score,
            analysis=analysis,
        )

        if analysis.get("is_opportunity"):
            opportunities_found += 1

        if analyzed % 10 == 0:
            print(f"  Analyzed {analyzed} posts...")

    print(f"Done. Analyzed {analyzed} new posts, skipped {skipped} (already in DB).")

    top = get_top_opportunities(conn, limit=50)
    top_score = top[0]["opportunity_score"] if top else 0.0

    print_summary(
        total_scanned=analyzed + skipped,
        total_found=opportunities_found,
        top_score=top_score,
    )
    print_table(top, min_score=args.min_score)

    saved_path = save_json(
        [o for o in top if o.get("opportunity_score", 0) >= args.min_score],
        output_path=args.output,
    )
    print(f"Results saved to: {saved_path}")


if __name__ == "__main__":
    main()
