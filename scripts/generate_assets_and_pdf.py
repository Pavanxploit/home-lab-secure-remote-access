from __future__ import annotations

import html
import re
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
DIAGRAM_DIR = ROOT / "assets" / "diagrams"
SCREENSHOT_DIR = ROOT / "screenshots"
PDF_DIR = ROOT / "pdf"
REPORT_MD = ROOT / "report.md"
PDF_OUT = PDF_DIR / "home-lab-secure-remote-access-report.pdf"
AUTHOR_NAME = "pavan-kumar"


PALETTE = {
    "ink": "#172033",
    "muted": "#5d6678",
    "line": "#9aa7b8",
    "blue": "#2f6fed",
    "teal": "#0f9f9a",
    "green": "#2f9e44",
    "orange": "#e67e22",
    "red": "#d9480f",
    "purple": "#7950f2",
    "bg": "#f6f8fb",
    "card": "#ffffff",
}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, max_width: int, fnt: ImageFont.ImageFont) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_card(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    title: str,
    subtitle: str = "",
    fill: str = "#ffffff",
    border: str = "#9aa7b8",
    accent: str = "#2f6fed",
) -> None:
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=12, fill=fill, outline=border, width=2)
    draw.rounded_rectangle((x1, y1, x1 + 10, y2), radius=8, fill=accent)
    title_font = font(27, bold=True)
    sub_font = font(19)
    draw.text((x1 + 24, y1 + 20), title, fill=PALETTE["ink"], font=title_font)
    if subtitle:
        lines = wrap_text(draw, subtitle, (x2 - x1) - 48, sub_font)
        ty = y1 + 58
        for line in lines[:3]:
            draw.text((x1 + 24, ty), line, fill=PALETTE["muted"], font=sub_font)
            ty += 25


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], color: str = "#5d6678") -> None:
    draw.line([start, end], fill=color, width=4)
    sx, sy = start
    ex, ey = end
    if ex >= sx:
        points = [(ex, ey), (ex - 16, ey - 9), (ex - 16, ey + 9)]
    else:
        points = [(ex, ey), (ex + 16, ey - 9), (ex + 16, ey + 9)]
    draw.polygon(points, fill=color)


def new_canvas(title: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (1400, 820), PALETTE["bg"])
    draw = ImageDraw.Draw(img)
    draw.text((60, 38), title, fill=PALETTE["ink"], font=font(38, bold=True))
    draw.line((60, 92, 1340, 92), fill="#d8dee9", width=2)
    return img, draw


def save(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=95)


def diagram_same_wifi() -> None:
    img, draw = new_canvas("Diagram 1: Same Wi-Fi SSH")
    draw_card(draw, (80, 260, 340, 430), "Laptop", "SSH client runs here", accent=PALETTE["blue"])
    draw_card(draw, (560, 250, 840, 440), "Wi-Fi Router", "Private LAN: 192.168.1.0/24", accent=PALETTE["teal"])
    draw_card(draw, (1060, 170, 1320, 310), "Linux Server", "SSH: 192.168.1.30:22", accent=PALETTE["green"])
    draw_card(draw, (1060, 350, 1320, 490), "Raspberry Pi", "SSH: 192.168.1.40:22", accent=PALETTE["orange"])
    draw_card(draw, (1060, 530, 1320, 670), "Termux Device", "SSH: 192.168.1.60:8022", accent=PALETTE["purple"])
    draw_arrow(draw, (340, 345), (560, 345), PALETTE["line"])
    draw_arrow(draw, (840, 300), (1060, 240), PALETTE["line"])
    draw_arrow(draw, (840, 345), (1060, 420), PALETTE["line"])
    draw_arrow(draw, (840, 390), (1060, 600), PALETTE["line"])
    draw.text((90, 710), "Example: ssh HOME_USER@192.168.1.30", fill=PALETTE["ink"], font=font(25, bold=True))
    save(img, DIAGRAM_DIR / "same-wifi-ssh.png")


