"""
V.O.I.C.E. IMAGE LAYER
----------------------
Turns a request like "draw me a picture of a lighthouse at night" into
an image URL, using Pollinations' free, keyless image-generation
endpoint (https://image.pollinations.ai). No external packages, no
API key, no local model: the image itself is rendered by Pollinations
on request — V.O.I.C.E. only builds the URL and hands it to the
frontend, which displays it as a normal <img>.
"""

import random
import re
import urllib.parse


IMAGE_TRIGGER_RE = re.compile(
    r"\b(draw|paint|sketch|render|illustrate|visuali[sz]e)\b"
    r"|\b(generate|create|make|show)\b.{0,25}"
    r"\b(image|picture|photo|drawing|painting|illustration|artwork|art|wallpaper)\b"
    r"|\b(image|picture|photo|drawing|painting|illustration|artwork)\s+of\b"
    r"|^\s*(image|imagine|picture)\s*:",
    re.I
)

# Strips the request's own framing ("draw me a picture of ...", "generate
# an image of ...", "image: ...") so only the actual subject is left to
# send as the prompt.
PROMPT_STRIP_RE = re.compile(
    r"^\s*(please\s+)?(can you\s+|could you\s+|would you\s+)?"
    r"("
    r"(draw|paint|sketch|render|illustrate|visuali[sz]e|generate|create|make|show)\b"
    r"(\s+me)?(\s+an?)?\s*"
    r"(image|picture|photo|drawing|painting|illustration|artwork|art|wallpaper)?"
    r"|(image|imagine|picture)\b"
    r")\s*(of|:)?\s*",
    re.I
)


class ImageEngine:
    BASE_URL = "https://image.pollinations.ai/prompt/"

    @classmethod
    def wants_image(cls, message):
        return bool(
            IMAGE_TRIGGER_RE.search(message or "")
        )

    @classmethod
    def extract_prompt(cls, message):
        prompt = PROMPT_STRIP_RE.sub(
            "",
            (message or "").strip()
        )

        prompt = prompt.strip(" .,:;!?")

        return prompt or (message or "").strip() or "something imaginative"

    @classmethod
    def build_url(cls, prompt, width=1024, height=1024):
        """A plain GET to this URL returns a freshly rendered PNG — no
        request needs to be made here, the frontend's <img> tag does
        the fetching. A random seed keeps repeated prompts from always
        returning the exact same image."""
        encoded = urllib.parse.quote(
            prompt,
            safe=""
        )

        seed = random.randint(0, 999_999)

        query = urllib.parse.urlencode({
            "width": width,
            "height": height,
            "seed": seed,
            "nologo": "true"
        })

        return cls.BASE_URL + encoded + "?" + query
