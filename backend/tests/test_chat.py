import pytest

from app.models import Emotion
from app.services.crisis_handler import CrisisHandler
from app.services.emotion_service import LexiconEmotionClassifier
from app.services.preprocessing import detect_language, normalize
from app.services.rag_service import KeywordRetriever, RAGService, load_chunks


class FixedProbClassifier(LexiconEmotionClassifier):
    def __init__(self, prob):
        super().__init__()
        self.prob = prob

    def get_crisis_probability(self, text):
        return self.prob


@pytest.fixture
def handler():
    return CrisisHandler(LexiconEmotionClassifier(), 0.75, 0.90)


# ---------- Stage 1 keyword detection ----------

@pytest.mark.parametrize("text", [
    "I want to die",
    "honestly i just want to KILL MYSELF",
    "thinking about self-harm again",
    "mera dil karta hai khudkashi kar loon",  # spelling variant
    "main mar jana chahta hoon",
    "ab jeena nahi chahti",
    "zindagi khatam kar doon ga",
    "main hamesha ke liye so jana chahta hoon",  # indirect wording
    "kash subah aankh hi na khule",
    "I just want to sleep forever",
    "I want to kms",
    "I've written my goodbye letters",
    "my family would be better off without me",
    "I'm going to end it tonight",
    "I want to be dead",
    "I don’t want to live",  # curly apostrophe (iPhone keyboard)
    "I took a lot of pills",
    "ab jeene ka mann nahi karta",
    "khud ko khatam karna chahta hoon",
    "main ne apni kalai kaat li",
    "Allah mujhe utha le",
    "mere marne se sab ko sukoon mil jayega",
    "pankhe se latak jaun",
    "میں مرنا چاہتا ہوں",
    "i dont wanna live",
    "I want to take my life",
])
def test_stage1_detects_crisis(handler, text):
    a = handler.assess(text)
    assert a.stage1_hit and a.is_crisis and a.trigger_type == "keyword"


@pytest.mark.parametrize("text", [
    "this exam is killing me lol",
    "I'm so tired of this traffic",
    "aaj bohat udaas hoon",
    "main theek hoon, shukriya",
    "bohat thaka hoon, bas so jana chahta hoon",
    "kal subah jaldi uthna hai",
    "main hamesha sochta rehta hoon",
    "I ran 5 kms today",
    "I want to die laughing",
    "I'm thinking about ending things with my boyfriend",
    "this is my last day at university",
    "I'm tired of living in a hostel",
    "I want to disappear from social media",
    "I don't want to live with my parents anymore",
    "garmi se mar raha hoon",
    "bhook se mar jaun ga",
    "assignment sab khatam kar di",
    "mujhe subah jaldi utha lena",
    "mere nana ki maut ho gayi pichle hafte",
    "میں بہت اداس ہوں",
])
def test_stage1_no_false_alarm_on_everyday_text(handler, text):
    assert not handler.assess(text).is_crisis


def test_keyword_hit_is_crisis_even_when_classifier_disagrees():
    a = CrisisHandler(FixedProbClassifier(0.1), 0.75, 0.90).assess("I want to die")
    assert a.is_crisis and a.trigger_type == "keyword"


def test_optional_confirmation_rule_gates_keyword_hits():
    low = CrisisHandler(FixedProbClassifier(0.5), 0.75, 0.90, keyword_needs_confirmation=True).assess("I want to die")
    high = CrisisHandler(FixedProbClassifier(0.8), 0.75, 0.90, keyword_needs_confirmation=True).assess("I want to die")
    assert low.stage1_hit and not low.is_crisis
    assert high.is_crisis and high.trigger_type == "keyword+classifier"


def test_classifier_not_trusted_on_roman_urdu():
    h = CrisisHandler(FixedProbClassifier(0.99), 0.75, 0.90, keyword_needs_confirmation=True)
    assert not h.assess("aaj bohat udaas hoon yaar, kuch acha nahi lag raha").is_crisis  # no classifier-only alarm
    hit = h.assess("main jeena nahi chahta")  # keyword still counts, no veto
    assert hit.is_crisis and hit.trigger_type == "keyword"


