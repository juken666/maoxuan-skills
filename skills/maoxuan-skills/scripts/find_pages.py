"""Find candidate physical pages in a local, text-searchable PDF."""

import argparse
import unicodedata
from pathlib import Path


def normalize(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def main():
    parser = argparse.ArgumentParser(description="在本地 PDF 内按连续字词查找文件页码，忽略空白。")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("query")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    args = parser.parse_args()
    phrase = normalize(args.query)
    if not phrase or not args.pdf.is_file():
        parser.error("请输入非空检索词和可读的 PDF 文件路径。")
    try:
        import pypdfium2 as pdfium
    except ImportError:
        parser.exit(2, "此检索器需要 pypdfium2，可用 python -m pip install pypdfium2 安装。\n")

    found = False
    with pdfium.PdfDocument(str(args.pdf)) as doc:
        end = len(doc) if args.end is None else args.end
        if not 1 <= args.start <= end <= len(doc):
            parser.error(f"页码必须在 1 至 {len(doc)} 内，且起页不能大于止页。")
        for number in range(args.start, end + 1):
            page = doc[number - 1]
            text_page = page.get_textpage()
            try:
                content = normalize(text_page.get_text_bounded())
            finally:
                text_page.close()
                page.close()
            start = content.find(phrase)
            if start >= 0:
                context = content[max(0, start - 18):start + len(phrase) + 25]
                print(f"PDF {number}\t{context}")
                found = True
    if not found:
        print("所选页范围内未匹配。可缩短检索词，或在原页检查异体字、跨页断句与扫描图像。")


if __name__ == "__main__":
    main()
