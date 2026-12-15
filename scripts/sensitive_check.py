#!/usr/bin/env python3
"""敏感词 / 极限词检测（最小实现）。

生成结果在输出前独立过一遍词表：命中即返回非零退出码，并给出命中词与位置。
词表为纯文本，一行一个词，`#` 开头为注释；生产使用请替换为所在平台的合规词库。

用法:
    python scripts/sensitive_check.py --text "全网最好的保温杯"
    python scripts/sensitive_check.py --file data/samples/expected_outputs.md
    python scripts/sensitive_check.py --file out.md --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORDLIST = ROOT / "data" / "wordlist.example.txt"


def load_words(path: Path) -> list[str]:
    words: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        w = raw.strip()
        if not w or w.startswith("#"):
            continue
        if w not in words:
            words.append(w)
    return words


def find_hits(text: str, words: list[str]) -> list[dict]:
    """返回命中列表，按出现位置排序。忽略大小写（对拉丁字符）。"""
    lowered = text.lower()
    hits: list[dict] = []
    for w in words:
        key = w.lower()
        start = 0
        while True:
            idx = lowered.find(key, start)
            if idx < 0:
                break
            hits.append({"word": w, "index": idx, "context": text[max(0, idx - 8): idx + len(w) + 8]})
            start = idx + len(key)
    hits.sort(key=lambda h: (h["index"], h["word"]))
    return hits


def check(text: str, words: list[str]) -> dict:
    hits = find_hits(text, words)
    return {"passed": not hits, "hit_count": len(hits), "hits": hits}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="敏感词 / 极限词检测")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="待检测文本")
    src.add_argument("--file", help="待检测文本文件")
    parser.add_argument("--wordlist", default=str(DEFAULT_WORDLIST), help="词表文件路径")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = parser.parse_args(argv)

    text = args.text if args.text is not None else Path(args.file).read_text(encoding="utf-8")
    words = load_words(Path(args.wordlist))
    result = check(text, words)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result["passed"]:
        print(f"[PASS] 未命中敏感词（词表 {len(words)} 条）")
    else:
        print(f"[BLOCK] 命中 {result['hit_count']} 处，需改写后重新检测：")
        for h in result["hits"]:
            print(f"  - {h['word']}  @{h['index']}  …{h['context']}…")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
