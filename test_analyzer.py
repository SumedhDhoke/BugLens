
from analyzer import analyze_bug

sample_report = """
The application crashes whenever a user clicks
the login button.

It works correctly for a single user, but when
multiple users try to log in simultaneously,
some users receive a 500 Internal Server Error.

The issue started after the latest deployment.
"""

try:
    result = analyze_bug(sample_report)

    print("\n========== BUG ANALYSIS ==========\n")

    print("Title:", result.title)
    print("Category:", result.category)
    print("Severity:", result.severity)
    print("Priority:", result.priority)

    print("\nSummary:")
    print(result.summary)

    print("\nPossible Root Causes:")
    for item in result.root_cause_hypotheses:
        print("-", item)

    print("\nReproduction Steps:")
    for item in result.reproduction_steps:
        print("-", item)

    print("\nDebugging Suggestions:")
    for item in result.debugging_suggestions:
        print("-", item)

    print("\nMissing Information:")
    for item in result.missing_information:
        print("-", item)

    print("\nConfidence:", result.confidence, "/ 5")

except Exception as error:
    print("Error:", error)