def diagram_home_router_vpn() -> None:
    img, draw = new_canvas("Diagram 2: Home Router VPN Server")
    draw_card(draw, (70, 300, 320, 470), "Remote Laptop", "VPN client outside home", accent=PALETTE["blue"])
    draw_card(draw, (410, 300, 650, 470), "Internet", "Normal ISP routing", accent=PALETTE["orange"])
    draw_card(draw, (740, 270, 1010, 500), "Home Router", "VPN server + firewall + NAT", accent=PALETTE["teal"])
    draw_card(draw, (1110, 170, 1330, 300), "Server", "192.168.1.30", accent=PALETTE["green"])
    draw_card(draw, (1110, 345, 1330, 475), "NAS", "192.168.1.20", accent=PALETTE["purple"])
    draw_card(draw, (1110, 520, 1330, 650), "Raspberry Pi", "192.168.1.40", accent=PALETTE["red"])
    draw_arrow(draw, (320, 385), (410, 385), PALETTE["line"])
    draw_arrow(draw, (650, 385), (740, 385), PALETTE["line"])
    draw_arrow(draw, (1010, 330), (1110, 235), PALETTE["line"])
    draw_arrow(draw, (1010, 385), (1110, 410), PALETTE["line"])
    draw_arrow(draw, (1010, 440), (1110, 585), PALETTE["line"])
    draw.text((85, 710), "Connect VPN first, then SSH to private LAN IPs like 192.168.1.30", fill=PALETTE["ink"], font=font(25, bold=True))
    save(img, DIAGRAM_DIR / "home-router-vpn.png")


def diagram_nat() -> None:
    img, draw = new_canvas("Diagram 3: NAT Home Network")
    draw_card(draw, (70, 160, 320, 300), "Phone", "192.168.1.60", accent=PALETTE["blue"])
    draw_card(draw, (70, 340, 320, 480), "Laptop", "192.168.1.70", accent=PALETTE["green"])
    draw_card(draw, (70, 520, 320, 660), "Server", "192.168.1.30", accent=PALETTE["purple"])
    draw_card(draw, (520, 300, 820, 500), "Home Router NAT", "LAN: 192.168.1.1\nWAN: PUBLIC_IP", accent=PALETTE["teal"])
    draw_card(draw, (1030, 300, 1320, 500), "Internet", "Websites see router public IP", accent=PALETTE["orange"])
    draw_arrow(draw, (320, 230), (520, 350), PALETTE["line"])
    draw_arrow(draw, (320, 410), (520, 400), PALETTE["line"])
    draw_arrow(draw, (320, 590), (520, 450), PALETTE["line"])
    draw_arrow(draw, (820, 400), (1030, 400), PALETTE["line"])
    draw.text((90, 715), "Many private devices share one public IP through NAT port mappings.", fill=PALETTE["ink"], font=font(25, bold=True))
    save(img, DIAGRAM_DIR / "nat-home-network.png")


def diagram_cgnat() -> None:
    img, draw = new_canvas("Diagram 4: ISP / Mobile Carrier CGNAT")
    draw_card(draw, (70, 320, 300, 490), "Home Router", "WAN may be 100.64.x.x", accent=PALETTE["blue"])
    draw_card(draw, (395, 320, 650, 490), "ISP Network", "Provider internal routing", accent=PALETTE["teal"])
    draw_card(draw, (745, 300, 1025, 510), "CGNAT Gateway", "Many customers share one public IP", accent=PALETTE["orange"])
    draw_card(draw, (1120, 320, 1340, 490), "Internet", "Sees shared public IP", accent=PALETTE["green"])
    draw_arrow(draw, (300, 405), (395, 405), PALETTE["line"])
    draw_arrow(draw, (650, 405), (745, 405), PALETTE["line"])
    draw_arrow(draw, (1025, 405), (1120, 405), PALETTE["line"])
    draw.text((90, 700), "CGNAT often breaks normal inbound port forwarding. Overlay VPNs can help.", fill=PALETTE["ink"], font=font(25, bold=True))
    save(img, DIAGRAM_DIR / "mobile-carrier-cgnat.png")


