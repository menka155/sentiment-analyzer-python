"""Command-line interface."""
import argparse
import csv
import sys

import config
import processor
import visualizer
from analyzer import SentimentAnalyzer


def build_parser():
    parser = argparse.ArgumentParser(description="Offline sentiment analyzer.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("-t", "--text", help="analyze one review")
    source.add_argument("-p", "--paste", action="store_true",
                        help="paste reviews, one per line; blank line to finish")
    source.add_argument("-f", "--file", help="analyze a .txt or .csv file")
    source.add_argument("-d", "--demo", action="store_true", help="built-in samples")
    source.add_argument("-w", "--web", action="store_true",
                        help="open the web page in your browser")
    parser.add_argument("-e", "--engine", default="auto",
                        choices=["auto", "lexicon", "transformers"])
    parser.add_argument("-c", "--chart", action="store_true", help="save a PNG chart")
    parser.add_argument("--host", default=config.WEB_HOST, help="web host (with --web)")
    parser.add_argument("--port", type=int, default=config.WEB_PORT,
                        help="web port (with --web)")
    parser.add_argument("--no-browser", action="store_true",
                        help="with --web: do not open the browser automatically")
    return parser


def read_pasted():
    print("Paste reviews, one per line. Press Enter on an empty line to finish.")
    lines = []
    for line in sys.stdin:
        if not line.strip():
            break
        lines.append(line)
    return lines


def run(argv=None):
    args = build_parser().parse_args(argv)
    if args.web:
        import server  # imported here so the CLI stays light
        return server.serve(args.engine, args.host, args.port, not args.no_browser)
    try:
        if args.text is not None:
            texts = [args.text]
        elif args.file:
            texts = processor.load_file(args.file)
        elif args.paste:
            texts = read_pasted()
        else:
            texts = config.SAMPLE_REVIEWS
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    analyzer = SentimentAnalyzer(args.engine)
    results = processor.analyze_batch(analyzer, texts)
    if not results:
        print("No reviews to analyze.", file=sys.stderr)
        return 1

    summary = processor.summarize(results)
    if args.text is not None:
        print(f"[{analyzer.engine}] {visualizer.format_result(results[0])}")
    else:
        print(visualizer.format_report(results, summary, analyzer.engine))
    if args.chart:
        print(visualizer.save_chart(summary))
    return 0
