# Review Mood: offline sentiment analyzer

Paste reviews, click **Analyze**, and see whether they are positive, neutral or negative.
Runs 100% on your computer: no API keys, no paid services, no internet needed.

![Review Mood web page](docs/screenshot.png)

## Features

- Classifies text as **POSITIVE**, **NEUTRAL** or **NEGATIVE** with a polarity score (-1 to +1) and confidence
- Web page with an animated mood strip, breakdown, top positive and negative reviews, and the words that moved each score
- Command line: one review, pasted lines, or a `.txt` / `.csv` file
- Works with only the Python standard library
- Uses a Hugging Face model if one is already downloaded; otherwise falls back to a built-in rule-based lexicon, so it never crashes
- Understands negation ("not bad"), intensifiers ("very good") and "but" clauses

## Quick start

Requires Python 3.8 or newer.

```bash
git clone https://github.com/YOUR-USERNAME/review-mood.git
cd review-mood
python main.py --web
```

Your browser opens at http://localhost:8000. Press `Ctrl+C` to stop.

## Command line

```bash
python main.py                          # demo with built-in sample reviews
python main.py -t "Great phone!"        # one review
python main.py -p                       # paste reviews, empty line to finish
python main.py -f sample_reviews.csv    # .txt (one per line) or .csv file
python main.py -d -c                    # also save sentiment_chart.png (needs matplotlib)
```

CSV files need a column named `review`, `text`, `comment`, `content` or `feedback`.

Web options: `--port 9000`, `--no-browser`, `--host 0.0.0.0` (open from a phone on the same Wi-Fi).

## Optional: better accuracy

```bash
pip install transformers torch matplotlib
```

The app only uses models that are already on your machine (it never downloads anything itself).
If the model or library is missing it switches to the lexicon engine automatically.
Choose an engine with `-e auto | lexicon | transformers`.

## Project layout

| File | Purpose |
| --- | --- |
| `config.py` | Settings, thresholds, lexicon, sample reviews |
| `analyzer.py` | Sentiment engine (transformers with lexicon fallback) |
| `processor.py` | Cleaning, file loading, summary statistics |
| `visualizer.py` | Terminal report and optional PNG chart |
| `cli.py` | Command-line interface |
| `main.py` | Entry point |
| `server.py` | Local web server (standard library only) |
| `static/index.html` | The web page |
| `tests/` | Unit tests |

## Tests

```bash
python -m unittest discover -s tests -v
```

## Limitations

The lexicon engine is simple and English-only. It can miss sarcasm and words that are not in
`config.LEXICON`; add your own words there to improve it.

## License

MIT, see [LICENSE](LICENSE).