def diagram_tailscale_subnet() -> None:
    img, draw = new_canvas("Diagram 5: Tailscale Subnet Router")
    draw_card(draw, (60, 300, 320, 470), "Remote Laptop", "Tailscale client", accent=PALETTE["blue"])
    draw_card(draw, (420, 300, 650, 470), "Internet", "Encrypted Tailscale path", accent=PALETTE["orange"])
    draw_card(draw, (750, 270, 1020, 500), "Subnet Router", "Raspberry Pi advertises\n192.168.1.0/24", accent=PALETTE["teal"])
    draw_card(draw, (1110, 160, 1330, 290), "NAS", "192.168.1.20", accent=PALETTE["purple"])
    draw_card(draw, (1110, 345, 1330, 475), "Server", "192.168.1.30", accent=PALETTE["green"])
    draw_card(draw, (1110, 530, 1330, 660), "Router UI", "192.168.1.1", accent=PALETTE["red"])
    draw_arrow(draw, (320, 385), (420, 385), PALETTE["line"])
    draw_arrow(draw, (650, 385), (750, 385), PALETTE["line"])
    draw_arrow(draw, (1020, 330), (1110, 225), PALETTE["line"])
    draw_arrow(draw, (1020, 385), (1110, 410), PALETTE["line"])
    draw_arrow(draw, (1020, 440), (1110, 595), PALETTE["line"])
    draw.text((80, 710), "Use this when LAN devices cannot run Tailscale themselves.", fill=PALETTE["ink"], font=font(25, bold=True))
    save(img, DIAGRAM_DIR / "tailscale-subnet-router.png")


def diagram_layers() -> None:
    img, draw = new_canvas("Diagram 6: SSH Inside VPN Layers")
    draw.rounded_rectangle((100, 170, 1300, 340), radius=18, fill="#e8f1ff", outline="#7aa2f7", width=3)
    draw.text((140, 210), "Inner layer: SSH traffic to private home IPs", fill=PALETTE["ink"], font=font(30, bold=True))
    draw.text((140, 260), "Example: ssh HOME_USER@192.168.1.30", fill=PALETTE["muted"], font=font(24))
    draw.rounded_rectangle((100, 430, 1300, 620), radius=18, fill="#fff4e6", outline="#f0a35e", width=3)
    draw.text((140, 475), "Outer layer: encrypted VPN packets over normal internet", fill=PALETTE["ink"], font=font(30, bold=True))
    draw.text((140, 525), "Wi-Fi / ISP / NAT / public routing carries encrypted packets", fill=PALETTE["muted"], font=font(24))
    draw_arrow(draw, (700, 340), (700, 430), PALETTE["line"])
    draw.text((110, 710), "The internet carries the tunnel; the tunnel carries your private SSH traffic.", fill=PALETTE["ink"], font=font(25, bold=True))
    save(img, DIAGRAM_DIR / "ssh-vs-vpn-layers.png")


def screenshot_placeholder(name: str, title: str, lines: list[str]) -> None:
    img = Image.new("RGB", (1280, 720), "#101828")
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((50, 50, 1230, 670), radius=18, fill="#f8fafc", outline="#d0d5dd", width=2)
    draw.text((90, 90), title, fill="#172033", font=font(38, bold=True))
    draw.text((90, 145), "Placeholder screenshot - blur real IPs, emails, keys, QR codes, and device names.", fill="#5d6678", font=font(22))
    y = 220
    for line in lines:
        draw.rounded_rectangle((90, y, 1190, y + 58), radius=8, fill="#eef2f7", outline="#d8dee9")
        draw.text((115, y + 15), line, fill="#172033", font=font(22))
        y += 82
    draw.rounded_rectangle((830, 105, 1175, 140), radius=8, fill="#101828")
    draw.text((850, 111), "REDACT SENSITIVE DATA", fill="#ffffff", font=font(18, bold=True))
    save(img, SCREENSHOT_DIR / name)