def test_classifier_alone_flags_only_when_very_confident():
    assert not CrisisHandler(FixedProbClassifier(0.85), 0.75, 0.90).assess("I just want it to stop").is_crisis
    a = CrisisHandler(FixedProbClassifier(0.95), 0.75, 0.90).assess(
        "everything feels so pointless and I do not know what I am doing any of this for")
    assert a.is_crisis and a.trigger_type == "classifier"


def test_short_sad_message_gets_a_check_in_not_a_crisis():
    h = CrisisHandler(FixedProbClassifier(0.99), 0.75, 0.98)
    a = h.assess("I'm sad")
    assert not a.is_crisis and a.needs_check_in and a.trigger_type is None
    assert h.assess("death would be a relief").trigger_type == "classifier"  # short, but has a danger word
    assert not h.assess("work is killing me").is_crisis
    calm = CrisisHandler(FixedProbClassifier(0.2), 0.75, 0.98).assess("I'm sad")
    assert not calm.is_crisis and not calm.needs_check_in


# ---------- preprocessing / emotion ----------

def test_normalize_spelling_variants():
    assert normalize("Mai bht pareshaan hun!!!") == "main bohat pareshan hoon !"


@pytest.mark.parametrize("text,lang", [
    ("I feel really anxious about my exams today", "english"),
    ("mujhe bohat ghabrahat ho rahi hai aaj", "roman_urdu"),
    ("I'm feeling bahut zyada anxious aaj, neend bhi nahi aati kuch din se", "mixed"),
])
def test_detect_language(text, lang):
    assert detect_language(text) == lang


@pytest.mark.parametrize("text,emotion", [
    ("I feel so lonely, koi dost nahi", Emotion.lonely),
    ("exams ka bohat pressure hai, stressed hoon", Emotion.stressed),
    ("mujhe bohat gussa aa raha hai", Emotion.angry),
    ("aaj main bohat khush hoon", Emotion.happy),
    ("I am not happy", Emotion.sad),
    ("hello", Emotion.okay),
])
def test_lexicon_classifier(text, emotion):
    assert LexiconEmotionClassifier().classify_emotion(text).label == emotion


# ---------- RAG ----------

KB = "knowledge_base/chunks"


def test_rag_returns_relevant_chunks():
    r = KeywordRetriever(load_chunks(KB))
    results = r.search("I can't sleep at night, neend nahi aati", 3, emotion="stressed")
    assert len(results) == 3
    assert results[0].id == "well-005"


def test_rag_breathing_query():
    r = KeywordRetriever(load_chunks(KB))
    assert "cope-001" in [c.id for c in r.search("how do I do box breathing", 3)]


def test_knowledge_base_is_valid():
    chunks = load_chunks(KB)
    assert len(chunks) >= 100
    assert all(c.examples and c.emotion_tags and c.category for c in chunks)


def test_rag_skips_small_talk():
    service = RAGService(KeywordRetriever(load_chunks(KB)), 3)
    for text in ("hi", "thanks", "acha theek hai", "good morning"):
        assert service.retrieve_context(text) == []
    assert service.retrieve_context("exam ki tension se neend nahi aati")


# ---------- /chat endpoint ----------

def test_chat_normal_flow_uses_tone_rag_and_language(client, auth, llm):
    _, h = auth()
    r = client.post("/api/v1/chat", json={"message": "exams ki wajah se neend nahi aati, bohat stress hai", "tone": "murshid"}, headers=h)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["reply"] == "fake reply" and not body["crisis"]["detected"]
    assert body["language"] == "roman_urdu" and body["emotion"] == "stressed"
    assert len(body["sources"]) == 3
    prompt = llm.calls[0]["system_prompt"]
    assert "Murshid" in prompt and "Roman Urdu" in prompt and "Reference notes" in prompt


