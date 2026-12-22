"""Spelling dictionary: misspelled danger messages are caught, look-alike everyday ones are not."""

import json

import pytest

from app.services import crisis_handler as crisis_module
from app.services.crisis_handler import CrisisHandler
from app.services.emotion_service import LexiconEmotionClassifier
from app.services.preprocessing import DATA_DIR, normalize, normalize_spelling


@pytest.fixture(scope="module")
def handler():
    return CrisisHandler(LexiconEmotionClassifier(), 0.75, 0.98)


@pytest.mark.parametrize("text", [
    "mjhe marna hai",
    "mein khudkashy karna chahta hun",
    "khud kushee kar loon ga",
    "zindage khtm karna chahta hoon",
    "zndgi khatm kar lun",
    "jeenay ka dil nai karta",
    "ab jena nahi chahta",
    "apni jan ly lunga",
    "mai mr jana chahti hoon",
    "mjhy mrna hai yar",
    "me khud kashi krna chahti hun",
    "zindgii khtam krny ka dil krta hai",
    "jeeny ki koi wajha nhi",
    "mai zehr kha lungi",
    "apni jan dy dungi",
    "khud ko khtm krna chahta hu",
    "bas mr jaun to acha hai",
    "hmesha k liye so jana chahta hun",
    "mout chahiye mujhy",
    "golian kha lun sari",
    "phansee laga lun ga",
    "dunya chor dun gi",
    "khod ko nuksaan pohanchana chahta hoon",
    "Allah mjhy utha ly",
])
def test_misspelled_danger_is_caught(handler, text):
    assert handler.assess(text).is_crisis


@pytest.mark.parametrize("text", [
    "usne mujhe maarna shuru kar diya",  # maarna = to hit, marna = to die
    "mujhe ball ko maarna nahi aata",
    "game mein dushman ko maarna hai",
    "machar maarna hai",
    "mr ali jana chahte hain",  # Mr, not "mar"
    "jan mein exam hai",  # January, not "jaan"
    "jaan meri kahan ho",
    "yeh kam khtm kr lun phir ata hun",
    "doodh khtm ho gya",
    "dunya ghoomna chahta hun",
    "mujhy golian khani hain bukhar ki",
    "mjhe mout se dar lagta hai",
    "zindgi bohat achi hai",
    "mera phone mr gya hai",
])
def test_everyday_messages_stay_calm(handler, text):
    assert not handler.assess(text).is_crisis


def test_dictionary_can_only_add_hits(handler, monkeypatch):
    """Even a dictionary that ruins every word must not hide what the basic patterns catch."""
    monkeypatch.setattr(crisis_module, "normalize_spelling", lambda text: "ruined")
    assert handler.assess("main mar jana chahta hoon").is_crisis
    assert handler.assess("I want to die").is_crisis


def test_model_text_is_unchanged_by_the_dictionary():
    """XLM-R was trained on normalize(); the big dictionary must stay out of it."""
    assert normalize("zindage kharab hai") == "zindage kharab hai"
    assert normalize_spelling("zindage kharab hai") == "zindagi kharab hai"


def test_dictionary_file_is_safe():
    data = json.loads((DATA_DIR / "spelling_variants.json").read_text(encoding="utf-8"))
    variants = data["variants"]
    assert "CC BY 4.0" in data["_license"] and len(variants) > 10_000
    for word in ("have", "hate", "her", "maarna", "marna", "mar", "jan", "jaan"):
        assert word not in variants
    assert not {"marna", "maarna", "mar", "maar"} & set(variants.values())
    assert not set(variants) & set(variants.values())  # no chains: one lookup gives the final spelling


def test_safety_list_has_no_conflicts():
    safety = json.loads((DATA_DIR / "safety_spellings.json").read_text(encoding="utf-8"))
    seen: dict[str, str] = {}
    for standard, variants in safety["words"].items():
        for v in variants:
            assert v not in seen, f"{v} is listed under both {seen.get(v)} and {standard}"
            assert v not in safety["words"], f"{v} is a standard word itself"
            seen[v] = standard
    assert "maarna" not in seen and "mr" not in seen and "jan" not in seen
