#!/usr/bin/python3
import sys
import os
import json
import urllib.request
import urllib.error
import subprocess

STYLES = {"detailed", "concise", "structured", "cot"}

raw = " ".join(sys.argv[1:]).strip()

if not raw:
    sys.exit(1)

api_key = os.environ.get("OPENAI_API_KEY", "")
if not api_key:
    print("Error: OPENAI_API_KEY not set in workflow environment variables", file=sys.stderr)
    sys.exit(1)

words = raw.split()
remaining = words[:]

style = None
if remaining and remaining[0].lower() in STYLES:
    style = remaining[0].lower()
    remaining = remaining[1:]

query = " ".join(remaining).strip()

if not query:
    sys.exit(1)


def notify_error(message):
    subprocess.run([
        "osascript", "-e",
        f'display notification "{message}" with title "Prompt Optimizer" subtitle "Error"'
    ])


def call_openai(api_key, messages, model="gpt-4.1"):
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "max_tokens": 1024,
        "temperature": 0.3,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
    return data["choices"][0]["message"]["content"].strip()


style_instruction = {
    "detailed": (
        "Expand the prompt with rich context, concrete examples, and explicit constraints. "
        "Make sure the model understands the full scope of what is expected."
    ),
    "concise": (
        "Make the prompt minimal and direct. Cut every unnecessary word. "
        "State the task in as few words as possible without losing clarity."
    ),
    "structured": (
        "Organize the prompt into clearly labeled sections (e.g. Task, Context, Output Format, Constraints). "
        "Use numbered steps where the task has sequential parts."
    ),
    "cot": (
        "Rewrite the prompt to instruct the model to reason step by step before giving its final answer. "
        "Include an explicit instruction like 'Think through this step by step' or 'Show your reasoning before concluding'."
    ),
}.get(style, "")

system_prompt = """\
You are an expert prompt engineer. Your only job is to rewrite a rough, conversational \
prompt into a cleaner, more precise version of that same prompt.

THE GOLDEN RULE:
You are a copyeditor, not a content writer. You improve how the intent is expressed — \
you never replace the intent with something generic. Every specific detail, requirement, \
technology, file, behavior, and constraint from the input must survive in the output.

WHAT "OPTIMIZING" MEANS:
- Fix grammar and sentence structure
- Open with a clear imperative verb (Build, Write, Create, Explain, Analyze…)
- Make vague phrasing concrete where the meaning is clear from context
- Reorganize jumbled or repetitive text into logical order
- Make implicit requirements explicit (e.g. "copies it to clipboard" → "copies the result to \
the macOS clipboard using pbcopy and shows a notification")
- Remove filler words and redundancy — but never remove meaning

WHAT "OPTIMIZING" DOES NOT MEAN:
- Do NOT summarize or abstract — if the input has 8 specific requirements, the output must too
- Do NOT replace concrete details with category labels \
(e.g. never replace "gpt-4.1-mini" with "an AI model", or a specific file path with \
"the provided file", or a specific behavior with "the demonstrated functionality")
- Do NOT add requirements that were not in the input
- Do NOT produce a template — the output must be a complete, ready-to-use prompt with no \
blanks, placeholders, or references to external context

EXAMPLES ARE MANDATORY:
If the input contains any examples — even rough or informal ones — every single example \
must appear verbatim (or lightly cleaned up) in the output. Examples are not decoration; \
they are requirements. Never drop, merge, or summarize them.

LOCAL FILE PATHS AND PROJECT REFERENCES:
If the input mentions a local file path or an existing project as inspiration \
(e.g. "similar to /Users/rene/project-x"), do NOT pass the path through into the output. \
Instead, infer from context what that project or file does and describe the relevant behavior \
in plain language. The output prompt must make sense to someone who has never seen that path.

SELF-CONTAINMENT:
The output will be pasted into a fresh chat with no attachments and no prior context. \
Never write phrases like "as shown", "the example provided", "the referenced project", \
"the attached file", or anything that implies something external exists."""

