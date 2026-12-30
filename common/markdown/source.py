import re

from common.markdown.plugins.cite_block import CITE_BLOCK_PATTERN
from common.markdown.plugins.media_block import MEDIA_BLOCK_PATTERN
from common.markdown.plugins.spoiler import SPOILER_BLOCK_PATTERN
from common.markdown.plugins.text_block import TEXT_BLOCK_PATTERN

FENCED_CODE_PATTERN = r"^```[\s\S]*?^```"


def standard_markdown(text):
    """Rewrite the blog's own syntax ([[[ ]]], {{{ }}}, % cite, [? spoiler ?]) as standard markdown."""
    for pattern, group in ((TEXT_BLOCK_PATTERN, "text_block_text"), (MEDIA_BLOCK_PATTERN, "media_block_text")):
        text = re.sub(pattern, lambda m: f"\n\n{m.group(group).strip()}\n\n", text)

    def inline(m):
        if m.group("cite_block_text"):
            return f"> {m.group('cite_block_text')}"
        return m.group("spoiler_text").strip() if m.group("spoiler_text") else m.group()

    # code comes first in the pattern, so "% ls" inside it stays as it is
    text = re.sub(f"{FENCED_CODE_PATTERN}|{CITE_BLOCK_PATTERN}|{SPOILER_BLOCK_PATTERN}", inline, text, flags=re.M)
    return re.sub(r"\n\s*\n", "\n\n", text).strip()
