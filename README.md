# markitdown-code

A [MarkItDown](https://github.com/microsoft/markitdown) plugin that converts source code files
(`.py`, `.cpp`, `.java`, `.js`, `.ts`, `.bat`, `.ps1`, `.sql`, …) into Markdown: a heading with the
file name, the language and line count, and the code in a fenced block with a language tag.

Not affiliated with Microsoft.

## Install
    pip install git+https://github.com/Akila-Jayasinghe/markitdown-code

## Use
    markitdown --use-plugins main.py -o main.md

```python
from markitdown import MarkItDown
md = MarkItDown(enable_plugins=True)
print(md.convert_local("main.py").markdown)
```