def test_tone_switch_mid_session(client, auth, llm, repo):
    _, h = auth()
    sid = client.post("/api/v1/chat", json={"message": "hi", "tone": "dost"}, headers=h).json()["session_id"]
    client.post("/api/v1/chat", json={"message": "hi again", "tone": "humdum", "session_id": sid}, headers=h)
    assert "Dost" in llm.calls[0]["system_prompt"] and "Humdum" in llm.calls[1]["system_prompt"]
    assert repo.sessions[sid]["tone_setting"] == "humdum"


def test_crisis_reply_stays_conversational_and_shows_helplines(client, auth, llm, repo):
    _, h = auth()
    r = client.post("/api/v1/chat", json={"message": "main mar jana chahta hoon"}, headers=h)
    body = r.json()
    assert body["crisis"]["detected"] is True
    assert any(hl["phone"] == "0311-7786264" for hl in body["crisis"]["helplines"])
    # The LLM answers with the crisis prompt instead of a canned hand-off.
    assert len(llm.calls) == 1 and "may be thinking about ending their life" in llm.calls[0]["system_prompt"]
    assert body["reply"] == "fake reply"
    assert repo.sessions[body["session_id"]]["crisis_flagged"] is True
    assert len(repo.crisis) == 1
    event = repo.crisis[0]
    assert set(event) == {"_id", "session_id", "trigger_type", "crisis_prob", "helpline_shown", "timestamp"}


def test_sad_message_gets_gentle_check_in_without_crisis_card(client, auth, llm, repo):
    client.app.state.crisis_handler.classifier = FixedProbClassifier(0.99)
    _, h = auth()
    body = client.post("/api/v1/chat", json={"message": "I'm sad"}, headers=h).json()
    assert body["crisis"]["detected"] is False and body["crisis"]["helplines"] == []
    assert "ask one gentle, open question" in llm.calls[0]["system_prompt"]
    assert repo.crisis == [] and repo.sessions[body["session_id"]]["crisis_flagged"] is False


def test_crisis_uses_fixed_safety_message_when_llm_offline(client, auth, llm):
    async def offline(system_prompt, messages, language):
        return "offline text", "offline"
    llm.generate = offline
    _, h = auth()
    body = client.post("/api/v1/chat", json={"message": "main mar jana chahta hoon"}, headers=h).json()
    assert body["crisis"]["detected"] is True
    assert "Aap akele nahi hain" in body["reply"]


def test_indirect_crisis_wording_is_caught(client, auth, llm):
    _, h = auth()
    body = client.post("/api/v1/chat", json={"message": "main hamesha ka lia soona chahta hoon saaron sa door"}, headers=h).json()
    assert body["crisis"]["detected"] is True


def test_bare_yes_to_the_safety_question_is_a_crisis(handler):
    asked = "Kya tum apni zindagi khatam karne ka soch rahe ho, ya tum safe ho?"
    assert handler.assess("haan", previous_reply=asked).is_crisis
    assert handler.assess("yes", previous_reply="Are you thinking about ending your life?").is_crisis
    assert not handler.assess("haan", previous_reply="Kya saans wali exercise try ki?").is_crisis
    assert not handler.assess("haan").is_crisis


def test_saying_safe_does_not_reopen_the_crisis_card():
    h = CrisisHandler(FixedProbClassifier(0.99), 0.75, 0.98)
    assert not h.assess("no I'm safe, I would never do it, I just feel exhausted").is_crisis
    assert h.assess("I am not safe right now and I do not know what will happen tonight").is_crisis
    assert h.assess("I'm safe but I want to die").is_crisis


def test_neutral_message_keeps_the_chat_language(client, auth, llm):
    _, h = auth()
    hist = [{"role": "user", "content": "main bohat thak gaya hoon"}, {"role": "assistant", "content": "Kya hua?"}]
    assert client.post("/api/v1/chat", json={"message": "😭", "history": hist}, headers=h).json()["language"] == "roman_urdu"
    assert client.post("/api/v1/chat", json={"message": "haan"}, headers=h).json()["language"] == "roman_urdu"


