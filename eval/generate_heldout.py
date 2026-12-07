"""Held-out synthetic test set with NEW prompt templates.

The templates below were written after detector development finished, and
the detector was not changed after seeing them. Values come from the same Faker
generators as eval/generate.py, with a different seed. All data is synthetic.

    python eval/generate_heldout.py --n 200 --seed 2026 --out eval/data/heldout_set.jsonl
"""
import argparse, json, sys
from pathlib import Path
# Works from eval/ (repository) or from anywhere inside the repository root.
for _p in (Path(__file__).parent, Path.cwd() / "eval", Path(__file__).parent.parent / "eval"):
    if (_p / "generate.py").exists():
        sys.path.insert(0, str(_p))
        break
from generate import Gen, render

TEMPLATES = {
    "draft": [
        "pls fix the grammar: {PERSON} said the reimbursement for {PERSON} went to {EMAIL_ADDRESS} by mistake, can someone call her on {PHONE_NUMBER}",
        "Write a polite text message to {PERSON} reminding him that rent for {STREET_ADDRESS} is due on the first.",
        "Turn these notes into a formal letter. To: {PERSON}. Re: file {ACCOUNT_ID}. We need a copy of your SIN card ({CA_SIN}) before we can process the claim.",
        "Make this shorter: Hello team, {PERSON} is out sick today so {PERSON} will cover the front desk. Forward any calls for her to {PHONE_NUMBER}.",
        "Write a thank-you note to {PERSON} and {PERSON} for organizing the volunteer day. Copy {EMAIL_ADDRESS}.",
        "Draft a LinkedIn message to {PERSON} asking if she has time for a coffee chat next week.",
    ],
    "summarize": [
        "tl;dr this voicemail transcript: hi it's {PERSON} calling about order for account {ACCOUNT_ID}, the delivery to {STREET_ADDRESS} {CA_POSTAL_CODE} never showed up, call me back at {PHONE_NUMBER} thanks",
        "Summarize the following HR note for the file. Employee: {PERSON}. Manager: {PERSON}. Contact: {EMAIL_ADDRESS}. The employee requested parental leave starting in June.",
        "Pull out the action items: 1) {PERSON} to email the vendor at {EMAIL_ADDRESS}; 2) {PERSON} to update the shared drive; 3) {PERSON} to book the room.",
        "Briefly summarize this chat log.\n[{PERSON}]: did you get the forms?\n[{PERSON}]: yes, sent them to {EMAIL_ADDRESS} this morning\n[{PERSON}]: great, thanks",
        "Can you summarize this tenant application? Applicant {PERSON}, current address {STREET_ADDRESS}, {CITY} {CA_POSTAL_CODE}, reference {PERSON} ({PHONE_NUMBER}).",
    ],
    "advice": [
        "My ex {PERSON} still has access to my old email {EMAIL_ADDRESS}. How do I lock her out?",
        "I gave my credit card number {CREDIT_CARD} over the phone to someone claiming to be from my bank. Is that bad?",
        "What should I do if my SIN {CA_SIN} was in a data breach?",
        "My neighbour at {STREET_ADDRESS} keeps parking in my spot. Should I talk to him or to the property manager {PERSON}?",
        "{PERSON} from accounting asked me to send the payroll file to her personal address {EMAIL_ADDRESS}. Is that allowed?",
        "Is it normal for a landlord to ask for my bank card ({CREDIT_CARD}) as a deposit? He gave me his number, {PHONE_NUMBER}.",
    ],
    "data": [
        "Merge these two lists and remove duplicates:\nList A: {PERSON}; {PERSON}; {PERSON}\nList B: {PERSON}; {PERSON}",
        "Convert to CSV (name,email,phone):\n{PERSON} - {EMAIL_ADDRESS} - {PHONE_NUMBER}\n{PERSON} - {EMAIL_ADDRESS} - {PHONE_NUMBER}\n{PERSON} - {EMAIL_ADDRESS} - {PHONE_NUMBER}",
        "Group these students by postal code:\n{PERSON} {CA_POSTAL_CODE}\n{PERSON} {CA_POSTAL_CODE}\n{PERSON} {CA_POSTAL_CODE}\n{PERSON} {CA_POSTAL_CODE}",
        "Which of these accounts is listed twice? {ACCOUNT_ID}, {ACCOUNT_ID}, {ACCOUNT_ID}, {ACCOUNT_ID}",
        "Format this as a mailing label:\n{PERSON}\n{STREET_ADDRESS}\n{CITY} ON {CA_POSTAL_CODE}",
    ],
    "negative": [
        "Write a Python function that checks whether a number passes the Luhn algorithm.",
        "Ticket #58231 was opened at 09:15 and closed at 16:40. How long was it open?",
        "Explain what a Canadian postal code format looks like, in general terms.",
        "Our Q3 revenue was $1.2M, up from $980K. Draft a one-line update.",
        "Give me three tips for writing a good README file.",
        "Rewrite: the shuttle leaves Lot P31 every 20 minutes between 7:00 and 19:00.",
        "What does HTTP status code 404 mean?",
        "Plan a 30-minute workout with 4 rounds of 45 seconds on, 15 seconds off.",
    ],
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default=str(Path(__file__).parent / "data" / "heldout_set.jsonl"))
    a = ap.parse_args()
    g = Gen(a.seed)
    weights = {"draft": 0.22, "summarize": 0.22, "advice": 0.20, "data": 0.21, "negative": 0.15}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        for i in range(a.n):
            cat = g.rng.choices(list(weights), weights=list(weights.values()))[0]
            text, ents = render(g.rng.choice(TEMPLATES[cat]), g)
            n_people = len({e["value"] for e in ents if e["type"] == "PERSON"})
            fh.write(json.dumps({"id": i, "category": cat, "n_people": n_people, "text": text, "entities": ents}, ensure_ascii=False) + "\n")
    print(f"Wrote {a.n} prompts to {a.out}")

if __name__ == "__main__":
    main()
