"""Local web interface: a tiny standard-library HTTP server (no Flask needed)."""
import json
import re
import sys
import threading
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import config
import processor
from analyzer import SentimentAnalyzer, label_for

PAGE = Path(__file__).with_name("static") / "index.html"
MAX_BODY = 3_000_000  # bytes


def signal_words(text):
    """Lexicon words found in the text, with the sign the scorer actually used."""
    tokens = re.findall(r"[a-z']+", text.lower().replace("\u2019", "'"))
    seen, found = set(), []
    for i, token in enumerate(tokens):
        score = config.LEXICON.get(token)
        if score is None or token in seen:
            continue
        seen.add(token)
        if config.NEGATORS.intersection(tokens[max(0, i - 3):i]):
            score *= -0.75  # "not bad" counts as positive, same as the analyzer
        found.append({"word": token, "score": score})
    return found


def result_to_dict(result):
    data = asdict(result)
    data["words"] = signal_words(result.text)
    return data


def build_response(analyzer, texts):
    results = processor.analyze_batch(analyzer, texts)
    summary = processor.summarize(results)
    summary["overall"] = label_for(summary["average"], config.LEXICON_THRESHOLD)
    summary["top_positive"] = [result_to_dict(r) for r in summary["top_positive"]]
    summary["top_negative"] = [result_to_dict(r) for r in summary["top_negative"]]
    return {
        "engine": analyzer.engine,
        "results": [result_to_dict(r) for r in results],
        "summary": summary,
    }


def make_handler(analyzer):
    lock = threading.Lock()  # one analysis at a time keeps model use safe

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep the terminal quiet
            pass

        def _send(self, status, body, content_type="application/json; charset=utf-8"):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _json_body(self):
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BODY:
                raise ValueError("Request is empty or too large.")
            try:
                data = json.loads(self.rfile.read(length))
            except json.JSONDecodeError:
                raise ValueError("Request was not valid JSON.")
            if not isinstance(data, dict):
                raise ValueError("Request must be a JSON object.")
            return data

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/info":
                self._send(200, {"engine": analyzer.engine,
                                 "samples": config.SAMPLE_REVIEWS})
            else:
                self._send(404, {"error": "Not found."})

        def do_POST(self):
            path = self.path.split("?")[0]
            try:
                data = self._json_body()
                if path == "/api/analyze":
                    text = data.get("text")
                    if not isinstance(text, str):
                        raise ValueError("Send the reviews as a 'text' string.")
                    texts = [line for line in text.splitlines() if line.strip()]
                    if len(texts) > config.MAX_REVIEWS:
                        raise ValueError(f"Too many reviews (limit {config.MAX_REVIEWS}).")
                    with lock:
                        self._send(200, build_response(analyzer, texts))
                elif path == "/api/parse":
                    name, content = data.get("filename", ""), data.get("content")
                    if not isinstance(name, str) or not isinstance(content, str):
                        raise ValueError("Send 'filename' and 'content' as strings.")
                    reviews = [processor.clean(t)
                               for t in processor.parse_content(content, Path(name).suffix)]
                    self._send(200, {"reviews": [r for r in reviews if r]})
                else:
                    self._send(404, {"error": "Not found."})
            except ValueError as error:  # includes csv.Error
                self._send(400, {"error": str(error)})
            except Exception as error:  # never crash the server
                self._send(500, {"error": f"Something went wrong: {error}"})

    return Handler


def serve(engine="auto", host=config.WEB_HOST, port=config.WEB_PORT, open_browser=True):
    analyzer = SentimentAnalyzer(engine)
    httpd = None
    for candidate in range(port, port + 10):  # next free port if busy
        try:
            httpd = ThreadingHTTPServer((host, candidate), make_handler(analyzer))
            break
        except OSError:
            continue
    if httpd is None:
        print(f"Error: ports {port}-{port + 9} are all busy. Try --port 9000.",
              file=sys.stderr)
        return 1

    shown_host = "localhost" if host in ("127.0.0.1", "0.0.0.0") else host
    url = f"http://{shown_host}:{httpd.server_address[1]}"
    print(f"Sentiment analyzer is running ({analyzer.engine} engine)")
    print(f"Open {url} in your browser. Press Ctrl+C to stop.")
    if host == "0.0.0.0":
        print("Other devices on your Wi-Fi can open this page using this computer's IP address.")
    if open_browser:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        httpd.server_close()
    return 0
