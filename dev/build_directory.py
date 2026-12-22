"""Build directory/, the Markdown and JSON copy of context-health for a plugin directory that takes no scripts.

Run: python dev/build_directory.py           rebuild it
     python dev/build_directory.py --check   name each file of it that is behind

directory_copy.py does the work. Here is what this repository sets for itself.
"""
import sys

from directory_copy import Copy

NOTE = """# context-health (directory edition)

The skill and its research notes only. The single-file tool (`ctxhealth.py`),
the hooks, the status line and the tests live in the full repository:
https://github.com/m4bwav/context-health. Where the skill runs `ctxhealth.py`,
clone that repository (or download its release zip) and run it from there;
without it the skill can only estimate context size by hand.

"""
DESCRIPTION = (
    "Cross-agent context health: warns when a session's context is large enough to degrade the running model, "
    "using research-derived per-model bands that refresh themselves (evergreen). The measuring script, hooks and "
    "status line are in the GitHub repository."
)

if __name__ == "__main__":
    sys.exit(Copy(NOTE, DESCRIPTION, branch="master").main(sys.argv[1:]))
