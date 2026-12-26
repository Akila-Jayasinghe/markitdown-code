"""MarkItDown plugin that turns source code files into fenced Markdown code blocks."""

import os
import re
from typing import Any, BinaryIO

from markitdown import (
    PRIORITY_SPECIFIC_FILE_FORMAT,
    DocumentConverter,
    DocumentConverterResult,
    MarkItDown,
    StreamInfo,
)

__plugin_interface_version__ = 1

# extension -> language tag used for syntax highlighting in Markdown
LANGUAGES = {
    # C family
    ".c": "c", ".h": "c", ".cpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".hpp": "cpp",
    ".cs": "csharp", ".java": "java", ".kt": "kotlin", ".kts": "kotlin",
    ".swift": "swift", ".m": "objectivec", ".go": "go", ".rs": "rust", ".dart": "dart",
    ".scala": "scala",
    # Scripting
    ".py": "python", ".pyw": "python", ".rb": "ruby", ".php": "php", ".pl": "perl",
    ".lua": "lua", ".r": "r", ".jl": "julia",
    # Web
    ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript", ".jsx": "jsx",
    ".ts": "typescript", ".tsx": "tsx", ".vue": "vue", ".svelte": "svelte",
    ".css": "css", ".scss": "scss", ".sass": "sass", ".less": "less",
    # Shell / scripts
    ".sh": "bash", ".bash": "bash", ".zsh": "zsh", ".ps1": "powershell",
    ".bat": "batch", ".cmd": "batch",
    # Data / config / query
    ".sql": "sql", ".yaml": "yaml", ".yml": "yaml", ".toml": "toml", ".ini": "ini",
    ".cfg": "ini", ".xml": "xml", ".gradle": "groovy", ".dockerfile": "dockerfile",
    ".tf": "hcl", ".proto": "protobuf", ".graphql": "graphql",
    # Other
    ".asm": "asm", ".s": "asm", ".v": "verilog", ".vhd": "vhdl", ".nlogo": "netlogo",
}
# Files with no extension that are still code
SPECIAL_NAMES = {"dockerfile": "dockerfile", "makefile": "makefile", "cmakelists.txt": "cmake"}


def _language_for(stream_info: StreamInfo) -> str | None:
    name = (stream_info.filename or "").lower()
    if name in SPECIAL_NAMES:
        return SPECIAL_NAMES[name]
    ext = (stream_info.extension or os.path.splitext(name)[1]).lower()
    return LANGUAGES.get(ext)


def _decode(raw: bytes, charset: str | None) -> str:
    # UTF-16 only when the file starts with a UTF-16 byte-order mark
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    for enc in (charset, "utf-8-sig", "cp1252"):
        if not enc:
            continue
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("latin-1")  # never fails


class CodeConverter(DocumentConverter):
    """Wraps a source file in a fenced code block with a language tag."""

    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        return _language_for(stream_info) is not None

    def convert(
        self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any
    ) -> DocumentConverterResult:
        text = _decode(file_stream.read(), stream_info.charset)
        text = text.replace("\r\n", "\n").rstrip("\n")

        lang = _language_for(stream_info)
        # The fence must be longer than any run of backticks inside the code
        longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
        fence = "`" * max(3, longest + 1)

        title = stream_info.filename or "code"
        lines = text.count("\n") + 1 if text else 0
        md = (
            f"# {title}\n\n"
            f"- Language: {lang}\n- Lines: {lines}\n\n"
            f"{fence}{lang}\n{text}\n{fence}\n"
        )
        return DocumentConverterResult(markdown=md, title=title)


def register_converters(markitdown: MarkItDown, **kwargs: Any) -> None:
    # SPECIFIC priority runs before MarkItDown's generic plain-text converter
    markitdown.register_converter(CodeConverter(), priority=PRIORITY_SPECIFIC_FILE_FORMAT)