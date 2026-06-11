import argparse
import sys
from . import watermark
from .core import parse_color


def main():
    parser = argparse.ArgumentParser(
        prog="easy-pdf-watermarker",
        description="Add a text watermark to every page of a PDF.",
    )
    parser.add_argument("input",  help="Source PDF path")
    parser.add_argument("output", help="Output PDF path")
    parser.add_argument("--text",     default="CONFIDENTIAL",  help="Watermark text (use \\n for newlines)")
    parser.add_argument("--fontsize", type=int,   default=60,   help="Font size (default: 60)")
    parser.add_argument("--opacity",  type=float, default=0.3,  help="Opacity 0.0-1.0 (default: 0.3)")
    parser.add_argument("--color",    default="128,128,128",    help="Color r,g,b or #hex (default: gray)")
    parser.add_argument("--angle",    type=float, default=45.0, help="Rotation angle degrees (default: 45)")
    parser.add_argument("--password", default=None,             help="Password for encrypted PDFs")
    args = parser.parse_args()

    try:
        color = parse_color(args.color)
        watermark(
            input_path=args.input,
            output_path=args.output,
            text=args.text,
            font_size=args.fontsize,
            opacity=args.opacity,
            color=color,
            angle=args.angle,
            password=args.password,
        )
        print(f"Done → {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
