"""Asks a vision model about plant pictures and gets data back.
Needs: pip install anthropic, then `ant auth login` or a key in
the environment variable ANTHROPIC_API_KEY."""
import base64
import sys
from pathlib import Path
from typing import Literal
import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-opus-5-6"

class Finding(BaseModel):
    where: str = Field(description="Which leaf or part, e.g. 'lowest "
                                   "leaf, left'. Only what is visible.")
    seen: str = Field(description="Colour, shape, pattern. No diagnosis.")
    could_be: list[str] = Field(description="Up to three causes, most "
                                            "likely first.")
    check: str = Field(description="One thing the grower can do or look "
                                   "at to tell the causes apart.")
    urgency: Literal["watch", "this week", "today"]

class Report(BaseModel):
    usable: bool = Field(description="False if too dark, blurred, far.")
    crop: str
    findings: list[Finding]
    summary: str = Field(description="Two sentences for a grower.")

ASK = """You look at photos from a small greenhouse and help the grower
decide where to walk first. The pictures show {crop}, {age} days after
planting. Measurements of the last 24 hours: {facts}.
Describe what you see before you name causes. Many troubles look alike
in a photo (magnesium, virus, mites), so give alternatives and the check
that separates them. An empty list of findings is a good answer when the
plants look normal. Don't recommend any pesticide."""

def picture(path):
    data = base64.standard_b64encode(Path(path).read_bytes()).decode()
    return {"type": "image", "source": {
        "type": "base64", "media_type": "image/jpeg", "data": data}}

def inspect(client, paths, crop, age, facts):
    question = ASK.format(crop=crop, age=age, facts=facts)
    answer = client.messages.parse(
        model=MODEL, max_tokens=16000,
        output_config={"effort": "medium"},
        messages=[{"role": "user", "content": [
            *[picture(p) for p in paths],
            {"type": "text", "text": question}]}],
        output_format=Report)
    if answer.stop_reason != "end_turn":
        raise RuntimeError("no usable answer: " + answer.stop_reason)
    return answer.parsed_output, answer.usage

def to_text(report):
    if not report.usable:
        return "Picture not usable, clean the lens."
    lines = [report.summary]
    for f in sorted(report.findings, key=lambda f: ["today", "this week",
                                                    "watch"].index(f.urgency)):
        lines.append(f"[{f.urgency}] {f.where}: {f.seen}")
        lines.append(f"    maybe {', '.join(f.could_be)}. {f.check}")
    return "\n".join(lines)

if __name__ == "__main__":
    report, usage = inspect(anthropic.Anthropic(), sys.argv[1:], "tomato",
                            40, "18 to 27 C, RH 62 to 91%, EC 2.6")
    print(to_text(report))
