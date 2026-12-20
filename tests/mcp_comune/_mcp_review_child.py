# SPDX-License-Identifier: GPL-3.0-or-later
"""A stand-in for the kit's review window: python -m _mcp_review_child, the review on stdin.

The answer is the review's title: yes, session, no; "late" answers after the time is up."""
import json
import sys
import time

import _setup

review = _setup.shared("app.mcp_review")


def main():
    shown = review.Review.from_payload(json.load(sys.stdin)["review"])
    if shown.title == "late":
        time.sleep(shown.seconds + 30)
    print(shown.title)


if __name__ == "__main__":
    main()
