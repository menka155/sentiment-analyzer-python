"""Settings, lexicon and sample reviews."""

LABELS = ("POSITIVE", "NEUTRAL", "NEGATIVE")

# Polarity runs from -1 to +1
LEXICON_THRESHOLD = 0.20   # |polarity| below this is NEUTRAL
MODEL_THRESHOLD = 0.60     # the model is binary, so weak results are NEUTRAL
MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"

# Web interface
WEB_HOST = "127.0.0.1"   # use 0.0.0.0 to open it from other devices on your Wi-Fi
WEB_PORT = 8000
MAX_REVIEWS = 2000      # per request, keeps the page fast


def _words(score, text):
    return {word: score for word in text.split()}


LEXICON = {
    **_words(3.0, "amazing awesome excellent outstanding fantastic superb perfect "
                  "brilliant love loved loves wonderful exceptional flawless best"),
    **_words(2.0, "good great happy enjoy enjoyed impressed recommend beautiful "
                  "reliable comfortable helpful friendly delicious pleased sturdy"),
    **_words(1.0, "like liked nice fine decent fast easy smooth clean solid works worth"),
    **_words(-1.0, "slow noisy pricey expensive average mediocre issue issues problem "
                   "problems flimsy confusing late"),
    **_words(-2.0, "bad poor disappointed disappointing broke broken faulty rude "
                   "annoying unreliable defective waste crashes crashed dirty"),
    **_words(-3.0, "terrible awful horrible worst hate hated useless garbage scam "
                   "disgusting dreadful"),
}

NEGATORS = set("not no never nothing hardly barely without isn't wasn't aren't weren't "
               "don't doesn't didn't can't cannot couldn't won't wouldn't".split())

INTENSIFIERS = {"very": 1.3, "really": 1.3, "so": 1.2, "extremely": 1.5,
                "absolutely": 1.5, "totally": 1.3, "too": 1.2,
                "slightly": 0.6, "somewhat": 0.7}

SAMPLE_REVIEWS = [
    "Absolutely love this phone, the camera is amazing!",
    "Terrible service. The staff were rude and the food was awful.",
    "The package arrived on Tuesday.",
    "Not bad at all, works fine for the price.",
    "The battery is not good and charging is very slow.",
    "Great design, but it broke after two days. Very disappointed.",
    "Excellent quality and super easy to set up. Highly recommend!",
    "It's a chair. It has four legs.",
]
