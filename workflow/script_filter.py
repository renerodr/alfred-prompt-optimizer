#!/usr/bin/python3
import sys
import json

STYLES = ["detailed", "concise", "structured", "cot"]

STYLE_DESCRIPTIONS = {
    "detailed":    "Expanded with rich context, examples, and constraints",
    "concise":     "Minimal — tight, direct, no filler",
    "structured":  "Numbered steps, clear sections, explicit output format",
    "cot":         "Chain-of-thought — instructs the model to reason step by step",
}

query = " ".join(sys.argv[1:]).strip()
words = query.split()
first = words[0].lower() if words else ""

if not query:
    items = [{
        "title": "Type your prompt idea to optimize",
        "subtitle": "Prefix with a style: detailed / concise / structured / cot",
        "valid": False,
    }]

elif first in STYLES and len(words) == 1:
    items = [{
        "title": f"[{first.capitalize()}] — type your prompt idea after the style",
        "subtitle": STYLE_DESCRIPTIONS[first],
        "valid": False,
    }]

elif first in STYLES:
    message = " ".join(words[1:])
    items = [{
        "title": f"Optimize Prompt [{first.capitalize()}]",
        "subtitle": message,
        "arg": query,
        "valid": True,
    }]

else:
    items = [
        {
            "title": "Optimize Prompt",
            "subtitle": query,
            "arg": query,
            "valid": True,
        }
    ]
    for style in STYLES:
        items.append({
            "title": f"Optimize Prompt [{style.capitalize()}]",
            "subtitle": STYLE_DESCRIPTIONS[style],
            "arg": f"{style} {query}",
            "valid": True,
        })

print(json.dumps({"items": items}))