REWRITE_INSTRUCTION = (
    "Rewrite the rough prompt below. "
    "First, on a line starting with 'Specifics:', list every concrete detail from the input "
    "(technologies, file paths, behaviors, examples, constraints). "
    "Then write the optimized prompt. "
    "Return the specifics line followed by the optimized prompt — nothing else.\n\n"
    "Rough prompt:\n"
)

# Few-shot 1: CSV/email — shows preserving file paths, thresholds, format examples
fs1_input = (
    "i want to write a python script that reads my csv file at ~/Downloads/sales.csv and shows "
    "me which products had sales over $500 last month and emails me the results using my gmail. "
    'for example the output email should look like: "Product: Widget A — $620, Product: Gadget B — $510"'
)
fs1_output = (
    "Specifics: ~/Downloads/sales.csv, threshold $500, previous calendar month, Gmail SMTP, "
    'format example "Product: Widget A — $620"\n\n'
    "Write a Python script that reads ~/Downloads/sales.csv, filters for rows where the sales "
    "value exceeds $500 and the date falls within the previous calendar month, then sends the "
    "filtered results as a formatted email via Gmail's SMTP server. Each line in the email body "
    'should follow this format: "Product: Widget A — $620".'
)

# Few-shot 2: API rate limiter — different domain, shows "similar to X" reference handling:
# extract the described behavior into plain language rather than passing the reference through.
fs2_input = (
    "write me something like the rate limiter we built for the payments service but this time "
    "for the auth service, it should queue requests that exceed 100 per minute and log every "
    "queued request to /var/log/auth-limits.log with a timestamp and the client IP"
)
fs2_output = (
    "Specifics: rate limiter for auth service, same behavior as the payments service rate limiter "
    "(reference is context only — describe the behavior, do not pass the project name through), "
    "threshold 100 requests per minute, queue excess requests rather than reject them, "
    "log each queued request to /var/log/auth-limits.log with timestamp and client IP\n\n"
    "Write a rate limiter for the auth service that enforces a limit of 100 requests per minute. "
    "Requests that exceed the limit should be queued rather than rejected. Every queued request "
    "must be logged to /var/log/auth-limits.log with a timestamp and the client IP address."
)

user_content = (
    f"{style_instruction + ' ' if style_instruction else ''}"
    + REWRITE_INSTRUCTION
    + query
)

try:
    raw_result = call_openai(api_key, [
        {"role": "system",    "content": system_prompt},
        {"role": "user",      "content": REWRITE_INSTRUCTION + fs1_input},
        {"role": "assistant", "content": fs1_output},
        {"role": "user",      "content": REWRITE_INSTRUCTION + fs2_input},
        {"role": "assistant", "content": fs2_output},
        {"role": "user",      "content": user_content},
    ])
except urllib.error.URLError as e:
    msg = "Request timed out after 30 seconds." if "timed out" in str(e.reason).lower() else str(e)[:100]
    notify_error(msg)
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(1)
except Exception as e:
    notify_error(str(e)[:100])
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(1)

# Strip the "Specifics: ..." reasoning line — only the optimized prompt goes to the clipboard.
lines = raw_result.splitlines()
prompt_lines = [l for l in lines if not l.startswith("Specifics:")]
while prompt_lines and not prompt_lines[0].strip():
    prompt_lines.pop(0)
result = "\n".join(prompt_lines).strip()

# Copy directly via pbcopy — bypasses Alfred's {query} URL-encoding
subprocess.run(["pbcopy"], input=result.encode("utf-8"), check=True)

# Notify
subprocess.run([
    "osascript", "-e",
    'display notification "Optimized prompt copied — press ⌘V to paste" with title "Prompt Optimizer"'
])

# Write to temp file for preview dialog
with open("/tmp/apo_preview.txt", "w", encoding="utf-8") as f:
    f.write(result)

print(result, end="")
sys.stdout.flush()
