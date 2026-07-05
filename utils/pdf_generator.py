"""
AyurVision AI+ - PDF Report Generator
Multilingual + Image Support (FINAL VERSION)
"""

import io
import os
from datetime import datetime
from deep_translator import GoogleTranslator

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image as RLImage
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.utils import ImageReader

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# ---------- FONT PATH ----------
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

FONT_EN = os.path.join(BASE_DIR, "fonts", "NotoSans-Regular.ttf")
FONT_TE = os.path.join(BASE_DIR, "fonts", "NotoSansTelugu-Regular.ttf")

pdfmetrics.registerFont(TTFont("NotoSans", FONT_EN))
pdfmetrics.registerFont(TTFont("NotoTelugu", FONT_TE))


# ---------- TRANSLATION ----------
def translate(text, lang):
    if not text or lang == "English":
        return text
    try:
        target = "hi" if lang == "Hindi" else "te"
        return GoogleTranslator(source="auto", target=target).translate(text)
    except:
        return text


# ---------- FONT SELECT ----------
def get_font(lang):
    if lang == "Telugu":
        return "NotoTelugu"
    return "NotoSans"


# ---------- MAIN PDF ----------
def generate_plant_pdf(plant_info, confidence=None, language="English", image=None):

    FONT = get_font(language)

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # ---------- STYLES ----------
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Title"],
        fontName=FONT,
        fontSize=24,
        textColor=colors.HexColor("#145A32"),
        alignment=TA_CENTER
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontName=FONT,
        fontSize=12,
        alignment=TA_CENTER
    )

    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        fontName=FONT,
        textColor=colors.HexColor("#1A5276"),
        fontSize=13
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName=FONT,
        fontSize=10,
        leading=15,
        alignment=TA_JUSTIFY
    )

    story = []

    # ---------- HEADER ----------
    story.append(Paragraph(translate("AyurVision AI+", language), title_style))
    story.append(Paragraph(translate("Medicinal Plant Report", language), subtitle_style))
    story.append(Paragraph(
        translate(f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", language),
        subtitle_style
    ))

    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#145A32")))
    story.append(Spacer(1, 10))

    # ---------- PLANT NAME ----------
    plant_name = translate(plant_info.get("plant_name", ""), language)

    story.append(Paragraph(
        plant_name,
        ParagraphStyle(
            "Plant",
            parent=styles["Title"],
            fontName=FONT,
            fontSize=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#145A32")
        )
    ))

    story.append(Paragraph(
        plant_info.get("scientific_name", ""),
        ParagraphStyle("Sci", parent=styles["Normal"], fontName=FONT, alignment=TA_CENTER)
    ))

    if confidence:
        story.append(Paragraph(
            translate(f"AI Confidence: {confidence*100:.1f}%", language),
            subtitle_style
        ))

    story.append(Spacer(1, 10))

    # ---------- IMAGE (FIXED) ----------
    if image is not None:
        try:
            img_buffer = io.BytesIO(image)

            

            

            rl_img = RLImage(img_buffer, width=7*cm, height=7*cm)
            rl_img.hAlign = "CENTER"

            story.append(rl_img)
            story.append(Spacer(1, 12))

        except Exception as e:
            print("Image error:", e)

    # ---------- TABLE ----------
    identity_data = [
        [translate("Sanskrit Name", language), translate(plant_info.get("sanskrit_name", ""), language)],
        [translate("Hindi Name", language), translate(plant_info.get("hindi_name", ""), language)],
        [translate("Telugu Name", language), translate(plant_info.get("telugu_name", ""), language)],
        [translate("Family", language), translate(plant_info.get("family", ""), language)],
        [translate("Season", language), translate(plant_info.get("season", ""), language)],
        [translate("Region", language), translate(plant_info.get("region", ""), language)],
    ]

    table = Table(identity_data, colWidths=[5*cm, 11*cm])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#EBF5FB")),
        ("FONTNAME", (0,0), (-1,-1), FONT),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey)
    ]))

    story.append(table)
    story.append(Spacer(1, 12))

    # ---------- CONTENT ----------
    story.append(Paragraph(translate("Medicinal Uses", language), heading_style))
    story.append(Paragraph(translate(plant_info.get("medicinal_uses", ""), language), body_style))

    story.append(Paragraph(translate("Preparation Method", language), heading_style))
    story.append(Paragraph(translate(plant_info.get("preparation_method", ""), language), body_style))

    story.append(Paragraph(translate("Recommended Dosage", language), heading_style))
    story.append(Paragraph(translate(plant_info.get("dosage", ""), language), body_style))

    story.append(Paragraph(translate("Warnings & Precautions", language), heading_style))
    story.append(Paragraph(translate(plant_info.get("warnings", ""), language), body_style))

    story.append(Spacer(1, 20))

    # ---------- FOOTER ----------
    story.append(Paragraph(
        translate("Generated by AyurVision AI+ — MCA Final Year Project", language),
        ParagraphStyle("Footer", fontName=FONT, fontSize=8, alignment=TA_CENTER)
    ))

    doc.build(story)

    buffer.seek(0)

    return buffer.read()