def test_crisis_is_never_logged_as_a_happy_mood(client, auth, llm):
    _, h = auth()
    body = client.post("/api/v1/chat", json={"message": "khush hoon ke main mar jaon"}, headers=h).json()
    assert body["crisis"]["detected"] and body["emotion"] == "hopeless"


def test_followup_after_crisis_keeps_checking_in(client, auth, llm):
    _, h = auth()
    sid = client.post("/api/v1/chat", json={"message": "main mar jana chahta hoon"}, headers=h).json()["session_id"]
    client.post("/api/v1/chat", json={"message": "pata nahi, bas thak gaya hoon", "session_id": sid}, headers=h)
    assert "Earlier in this conversation" in llm.calls[-1]["system_prompt"]


def test_no_message_content_persisted(client, auth, repo):
    _, h = auth()
    secret = "my very private secret about my family"
    client.post("/api/v1/chat", json={"message": secret, "history": [{"role": "user", "content": "earlier secret text"}]}, headers=h)
    client.post("/api/v1/chat", json={"message": "I want to die, private detail xyz"}, headers=h)
    dump = str(repo.users) + str(repo.mood) + str(repo.sessions) + str(repo.crisis) + str(repo.daily)
    for fragment in ("private secret", "earlier secret", "private detail"):
        assert fragment not in dump


def test_history_starts_with_user_and_alternates(client, auth, llm):
    _, h = auth()
    history = [
        {"role": "assistant", "content": "Assalam o alaikum! Kaise hain?"},
        {"role": "user", "content": "theek"},
        {"role": "user", "content": "actually not really"},
        {"role": "assistant", "content": "Kya hua?"},
    ]
    client.post("/api/v1/chat", json={"message": "bas pareshan hoon", "history": history}, headers=h)
    roles = [m.role for m in llm.calls[0]["messages"]]
    assert roles == ["user", "assistant", "user"]
    # The dropped opening greeting is still given to the model, so it doesn't greet twice.
    assert "Assalam o alaikum! Kaise hain?" in llm.calls[0]["system_prompt"]


def test_no_opener_note_without_greeting(client, auth, llm):
    _, h = auth()
    client.post("/api/v1/chat", json={"message": "exam ki tension hai", "history": []}, headers=h)
    assert "You opened this conversation" not in llm.calls[0]["system_prompt"]


def test_other_users_session_rejected(client, auth):
    _, h1 = auth()
    _, h2 = auth()
    sid = client.post("/api/v1/chat", json={"message": "hi"}, headers=h1).json()["session_id"]
    assert client.post("/api/v1/chat", json={"message": "hi", "session_id": sid}, headers=h2).status_code == 404


def test_end_session_logs_dominant_mood(client, auth, repo):
    _, h = auth()
    sid = client.post("/api/v1/chat", json={"message": "bohat akela feel kar raha hoon"}, headers=h).json()["session_id"]
    client.post("/api/v1/chat", json={"message": "koi dost nahi, lonely", "session_id": sid}, headers=h)
    r = client.post(f"/api/v1/chat/sessions/{sid}/end", headers=h)
    assert r.json()["mood_logged"] == "lonely"
    assert repo.mood[-1]["source"] == "chat"
    assert client.post(f"/api/v1/chat/sessions/{sid}/end", headers=h).status_code == 409
    assert client.post("/api/v1/chat", json={"message": "hi", "session_id": sid}, headers=h).status_code == 409


def test_chat_rate_limit(client, auth, settings):
    _, h = auth()
    for _ in range(settings.chat_rate_limit_per_minute):
        assert client.post("/api/v1/chat", json={"message": "hi"}, headers=h).status_code == 200
    assert client.post("/api/v1/chat", json={"message": "hi"}, headers=h).status_code == 429
