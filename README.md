# Alfred Prompt Optimizer

An Alfred workflow that turns rough prompt ideas into clear, precise prompts ready to paste into Claude, ChatGPT, or any AI assistant.

Type your rough idea, press Enter — the optimized prompt is copied to your clipboard.

## Features

- Rewrites rough, conversational input into well-structured prompts
- Copies the result directly to your clipboard via `pbcopy`
- Press `⌘V` to paste into any chat interface or terminal
- `⌘↩` to preview the result before closing Alfred
- Four optional styles selectable per query: `detailed`, `concise`, `structured`, `cot`

## Styles

Prefix your query with any of these keywords to change how the prompt is rewritten:

| Prefix | Effect |
|--------|--------|
| *(none)* | Balanced — clear and specific, no added structure |
| `detailed` | Expands with context, examples, and explicit constraints |
| `concise` | Cuts to the minimum words needed to express the task |
| `structured` | Adds labeled sections and numbered steps |
| `cot` | Instructs the model to reason step by step before answering |

## Requirements

- [Alfred](https://www.alfredapp.com/) with a Powerpack license
- Python 3 (pre-installed on macOS)
- An [OpenAI API key](https://platform.openai.com/)

## Installation

1. Download `dist/Prompt-Optimizer.alfredworkflow`
2. Double-click it to import into Alfred
3. Enter your OpenAI API key when prompted

No additional dependencies — the workflow uses only Python's built-in `urllib` and `json`.

## Usage

1. Open Alfred and type your trigger keyword (default: `po`) followed by your rough prompt idea
2. Press `↩` to optimize — the result is copied to your clipboard
3. Press `⌘V` to paste into your chat or terminal
4. Press `⌘↩` to preview the result in a dialog first

**Examples:**

```
po explain how promises work in javascript
po detailed write a function that parses csv files and handles missing values
po concise summarize this article and pull out the key stats
po cot should i use postgres or mongodb for this use case
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | *(required)* | Your OpenAI API key |
| `KEYWORD` | `po` | Alfred trigger keyword |

Variables are set in Alfred → Workflows → Prompt Optimizer → `[x]`.

## Building from source

```bash
plutil -lint workflow/info.plist
rm -f dist/Prompt-Optimizer.alfredworkflow
cd workflow && zip -rq ../dist/Prompt-Optimizer.alfredworkflow . --exclude "*.DS_Store"
```
