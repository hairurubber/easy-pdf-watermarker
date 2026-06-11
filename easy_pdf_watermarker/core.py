import fitz
import math
from pathlib import Path


def parse_color(color_str: str) -> tuple:
    """
    Parse a color string into a normalized (r, g, b) tuple (0.0–1.0).
    Accepts 'r,g,b' (0–255) or '#rrggbb'.
    """
    color_str = color_str.strip()
    if color_str.startswith("#"):
        h = color_str.lstrip("#")
        return int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255
    parts = [int(x.strip()) for x in color_str.split(",")]
    if len(parts) != 3:
        raise ValueError("Color must be 'r,g,b' (0-255) or '#rrggbb'")
    return parts[0] / 255, parts[1] / 255, parts[2] / 255


def _watermark_page(page, text, font_size, color, opacity, angle):
    rect = page.rect
    cx, cy = rect.width / 2, rect.height / 2

    lines = text.replace("\\n", "\n").split("\n")

    font = fitz.Font("helv")
    line_height = font_size * 1.3
    total_height = line_height * len(lines)

    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    pivot = fitz.Point(cx, cy)
    rot_matrix = fitz.Matrix(cos_a, -sin_a, sin_a, cos_a, 0, 0)

    gs_name = page._set_opacity(CA=opacity, ca=opacity)

    shape = page.new_shape()
    for i, line in enumerate(lines):
        line_width = font.text_length(line, fontsize=font_size)
        x = cx - line_width / 2
        y = cy - total_height / 2 + (i + 1) * line_height
        shape.insert_text(
            fitz.Point(x, y),
            line,
            fontsize=font_size,
            fontname="helv",
            color=color,
            morph=(pivot, rot_matrix),
        )
    shape.commit()

    if gs_name is None:
        return

    xref = page.get_contents()[-1]
    stream = page.parent.xref_stream(xref).decode("latin-1")
    patched = stream.replace("\nq\n", f"\nq\n/{gs_name} gs\n")
    page.parent.update_stream(xref, patched.encode("latin-1"))


def watermark(
    input_path: str,
    output_path: str,
    text: str = "CONFIDENTIAL",
    font_size: int = 60,
    opacity: float = 0.3,
    color=(0.5, 0.5, 0.5),
    angle: float = 45.0,
    password: str = None,
):
    """
    Add a diagonal text watermark to every page of a PDF.

    Args:
        input_path:  Path to the source PDF.
        output_path: Path to save the watermarked PDF.
        text:        Watermark text. Use '\\n' for multiple lines.
        font_size:   Font size in points (default: 60).
        opacity:     Opacity from 0.0 (invisible) to 1.0 (solid). Default: 0.3.
        color:       Color as (r, g, b) tuple (0.0–1.0), or a string like
                     '128,128,128' or '#808080'. Default: gray.
        angle:       Rotation angle in degrees. Default: 45. Use -45 for
                     the other diagonal.
        password:    Password for encrypted PDFs.

    Example:
        from easy_pdf_watermarker import watermark

        watermark(
            "input.pdf",
            "output.pdf",
            text="CONFIDENTIAL",
            opacity=0.2,
            angle=-45,
        )
    """
    if not Path(input_path).exists():
        raise FileNotFoundError(f"File not found: {input_path}")

    if isinstance(color, str):
        color = parse_color(color)

    doc = fitz.open(input_path)

    if doc.is_encrypted:
        if password is None:
            raise ValueError("PDF is encrypted. Provide the 'password' argument.")
        if not doc.authenticate(password):
            raise ValueError("Wrong password.")

    for page in doc:
        _watermark_page(page, text, font_size, color, opacity, angle)

    doc.save(output_path, garbage=4, deflate=True, clean=True)
    doc.close()