def generate_images() -> None:
    DIAGRAM_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    diagram_same_wifi()
    diagram_home_router_vpn()
    diagram_nat()
    diagram_cgnat()
    diagram_tailscale_subnet()
    diagram_layers()
    screenshot_placeholder(
        "01-router-vpn-placeholder.png",
        "Router VPN Server Page",
        ["VPN type: WireGuard/OpenVPN", "Public IP/DDNS: HOME_DDNS_NAME", "VPN subnet: 10.8.0.0/24", "Home LAN: 192.168.1.0/24"],
    )
    screenshot_placeholder(
        "02-home-devices-placeholder.png",
        "Home Devices Inventory",
        ["Router: 192.168.1.1", "Server: 192.168.1.30", "NAS: 192.168.1.20", "Raspberry Pi: 192.168.1.40"],
    )
    screenshot_placeholder(
        "03-ssh-success-placeholder.png",
        "Successful SSH Login",
        ["ssh HOME_USER@192.168.1.30", "Last login: REDACTED", "hostname: home-lab-server", "whoami: HOME_USER"],
    )
    screenshot_placeholder(
        "04-vpn-connected-placeholder.png",
        "VPN Connected Status",
        ["Client IP: 10.8.0.2", "Route: 192.168.1.0/24 via VPN", "Status: Connected", "Do not reveal real endpoint details"],
    )


def inline_markup(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<font color="#2f6fed">\1</font>', text)
    return text


def parse_table(lines: list[str], start: int, styles: dict[str, ParagraphStyle]) -> tuple[Table, int]:
    raw: list[str] = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        raw.append(lines[i].strip())
        i += 1
    rows: list[list[str]] = []
    for idx, line in enumerate(raw):
        if idx == 1 and re.match(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$", line):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        rows.append(cells)
    max_cols = max(len(row) for row in rows)
    data = []
    for row_index, row in enumerate(rows):
        padded = row + [""] * (max_cols - len(row))
        cell_style = styles["TableHeader"] if row_index == 0 else styles["TableCell"]
        data.append([Paragraph(inline_markup(cell), cell_style) for cell in padded])
    table = Table(data, hAlign="LEFT", repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172033")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d8dee9")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#fbfcfe")),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table, i


def collect_headings(lines: list[str]) -> list[str]:
    headings = []
    for line in lines:
        if line.startswith("## ") and line.strip() != "## Table of Contents":
            headings.append(line[3:].strip())
    return headings


def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    styles = {
        "Title": ParagraphStyle(
            "Title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=32,
            textColor=colors.HexColor("#172033"),
            alignment=TA_CENTER,
            spaceAfter=18,
        ),
        "Subtitle": ParagraphStyle(
            "Subtitle",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=12,
            leading=17,
            textColor=colors.HexColor("#5d6678"),
            alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "H1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=22,
            textColor=colors.HexColor("#172033"),
            spaceBefore=16,
            spaceAfter=8,
        ),
        "H2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#2f6fed"),
            spaceBefore=10,
            spaceAfter=6,
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=10.2,
            leading=14.2,
            textColor=colors.HexColor("#283246"),
            spaceAfter=7,
        ),
        "Bullet": ParagraphStyle(
            "Bullet",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=13.5,
            leftIndent=12,
            bulletIndent=0,
            textColor=colors.HexColor("#283246"),
        ),
        "Code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=8.7,
            leading=11,
            leftIndent=0,
            rightIndent=0,
            backColor=colors.HexColor("#f1f5f9"),
            borderColor=colors.HexColor("#d8dee9"),
            borderWidth=0.5,
            borderPadding=7,
            spaceBefore=4,
            spaceAfter=9,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.7,
            leading=11,
            textColor=colors.HexColor("#283246"),
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=8.7,
            leading=11,
            textColor=colors.white,
        ),
        "Caption": ParagraphStyle(
            "Caption",
            parent=base["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=8.7,
            leading=11,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#5d6678"),
            spaceAfter=8,
        ),
    }
    return styles


def add_image(story: list, rel_path: str, alt: str, styles: dict[str, ParagraphStyle]) -> None:
    path = ROOT / rel_path
    if not path.exists():
        story.append(Paragraph(f"[Missing image: {inline_markup(rel_path)}]", styles["Body"]))
        return
    max_width = 6.7 * inch
    max_height = 3.4 * inch
    with Image.open(path) as img:
        width, height = img.size
    scale = min(max_width / width, max_height / height)
    story.append(RLImage(str(path), width=width * scale, height=height * scale, hAlign="CENTER"))
    story.append(Paragraph(inline_markup(alt), styles["Caption"]))


