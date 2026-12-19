# Editor reports queue

How a "Not correct" report reaches Turtle:

1. In the editor, tick **Not correct**, write what is wrong, press
   **⚑ Send report to Turtle**.
2. GitHub opens with the report filled in as a new issue titled
   `[Admin report] <page> - N not correct`. Press **Submit new issue**
   (your own GitHub login - no token lives in the editor page, because
   anything in a static page can be copied by anyone).
3. Turtle checks every 15 minutes (`admin/check_reports.py`, run by a
   scheduled job) for new `[Admin report]` issues opened by
   Codeshifter-git, then fixes in experiments or asks in chat.

The experiments repo is public, so report issues are public. No private
info in reports.

Fallback: drop an exported feedback `.md` file in this folder and the
same check picks it up. `README.md` itself is ignored.