def markdown_to_story(markdown: str, styles: dict[str, ParagraphStyle]) -> list:
    lines = markdown.splitlines()
    story: list = []
    i = 0
    skip_original_toc = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped == "## Table of Contents":
            skip_original_toc = True
            i += 1
            continue
        if skip_original_toc:
            if stripped.startswith("## 1. "):
                skip_original_toc = False
            else:
                i += 1
                continue

        if stripped.startswith("# "):
            i += 1
            continue

        if stripped.startswith("## "):
            story.append(Paragraph(inline_markup(stripped[3:]), styles["H1"]))
            i += 1
            continue

        if stripped.startswith("### "):
            story.append(Paragraph(inline_markup(stripped[4:]), styles["H2"]))
            i += 1
            continue

        image_match = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if image_match:
            add_image(story, image_match.group(2), image_match.group(1), styles)
            i += 1
            continue

        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code = "\n".join(code_lines)
            story.append(Preformatted(code, styles["Code"], maxLineLength=110))
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            table, next_i = parse_table(lines, i, styles)
            story.append(table)
            story.append(Spacer(1, 8))
            i = next_i
            continue

        if stripped.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                text = lines[i].strip()[2:].strip()
                items.append(ListItem(Paragraph(inline_markup(text), styles["Bullet"])))
                i += 1
            story.append(ListFlowable(items, bulletType="bullet", leftIndent=18, bulletFontSize=8))
            story.append(Spacer(1, 5))
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(ListItem(Paragraph(inline_markup(text), styles["Bullet"])))
                i += 1
            story.append(ListFlowable(items, bulletType="1", leftIndent=18, bulletFontSize=8))
            story.append(Spacer(1, 5))
            continue

        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith("|")
                or nxt.startswith("- ")
                or re.match(r"^\d+\.\s+", nxt)
                or re.match(r"!\[([^\]]*)\]\(([^)]+)\)", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        story.append(Paragraph(inline_markup(" ".join(para_lines)), styles["Body"]))

    return story


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#5d6678"))
    canvas.drawString(0.65 * inch, 0.45 * inch, "Secure Remote Access to Home Lab Devices Using SSH and VPN")
    canvas.drawRightString(7.6 * inch, 0.45 * inch, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf() -> None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    markdown = REPORT_MD.read_text(encoding="utf-8")
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.7 * inch,
        title="Secure Remote Access to Home Lab Devices Using SSH and VPN",
        author=AUTHOR_NAME,
    )

    story: list = []
    story.append(Spacer(1, 1.0 * inch))
    story.append(Paragraph("Secure Remote Access to Home Lab Devices Using SSH and VPN", styles["Title"]))
    story.append(Paragraph("Beginner Cybersecurity and Networking Report", styles["Subtitle"]))
    story.append(Paragraph(f"Prepared by: {AUTHOR_NAME}", styles["Subtitle"]))
    story.append(Paragraph("SSH per device, VPN into the home network, router VPN server, NAT, CGNAT, and Tailscale subnet routing", styles["Subtitle"]))
    story.append(Spacer(1, 0.25 * inch))
    add_image(story, "assets/diagrams/home-router-vpn.png", "Home router VPN access model", styles)
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("All sensitive values are represented with placeholders. Do not publish real passwords, private keys, public IPs, DDNS names, Tailscale IPs, emails, or device identifiers.", styles["Subtitle"]))
    story.append(PageBreak())

    story.append(Paragraph("Table of Contents", styles["H1"]))
    for heading in collect_headings(markdown.splitlines()):
        story.append(Paragraph(inline_markup(heading), styles["Body"]))
    story.append(PageBreak())

    story.extend(markdown_to_story(markdown, styles))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main() -> None:
    generate_images()
    generate_pdf()
    print(f"Generated diagrams in: {DIAGRAM_DIR}")
    print(f"Generated screenshots in: {SCREENSHOT_DIR}")
    print(f"Generated PDF: {PDF_OUT}")


if __name__ == "__main__":
    main()
