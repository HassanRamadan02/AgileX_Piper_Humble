#!/usr/bin/env python3
"""
Generate the AgileX PiPER Dual-Arm ROS 2 Humble Instructor Course Documentation
& Laboratory Guide PDF, modeled on the Yanshee reference template.
"""

import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

# ---------------------------------------------------------------------------
# Color Palette (matching reference template)
# ---------------------------------------------------------------------------
C_PRIMARY = colors.HexColor("#1B6CA8")       # Section headings, table headers
C_COVER_BLUE = colors.HexColor("#0A58A6")    # Big cover title
C_DARK_BLUE = colors.HexColor("#174A7E")     # Subheadings (H3)
C_TEXT = colors.HexColor("#24292F")          # Body text
C_MUTED = colors.HexColor("#5C646D")         # Secondary / header / footer text
C_RULE = colors.HexColor("#CBD6E2")          # Subtle horizontal rules & table borders
C_ROW_ALT = colors.HexColor("#F1F6FB")       # Striped table alternate row
C_CODE_BG = colors.HexColor("#EEF2F6")       # Code block background
C_CODE_BAR = colors.HexColor("#4A6B8A")      # Code block left bar
C_WARN_BG = colors.HexColor("#FDF4E1")       # Callout / tip / safety background
C_WARN_BAR = colors.HexColor("#DDA12C")      # Callout left bar
C_WARN_TXT = colors.HexColor("#7C4E00")      # Callout text

PAGE_W, PAGE_H = A4
MARGIN_L = 22 * mm
MARGIN_R = 22 * mm
MARGIN_T = 24 * mm
MARGIN_B = 22 * mm
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R


# ---------------------------------------------------------------------------
# Font Registration
# ---------------------------------------------------------------------------
def register_fonts():
    ubuntu_dir = "/usr/share/fonts/truetype/ubuntu"
    dejavu_dir = "/usr/share/fonts/truetype/dejavu"

    pdfmetrics.registerFont(TTFont("Sans", os.path.join(ubuntu_dir, "Ubuntu-R.ttf")))
    pdfmetrics.registerFont(TTFont("Sans-Bold", os.path.join(ubuntu_dir, "Ubuntu-B.ttf")))
    pdfmetrics.registerFont(TTFont("Sans-Italic", os.path.join(ubuntu_dir, "Ubuntu-RI.ttf")))
    pdfmetrics.registerFont(TTFont("Sans-BoldItalic", os.path.join(ubuntu_dir, "Ubuntu-BI.ttf")))
    pdfmetrics.registerFont(TTFont("Mono", os.path.join(ubuntu_dir, "UbuntuMono-R.ttf")))
    pdfmetrics.registerFont(TTFont("Mono-Bold", os.path.join(ubuntu_dir, "UbuntuMono-B.ttf")))
    pdfmetrics.registerFont(TTFont("Sym", os.path.join(dejavu_dir, "DejaVuSans.ttf")))

    pdfmetrics.registerFontFamily(
        "Sans",
        normal="Sans",
        bold="Sans-Bold",
        italic="Sans-Italic",
        boldItalic="Sans-BoldItalic",
    )
    pdfmetrics.registerFontFamily(
        "Mono",
        normal="Mono",
        bold="Mono-Bold",
        italic="Mono",
        boldItalic="Mono-Bold",
    )


# ---------------------------------------------------------------------------
# Numbered Canvas for "Page X of Y" + Running Header/Footer
# ---------------------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages):
        page_num = self._pageNumber
        self.saveState()

        # Top running header
        y_hdr = PAGE_H - 14 * mm
        self.setStrokeColor(C_RULE)
        self.setLineWidth(0.6)
        self.line(MARGIN_L, y_hdr - 3 * mm, PAGE_W - MARGIN_R, y_hdr - 3 * mm)

        right_text = "  ·  Instructor Course Documentation"
        brand_text = "AGILEX PIPER"
        self.setFont("Sans", 8)
        w_right = self.stringWidth(right_text, "Sans", 8)
        self.setFont("Sans-Bold", 8)
        w_brand = self.stringWidth(brand_text, "Sans-Bold", 8)

        x_start = PAGE_W - MARGIN_R - w_right - w_brand
        self.setFillColor(C_PRIMARY)
        self.drawString(x_start, y_hdr, brand_text)
        self.setFont("Sans", 8)
        self.setFillColor(C_MUTED)
        self.drawString(x_start + w_brand, y_hdr, right_text)

        # Bottom running footer
        y_ftr = 13 * mm
        self.setStrokeColor(C_RULE)
        self.setLineWidth(0.6)
        self.line(MARGIN_L, y_ftr + 4.5 * mm, PAGE_W - MARGIN_R, y_ftr + 4.5 * mm)

        self.setFont("Sans", 8.5)
        self.setFillColor(C_MUTED)
        self.drawCentredString(PAGE_W / 2.0, y_ftr, f"Page {page_num} of {total_pages}")

        self.restoreState()


# ---------------------------------------------------------------------------
# Document Template with TOC Hook
# ---------------------------------------------------------------------------
class PiperDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, pagesize=A4, **kwargs)
        frame = Frame(
            MARGIN_L,
            MARGIN_B,
            CONTENT_W,
            PAGE_H - MARGIN_T - MARGIN_B,
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
            id="main",
        )
        self.addPageTemplates([PageTemplate(id="Normal", frames=[frame])])

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style_name = flowable.style.name
            text = flowable.getPlainText()
            if style_name == "H1":
                self.notify("TOCEntry", (0, text, self.page))
            elif style_name == "DemoTitle":
                # Strip "Lesson Plan — " for clean TOC entry matching reference
                clean = text.replace("Lesson Plan — ", "")
                self.notify("TOCEntry", (1, clean, self.page))


# ---------------------------------------------------------------------------
# Styles & Reusable Components
# ---------------------------------------------------------------------------
def build_styles():
    s = getSampleStyleSheet()
    styles = {}

    styles["CoverEyebrow"] = ParagraphStyle(
        "CoverEyebrow",
        fontName="Sans-Bold",
        fontSize=12,
        leading=16,
        alignment=TA_CENTER,
        textColor=C_PRIMARY,
        spaceAfter=10,
    )
    styles["CoverTitle"] = ParagraphStyle(
        "CoverTitle",
        fontName="Sans-Bold",
        fontSize=38,
        leading=44,
        alignment=TA_CENTER,
        textColor=C_COVER_BLUE,
        spaceAfter=8,
    )
    styles["CoverSubtitle"] = ParagraphStyle(
        "CoverSubtitle",
        fontName="Sans",
        fontSize=18,
        leading=24,
        alignment=TA_CENTER,
        textColor=C_COVER_BLUE,
        spaceAfter=18,
    )
    styles["CoverGuide"] = ParagraphStyle(
        "CoverGuide",
        fontName="Sans",
        fontSize=12.5,
        leading=18,
        alignment=TA_CENTER,
        textColor=C_MUTED,
        spaceAfter=6,
    )
    styles["CoverTopics"] = ParagraphStyle(
        "CoverTopics",
        fontName="Sans",
        fontSize=9.5,
        leading=14,
        alignment=TA_CENTER,
        textColor=C_MUTED,
        spaceAfter=28,
    )
    styles["CoverTagline"] = ParagraphStyle(
        "CoverTagline",
        fontName="Sans-Italic",
        fontSize=9.5,
        leading=14,
        alignment=TA_CENTER,
        textColor=C_MUTED,
    )

    styles["H1"] = ParagraphStyle(
        "H1",
        fontName="Sans-Bold",
        fontSize=15.5,
        leading=21,
        textColor=C_PRIMARY,
        spaceBefore=14,
        spaceAfter=7,
        keepWithNext=True,
    )
    styles["DemoTitle"] = ParagraphStyle(
        "DemoTitle",
        fontName="Sans-Bold",
        fontSize=15.5,
        leading=21,
        textColor=C_PRIMARY,
        spaceBefore=4,
        spaceAfter=8,
        keepWithNext=True,
    )
    styles["H2"] = ParagraphStyle(
        "H2",
        fontName="Sans-Bold",
        fontSize=11.5,
        leading=16,
        textColor=C_PRIMARY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )
    styles["H3"] = ParagraphStyle(
        "H3",
        fontName="Sans-Bold",
        fontSize=10.5,
        leading=15,
        textColor=C_DARK_BLUE,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True,
    )
    styles["Body"] = ParagraphStyle(
        "Body",
        fontName="Sans",
        fontSize=9.6,
        leading=14.2,
        textColor=C_TEXT,
        spaceAfter=6,
    )
    styles["Bullet"] = ParagraphStyle(
        "Bullet",
        fontName="Sans",
        fontSize=9.5,
        leading=14,
        textColor=C_TEXT,
        leftIndent=14,
        firstLineIndent=-9,
        spaceAfter=3.5,
    )
    styles["CheckItem"] = ParagraphStyle(
        "CheckItem",
        fontName="Sans",
        fontSize=9.5,
        leading=14,
        textColor=C_TEXT,
        leftIndent=14,
        firstLineIndent=-14,
        spaceAfter=2.5,
    )
    styles["Code"] = ParagraphStyle(
        "Code",
        fontName="Mono",
        fontSize=8.3,
        leading=11.4,
        textColor=C_TEXT,
    )
    styles["Callout"] = ParagraphStyle(
        "Callout",
        fontName="Sans",
        fontSize=9.2,
        leading=13.6,
        textColor=C_WARN_TXT,
    )
    styles["TH"] = ParagraphStyle(
        "TH",
        fontName="Sans-Bold",
        fontSize=9.0,
        leading=12.5,
        textColor=colors.white,
    )
    styles["TD"] = ParagraphStyle(
        "TD",
        fontName="Sans",
        fontSize=8.8,
        leading=12.5,
        textColor=C_TEXT,
    )
    styles["TDBold"] = ParagraphStyle(
        "TDBold",
        fontName="Sans-Bold",
        fontSize=8.8,
        leading=12.5,
        textColor=C_TEXT,
    )
    styles["TOC0"] = ParagraphStyle(
        "TOC0",
        fontName="Sans-Bold",
        fontSize=9.8,
        leading=16,
        textColor=C_TEXT,
        leftIndent=0,
    )
    styles["TOC1"] = ParagraphStyle(
        "TOC1",
        fontName="Sans",
        fontSize=9.3,
        leading=15,
        textColor=C_TEXT,
        leftIndent=16,
    )
    return styles


def inline_code(text):
    return f'<font name="Mono" size="8.8">{text}</font>'


def make_bullets(items, styles):
    return [Paragraph(f"•  {item}", styles["Bullet"]) for item in items]


def make_checks(items, styles, icon="✓"):
    out = []
    for item in items:
        out.append(
            Paragraph(
                f'<font name="Sym" color="#5C646D">{icon}</font>  {item}',
                styles["CheckItem"],
            )
        )
    return out


def make_code_block(code_str, styles):
    lines = code_str.strip("\n").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html = lines.replace("\n", "<br/>").replace(" ", "&nbsp;")
    p = Paragraph(html, styles["Code"])
    t = Table([[p]], colWidths=[CONTENT_W])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), C_CODE_BG),
                ("LINEBEFORE", (0, 0), (0, -1), 2.5, C_CODE_BAR),
                ("LINEABOVE", (0, 0), (-1, 0), 0.4, C_RULE),
                ("LINEBELOW", (0, -1), (-1, -1), 0.4, C_RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return [t, Spacer(1, 5)]


def make_callout(label, text, styles, icon="★"):
    p = Paragraph(
        f'<font name="Sym">{icon}</font> <b>{label}:</b> {text}',
        styles["Callout"],
    )
    t = Table([[p]], colWidths=[CONTENT_W])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), C_WARN_BG),
                ("LINEBEFORE", (0, 0), (0, -1), 3.0, C_WARN_BAR),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return [Spacer(1, 3), t, Spacer(1, 7)]


def make_table(headers, rows, col_widths, styles):
    data = [[Paragraph(h, styles["TH"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(cell, styles["TD"]) for cell in row])

    t = Table(data, colWidths=col_widths, repeatRows=1)
    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), C_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, C_RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            ts.append(("BACKGROUND", (0, i), (-1, i), C_ROW_ALT))
    t.setStyle(TableStyle(ts))
    return [t, Spacer(1, 7)]


def add_demo(
    story,
    styles,
    number,
    title,
    duration,
    objective,
    materials,
    prerequisites,
    reading,
    outline_sections,
    discussion,
    safety,
):
    story.append(PageBreak())
    story.append(Paragraph(f"Lesson Plan — Demo {number}: {title}", styles["DemoTitle"]))
    story.append(Paragraph(f'<font color="#174A7E"><b>Duration:</b></font>  {duration}', styles["Body"]))
    story.append(Paragraph(f'<font color="#174A7E"><b>Objective:</b></font>  {objective}', styles["Body"]))

    story.append(Paragraph("Materials Needed:", styles["H2"]))
    story.extend(make_checks(materials, styles, "✓"))

    story.append(Paragraph("Prerequisites:", styles["H2"]))
    story.extend(make_checks(prerequisites, styles, "✓"))

    story.append(Paragraph("Associated Reading:", styles["H2"]))
    story.extend(make_checks(reading, styles, "▪"))

    story.append(Paragraph("Lesson Outline:", styles["H2"]))
    for sec_title, sec_code, sec_bullets in outline_sections:
        story.append(Paragraph(sec_title, styles["H3"]))
        if sec_code:
            story.extend(make_code_block(sec_code, styles))
        if sec_bullets:
            story.extend(make_bullets(sec_bullets, styles))

    story.append(Paragraph("Discussion & Reflection", styles["H3"]))
    story.extend(make_bullets(discussion, styles))
    story.extend(make_callout("Safety reminder", safety, styles, icon="⚠"))


# ---------------------------------------------------------------------------
# Build Full Story
# ---------------------------------------------------------------------------
def build_story(styles):
    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 36 * mm))
    story.append(Paragraph("A G I L E X&nbsp;&nbsp;&nbsp;P I P E R", styles["CoverEyebrow"]))
    story.append(Paragraph("PiPER", styles["CoverTitle"]))
    story.append(Paragraph("Dual-Arm 6-DoF Robotic Platform", styles["CoverSubtitle"]))
    story.append(Paragraph("Instructor Course Documentation &amp; Laboratory Guide", styles["CoverGuide"]))
    story.append(
        Paragraph(
            "ROS 2 Humble  ·  RViz2 &amp; MoveIt2  ·  Gazebo &amp; MuJoCo  ·  Hardware Sync  ·  Master–Slave Teleoperation",
            styles["CoverTopics"],
        )
    )
    story.append(Paragraph("Powered by ROS 2 Humble &amp; the piper_sdk Interface", styles["CoverTagline"]))
    story.append(PageBreak())

    # =========================================================================
    # TABLE OF CONTENTS
    # =========================================================================
    story.append(Paragraph("Contents", ParagraphStyle(
        "TOCTitle",
        fontName="Sans-Bold",
        fontSize=16,
        leading=22,
        textColor=C_PRIMARY,
        spaceAfter=10,
    )))
    toc = TableOfContents()
    toc.levelStyles = [styles["TOC0"], styles["TOC1"]]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())

    # =========================================================================
    # SECTION 1: INTRODUCTION
    # =========================================================================
    story.append(Paragraph("1. Introduction &amp; How to Use This Documentation", styles["H1"]))
    story.append(
        Paragraph(
            "This document is a complete instructor and laboratory guide for operating, simulating, and "
            "teleoperating two AgileX PiPER 6-DoF robotic arms under <b>ROS 2 Humble</b> (Ubuntu 22.04). "
            "It consolidates the full end-to-end engineering workflow — from ROS 2 Humble compatibility "
            "verification and CAN bus bring-up to seven classroom-ready demonstrations covering direct GUI "
            "control, MoveIt2 motion planning, Gazebo and MuJoCo physics simulation, hardware-in-the-loop "
            "synchronization, and dual-arm master–slave teleoperation.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "The material is sequenced so that each section builds directly on the previous one:",
            styles["Body"],
        )
    )
    story.extend(
        make_bullets(
            [
                "<b>Sections 2–4</b> — the PiPER platform itself: physical specifications, joint limits, SocketCAN communication, ROS 2 topic architecture, MoveIt2 planning, and simulation engines.",
                "<b>Sections 5–6</b> — the software environment: installing dependencies, activating single and dual CAN buses, ROS 2 Humble compatibility patches applied to the workspace, and reusable command patterns.",
                "<b>Section 7</b> — a troubleshooting reference drawn directly from real hardware and simulation issues resolved during bring-up.",
                "<b>Section 8</b> — a quick-reference glossary of ROS 2, CAN, MoveIt2, and simulation terms.",
                "<b>Section 9</b> — seven self-contained laboratory demonstrations with timings, prerequisites, exact launch commands, discussion questions, and safety reminders.",
            ],
            styles,
        )
    )
    story.append(
        Paragraph(
            '<font color="#174A7E"><b>How to teach this:</b></font> Review Sections 2–4 before powering on '
            "the arms, walk through the ROS 2 Humble setup and CAN bring-up in Sections 5–6 together on the "
            "first lab session, and then run the seven demonstrations in Section 9 in order — progressing from "
            "single-arm RViz slider control through MoveIt2, Gazebo/MuJoCo simulation, hardware mirroring, and "
            "finally dual-arm master–slave teleoperation.",
            styles["Body"],
        )
    )
    story.extend(
        make_callout(
            "Instructor tip",
            "Always run pure-simulation demos (Demos 3 &amp; 4) or verify target joint positions before "
            "enabling hardware synchronization (Demos 5 &amp; 6). Have students record the arm's /arm_status "
            "and /joint_states_single before every live run.",
            styles,
            icon="★",
        )
    )

    # =========================================================================
    # SECTION 2: PLATFORM OVERVIEW
    # =========================================================================
    story.append(Paragraph("2. Platform Overview", styles["H1"]))
    story.append(
        Paragraph(
            "The AgileX PiPER is a lightweight, desktop-scale 6-DoF robotic manipulator equipped with a "
            "parallel electric gripper and a built-in drag-teaching button. It communicates over a high-speed "
            "1 Mbps CAN bus using standard Linux SocketCAN adapters, allowing one or two arms to be controlled "
            "from a single Ubuntu 22.04 workstation running ROS 2 Humble.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "Because the same ROS 2 message interface (" + inline_code("sensor_msgs/msg/JointState") + ") "
            "drives the real hardware driver, RViz2 visualization, MoveIt2 planner, Gazebo simulator, and MuJoCo "
            "simulator, students can seamlessly transition between simulation, real hardware, synchronized "
            "digital-twin execution, and dual-arm master–slave teleoperation.",
            styles["Body"],
        )
    )

    story.append(Paragraph("2.1 Capabilities at a Glance", styles["H2"]))
    story.extend(
        make_table(
            ["Capability Area", "What the Dual-Arm PiPER Platform Can Do"],
            [
                [
                    "<b>Direct Joint &amp; Gripper Control</b>",
                    "Command all 6 revolute joints (radians) and parallel gripper opening (0–0.07 m) at up to 200 Hz via ROS 2 topics or interactive RViz GUI sliders.",
                ],
                [
                    "<b>Motion Planning (MoveIt2)</b>",
                    "Plan collision-free trajectories for the 6-DoF arm and gripper using interactive 3D end-effector markers in RViz2 with velocity/acceleration scaling.",
                ],
                [
                    "<b>Physics Simulation</b>",
                    "Simulate full dynamics and ros2_control trajectory execution in Gazebo Classic or fast modern MuJoCo with interactive 3D viewing.",
                ],
                [
                    "<b>Digital-Twin Hardware Sync</b>",
                    "Mirror Gazebo or MuJoCo trajectories onto the physical PiPER arm in real time by bridging /joint_states to the CAN driver.",
                ],
                [
                    "<b>Dual-Arm Teleoperation</b>",
                    "Operate Arm 1 (can0) in drag-teaching mode as a physical Master while Arm 2 (can1) mirrors all 6 joints and gripper as a Slave, with live side-by-side RViz visualization.",
                ],
            ],
            [45 * mm, CONTENT_W - 45 * mm],
            styles,
        )
    )

    story.append(Paragraph("2.2 Physical &amp; Technical Specifications", styles["H2"]))
    story.extend(
        make_table(
            ["Parameter", "Specification"],
            [
                ["Form factor", "Desktop 6-DoF articulated manipulator with parallel electric gripper (dual-arm setup)"],
                ["Degrees of freedom", "6 revolute arm joints (joint1–joint6) + 1 actuated parallel gripper (joint7/joint8)"],
                ["Communication bus", "SocketCAN over USB-to-CAN (gs_usb, 1,000,000 bps / 1 Mbps)"],
                ["Dual-arm interfaces", "can0 (Arm 1 / Left / Master) and can1 (Arm 2 / Right / Slave)"],
                ["Host OS &amp; Middleware", "Ubuntu 22.04 LTS (Jammy) with ROS 2 Humble Hawksbill"],
                ["Python &amp; Driver SDK", "Python 3.10+, python-can (4.6.1), piper_sdk (0.6.2), mujoco"],
                ["URDF DH version", "piper_description.urdf (firmware &gt;= S-V1.6-3, 2° offset on joint2/joint3)"],
                ["Feedback rate", "200 Hz joint state, end-effector pose, and arm status telemetry"],
            ],
            [48 * mm, CONTENT_W - 48 * mm],
            styles,
        )
    )

    # =========================================================================
    # SECTION 3: HARDWARE & SOFTWARE ARCHITECTURE
    # =========================================================================
    story.append(Paragraph("3. Hardware &amp; Software Architecture", styles["H1"]))

    story.append(Paragraph("3.1 Physical Layout", styles["H2"]))
    story.append(
        Paragraph(
            "Each PiPER arm consists of a fixed base (" + inline_code("base_link") + "), six serial revolute "
            "joints (" + inline_code("joint1") + " through " + inline_code("joint6") + "), a gripper mounting "
            "flange (" + inline_code("gripper_base") + "), and two symmetric prismatic gripper fingers "
            "(" + inline_code("link7") + " and " + inline_code("link8") + ", driven by " + inline_code("joint7")
            + " and " + inline_code("joint8") + "). A physical teach button on the arm toggles drag-teaching "
            "mode (" + inline_code("ctrl_mode = 2") + "), allowing the arm to be moved freely by hand for "
            "positioning or master–slave teleoperation.",
            styles["Body"],
        )
    )

    story.append(Paragraph("3.2 ROS 2 Control &amp; Telemetry Interface", styles["H2"]))
    story.extend(
        make_table(
            ["Topic / Service", "Message Type", "Purpose"],
            [
                [inline_code("/joint_states_single"), inline_code("sensor_msgs/JointState"), "200 Hz live feedback of joint1–joint6, gripper, joint7, and joint8."],
                [inline_code("/joint_states"), inline_code("sensor_msgs/JointState"), "Remapped command input for piper_single_ctrl (joint_ctrl_single)."],
                [inline_code("/arm_status"), inline_code("piper_msgs/PiperStatusMsg"), "Control mode, arm status, teach status, motion status, and error flags."],
                [inline_code("/end_pose") + " / " + inline_code("/end_pose_stamped"), inline_code("geometry_msgs/Pose(Stamped)"), "Real-time end-effector Cartesian position and quaternion orientation."],
                [inline_code("/pos_cmd"), inline_code("piper_msgs/PosCmd"), "Direct end-effector Cartesian pose and gripper command input."],
                [inline_code("/enable_srv"), inline_code("piper_msgs/srv/Enable"), "Service to enable (true) or disable (false) motor torque."],
            ],
            [46 * mm, 46 * mm, CONTENT_W - 92 * mm],
            styles,
        )
    )

    story.append(Paragraph("3.3 System Architecture (Host PC → SocketCAN → PiPER Arms)", styles["H2"]))
    story.append(
        Paragraph(
            "Every PiPER arm connects to the Ubuntu workstation through its own USB-to-CAN adapter. "
            "Understanding this layered pipeline clarifies every simulation, planning, and teleop demo:",
            styles["Body"],
        )
    )
    story.extend(
        make_bullets(
            [
                "<b>SocketCAN Layer:</b> The Linux kernel exposes each adapter as a network interface (" + inline_code("can0") + ", " + inline_code("can1") + ") at 1,000,000 bps.",
                "<b>Driver Node (" + inline_code("piper_single_ctrl") + "):</b> Uses " + inline_code("piper_sdk") + " to publish 200 Hz telemetry and convert incoming " + inline_code("JointState") + " commands into CAN frames (" + inline_code("MotionCtrl_2") + ", " + inline_code("JointCtrl") + ", " + inline_code("GripperCtrl") + ").",
                "<b>High-Level Layer:</b> RViz GUI sliders, MoveIt2, Gazebo, MuJoCo, or a second PiPER Master node publish or subscribe to standard " + inline_code("JointState") + " topics.",
            ],
            styles,
        )
    )
    story.append(
        Paragraph(
            '<font color="#174A7E"><b>Why this matters:</b></font> Because all layers speak standard ROS 2 '
            + inline_code("JointState") + " messages, switching between RViz sliders, MoveIt2, Gazebo, MuJoCo, "
            "or a Master arm requires zero firmware changes — only topic remapping.",
            styles["Body"],
        )
    )

    story.append(Paragraph("3.4 The 6 Arm Joints &amp; Parallel Gripper", styles["H2"]))
    story.extend(
        make_table(
            ["Joint", "Type", "Limits (rad / m)", "Max Vel", "Function"],
            [
                [inline_code("joint1"), "Revolute", "-2.618 to +2.618 rad", "5.0 rad/s", "Base yaw rotation"],
                [inline_code("joint2"), "Revolute", "0.000 to +3.140 rad", "5.0 rad/s", "Shoulder pitch"],
                [inline_code("joint3"), "Revolute", "-2.967 to 0.000 rad", "5.0 rad/s", "Elbow pitch"],
                [inline_code("joint4"), "Revolute", "-1.745 to +1.745 rad", "5.0 rad/s", "Forearm roll"],
                [inline_code("joint5"), "Revolute", "-1.220 to +1.220 rad", "5.0 rad/s", "Wrist pitch"],
                [inline_code("joint6"), "Revolute", "-2.094 to +2.094 rad", "3.0 rad/s", "Wrist roll / flange"],
                [inline_code("joint7"), "Prismatic", "0.000 to +0.035 m", "1.0 m/s", "Left gripper finger (half-stroke)"],
                [inline_code("joint8"), "Prismatic", "-0.035 to 0.000 m", "1.0 m/s", "Right gripper finger (mirrors -joint7)"],
            ],
            [22 * mm, 22 * mm, 40 * mm, 24 * mm, CONTENT_W - 108 * mm],
            styles,
        )
    )
    story.extend(
        make_callout(
            "Gripper scaling (gripper_val_mutiple)",
            "In URDF/RViz, joint7 moves from 0 to 0.035–0.04 m (one finger's half-stroke), while the real "
            "PiPER gripper measures total stroke (0 to 0.07–0.08 m). Use gripper_val_mutiple:=2 when "
            "commanding from RViz/MoveIt2/Gazebo, and gripper_val_mutiple:=1 when commanding raw meters or "
            "mirroring a Master PiPER arm.",
            styles,
            icon="⚠",
        )
    )

    # =========================================================================
    # SECTION 4: CORE CONCEPTS
    # =========================================================================
    story.append(Paragraph("4. Core Concepts: Control, Planning, Simulation &amp; Teleop", styles["H1"]))

    story.append(Paragraph("4.1 Control Modes &amp; Continuous Command Streaming", styles["H2"]))
    story.append(
        Paragraph(
            "PiPER reports its internal state on " + inline_code("/arm_status") + ". Key "
            + inline_code("ctrl_mode") + " values are: " + inline_code("0") + " (Standby), "
            + inline_code("1") + " (CAN command control), and " + inline_code("2") + " (Drag-teaching mode). "
            "When transitioning from drag-teaching to CAN control, the arm must first exit teaching mode "
            "via the physical teach button, be enabled via " + inline_code("/enable_srv") + ", and receive a "
            "continuous stream of " + inline_code("JointState") + " messages (e.g., 10–200 Hz) rather than a "
            "single one-shot frame.",
            styles["Body"],
        )
    )

    story.append(Paragraph("4.2 RViz2 &amp; MoveIt2 Motion Planning", styles["H2"]))
    story.extend(
        make_bullets(
            [
                "<b>GUI Slider Mode:</b> " + inline_code("joint_state_publisher_gui") + " publishes slider positions directly to " + inline_code("/joint_states") + " at 200 Hz, ideal for quick single-joint testing.",
                "<b>MoveIt2 Real-Robot Mode (" + inline_code("demo.launch.py") + "):</b> Uses " + inline_code("mock_components/GenericSystem") + " to execute planned trajectories locally and publish " + inline_code("/joint_states") + ", which " + inline_code("piper_single_ctrl") + " forwards to the real arm.",
                "<b>MoveIt2 Gazebo Mode (" + inline_code("piper_moveit.launch.py") + "):</b> Launches " + inline_code("move_group") + " and RViz2 with " + inline_code("use_sim_time:=true") + " and connects to Gazebo's " + inline_code("FollowJointTrajectory") + " action servers.",
            ],
            styles,
        )
    )

    story.append(Paragraph("4.3 Gazebo vs. MuJoCo Physics Simulation", styles["H2"]))
    story.extend(
        make_table(
            ["Feature", "Gazebo Classic (piper_gazebo)", "MuJoCo (piper_mujoco)"],
            [
                ["Controller stack", "gazebo_ros2_control + joint_trajectory_controller + joint_state_broadcaster", "Direct Python node subscribing to /joint_states with PD position actuators"],
                ["Gripper mirroring", "joint8_ctrl.py mirrors /gripper_controller/controller_state to gripper8_controller", "piper_mujoco_ctrl.py mirrors joint8 = -joint7 internally at 100 Hz"],
                ["MoveIt2 launch", "piper_with_gripper_moveit/piper_moveit.launch.py (after Gazebo)", "piper_with_gripper_moveit/demo.launch.py (before or alongside MuJoCo)"],
                ["Best used for", "Full ros2_control action server testing, ROS 2 sim-time workflows", "Fast, lightweight physics visualization and rapid trajectory checking"],
            ],
            [32 * mm, 67 * mm, CONTENT_W - 99 * mm],
            styles,
        )
    )

    story.append(Paragraph("4.4 Hardware-in-the-Loop Mirroring &amp; Master–Slave Teleoperation", styles["H2"]))
    story.append(
        Paragraph(
            "Because " + inline_code("start_single_piper.launch.py") + " subscribes to "
            + inline_code("/joint_states") + ", running it alongside Gazebo+MoveIt2 (Demo 5) or "
            "MuJoCo+MoveIt2 (Demo 6) automatically mirrors the simulated trajectory onto the real hardware. "
            "In Demo 7, the same mechanism connects two physical PiPER arms: Arm 1 (" + inline_code("can0")
            + ") runs with " + inline_code("auto_enable:=false") + " in drag-teaching mode and publishes "
            + inline_code("/master/joint_states") + ", while Arm 2 (" + inline_code("can1") + ") runs with "
            + inline_code("auto_enable:=true") + " and subscribes directly to "
            + inline_code("/master/joint_states") + ".",
            styles["Body"],
        )
    )

    # =========================================================================
    # SECTION 5: SOFTWARE SETUP
    # =========================================================================
    story.append(Paragraph("5. Software Setup (First Hands-On Session)", styles["H1"]))
    story.append(
        Paragraph(
            "Complete this setup once on the Ubuntu 22.04 workstation before running any demonstration.",
            styles["Body"],
        )
    )

    story.append(Paragraph("5.1 Prerequisites &amp; Dependencies", styles["H2"]))
    story.extend(
        make_code_block(
            """# ROS 2 Humble core, MoveIt2, ros2_control, and Gazebo packages
sudo apt update && sudo apt install -y \\
  can-utils ethtool \\
  ros-humble-moveit ros-humble-ros2-control ros-humble-ros2-controllers \\
  ros-humble-controller-manager ros-humble-gazebo-ros-pkgs \\
  ros-humble-gazebo-ros2-control ros-humble-joint-state-publisher-gui \\
  ros-humble-robot-state-publisher ros-humble-xacro

# Python hardware & MuJoCo dependencies
pip3 install python-can piper_sdk scipy mujoco""",
            styles,
        )
    )

    story.append(Paragraph("5.2 CAN Interface Configuration", styles["H2"]))
    story.append(
        Paragraph(
            "Activate each connected USB-to-CAN adapter at 1,000,000 bps (1 Mbps) after every reboot or USB reconnect:",
            styles["Body"],
        )
    )
    story.extend(
        make_code_block(
            """# Single arm (can0)
sudo ip link set can0 type can bitrate 1000000 && sudo ip link set can0 up

# Second arm for dual-arm / teleoperation (can1)
sudo ip link set can1 type can bitrate 1000000 && sudo ip link set can1 up

# Verify both interfaces are UP and ERROR-ACTIVE
ip -details link show type can""",
            styles,
        )
    )

    story.append(Paragraph("5.3 Workspace Build &amp; ROS 2 Humble Compatibility Patches", styles["H2"]))
    story.append(
        Paragraph(
            "The " + inline_code("piper_ros") + " workspace (branch " + inline_code("humble") + ") was "
            "audited and patched for full ROS 2 Humble compatibility across all 8 packages:",
            styles["Body"],
        )
    )
    story.extend(
        make_bullets(
            [
                "<b>MoveIt2 parameter types:</b> Converted integer " + inline_code("max_acceleration: 0") + " to float " + inline_code("0.0") + " in both MoveIt2 " + inline_code("joint_limits.yaml") + " files and removed duplicate YAML keys in " + inline_code("moveit_controllers.yaml") + ".",
                "<b>Xacro deprecation fix:</b> Replaced " + inline_code("load_yaml()") + " with " + inline_code("xacro.load_yaml()") + " in both " + inline_code("piper.ros2_control.xacro") + " files, and trimmed whitespace in Gazebo " + inline_code("&lt;parameters&gt;") + " tags.",
                "<b>Gazebo controller &amp; executable fixes:</b> Added execute permission (" + inline_code("chmod +x") + ") to " + inline_code("joint8_ctrl.py") + " and removed non-existent gripper joints from " + inline_code("ros2_no_gripper_controllers.yaml") + ".",
                "<b>Modern MuJoCo migration:</b> Upgraded " + inline_code("piper_mujoco_ctrl.py") + " and " + inline_code("piper_no_gripper_mujoco_ctrl.py") + " from deprecated " + inline_code("mujoco_py") + " to DeepMind's official " + inline_code("mujoco") + " + " + inline_code("mujoco.viewer") + " with 25 physics substeps per 100 Hz tick.",
                "<b>Driver &amp; Dual-Arm RViz enhancements:</b> Guarded double " + inline_code("rclpy.shutdown()") + " calls, added " + inline_code("joint7") + "/" + inline_code("joint8") + " publishing in " + inline_code("piper_ctrl_single_node.py") + " so gripper fingers render live in RViz, fixed the " + inline_code("gripper_exist") + " typo and service remappings in " + inline_code("start_two_piper.launch.py") + ", and added " + inline_code("view_master_slave_rviz.launch.py") + " with pre-configured " + inline_code("master_slave.rviz") + ".",
            ],
            styles,
        )
    )
    story.extend(
        make_code_block(
            """cd ~/piper_ros/piper_ros
colcon build --symlink-install
source install/setup.bash""",
            styles,
        )
    )

    story.append(Paragraph("5.4 Running Any Demo", styles["H2"]))
    story.append(
        Paragraph(
            "In every new terminal, always source the workspace before launching nodes. For MoveIt2 demos, "
            "prefix with " + inline_code("LC_NUMERIC=en_US.UTF-8") + " to prevent locale-dependent float parsing errors:",
            styles["Body"],
        )
    )
    story.extend(
        make_code_block(
            """cd ~/piper_ros/piper_ros
source install/setup.bash""",
            styles,
        )
    )

    story.append(Paragraph("5.5 Safety Guidelines for the Laboratory", styles["H2"]))
    story.extend(
        make_bullets(
            [
                "<b>Clear workspace:</b> Keep at least a full arm's reach clear around each PiPER base before enabling motors.",
                "<b>Emergency stop:</b> Keep the power switch / e-stop within immediate reach of one designated operator at all times.",
                "<b>Support before disabling:</b> Always hold the arm with one hand before calling " + inline_code("enable_request: false") + " — motor torque drops immediately.",
                "<b>Zero-pose jump awareness:</b> Gazebo and MuJoCo spawn at all-zero joint angles. Before enabling hardware sync (Demos 5 &amp; 6), verify the real arm has a clear path to the zero pose.",
                "<b>Master–Slave start alignment:</b> In Demo 7, position both arms in a similar initial pose before starting the Slave node so it does not snap rapidly to match the Master.",
            ],
            styles,
        )
    )

    # =========================================================================
    # SECTION 6: COMMON COMMAND PATTERNS
    # =========================================================================
    story.append(Paragraph("6. Common Command Patterns (Read Once, Reused Everywhere)", styles["H1"]))
    story.append(
        Paragraph(
            "Three command patterns appear across multiple demonstrations. Reviewing them once here keeps "
            "each lesson plan concise.",
            styles["Body"],
        )
    )

    story.append(Paragraph("6.1 Checking Arm Status &amp; Enabling / Disabling Torque", styles["H2"]))
    story.extend(
        make_code_block(
            """# Inspect current mode and error flags (confirm arm_status: 0, err_code: 0)
ros2 topic echo /arm_status --once

# Enable motor torque
ros2 service call /enable_srv piper_msgs/srv/Enable "{enable_request: true}"

# Disable motor torque (support the arm by hand first!)
ros2 service call /enable_srv piper_msgs/srv/Enable "{enable_request: false}" """,
            styles,
        )
    )

    story.append(Paragraph("6.2 Safe Manual Joint &amp; Gripper Command (10% Speed)", styles["H2"]))
    story.append(
        Paragraph(
            "Always publish a continuous stream (e.g., " + inline_code("-r 10 --times 30") + ") and include "
            "all six arm joints (" + inline_code("joint1") + "–" + inline_code("joint6") + ") — any omitted "
            "arm joint defaults to " + inline_code("0.0") + " in " + inline_code("piper_ctrl_single_node.py") + ".",
            styles["Body"],
        )
    )
    story.extend(
        make_code_block(
            """ros2 topic pub -r 10 --times 30 /joint_states sensor_msgs/msg/JointState "{
  header: {frame_id: 'piper_single'},
  name: ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6', 'joint7'],
  position: [0.0, 0.3, -0.3, 0.0, 0.3, 0.0, 0.07],
  velocity: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 10.0],
  effort: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
}" """,
            styles,
        )
    )

    story.append(Paragraph("6.3 Dual-Arm Independent Control Launch", styles["H2"]))
    story.extend(
        make_code_block(
            """ros2 launch piper start_two_piper.launch.py \\
  can_left_port:=can0 can_right_port:=can1 auto_enable:=false""",
            styles,
        )
    )
    story.append(
        Paragraph(
            "Exposes independent namespaces: " + inline_code("/enable_srv_left") + ", "
            + inline_code("/enable_srv_right") + ", " + inline_code("/joint_ctrl_cmd_left") + ", "
            + inline_code("/joint_ctrl_cmd_right") + ", " + inline_code("/arm_status_left") + ", and "
            + inline_code("/arm_status_right") + ".",
            styles["Body"],
        )
    )

    # =========================================================================
    # SECTION 7: TROUBLESHOOTING REFERENCE
    # =========================================================================
    story.append(Paragraph("7. Troubleshooting Reference", styles["H1"]))
    story.extend(
        make_table(
            ["Symptom", "Likely Cause / Fix"],
            [
                [
                    "Arm does not move after publishing " + inline_code("--once"),
                    "PiPER requires a continuous command stream (use -r 10 --times 30) and must be out of drag-teaching mode (ctrl_mode: 1, teach_status: 0 or 2) with enable_srv returning True.",
                ],
                [
                    inline_code("executable 'joint8_ctrl.py' not found"),
                    "The script lacked execute permission under --symlink-install. Fixed via chmod +x src/piper_sim/piper_gazebo/scripts/joint8_ctrl.py.",
                ],
                [
                    "MuJoCo arm moves very slowly",
                    "High XML joint damping with too few physics substeps per tick. Fixed by stepping 25 substeps per 100 Hz tick inside viewer.lock().",
                ],
                [
                    "Robots do not appear in Dual RViz",
                    "Missing TF Prefix (master / slave) or Volatile durability on RobotModel. Fixed by loading pre-configured rviz/master_slave.rviz.",
                ],
                [
                    "Gripper fingers missing in RViz",
                    "piper_ctrl_single_node.py only published 'gripper', not joint7/joint8. Fixed by publishing joint7 (+gripper/2) and joint8 (-gripper/2) alongside gripper.",
                ],
                [
                    "MoveIt2 error: Expected double, got string / int",
                    "Set LC_NUMERIC=en_US.UTF-8 before launching MoveIt2, and ensure all joint_limits.yaml values use floats (0.0, not 0).",
                ],
                [
                    "CAN error / 'can0 is loss'",
                    "USB-to-CAN adapter unplugged or interface DOWN. Re-run sudo ip link set can0 type can bitrate 1000000 && sudo ip link set can0 up and power-cycle the arm if needed.",
                ],
            ],
            [52 * mm, CONTENT_W - 52 * mm],
            styles,
        )
    )

    # =========================================================================
    # SECTION 8: QUICK-REFERENCE GLOSSARY
    # =========================================================================
    story.append(Paragraph("8. Quick-Reference Glossary", styles["H1"]))
    story.extend(
        make_table(
            ["Term", "Definition"],
            [
                ["ROS 2 Humble", "Long-term support (LTS) ROS 2 distribution for Ubuntu 22.04 used across this workspace."],
                ["SocketCAN", "Linux kernel subsystem that exposes CAN bus adapters as standard network interfaces (can0, can1)."],
                ["URDF / Xacro", "XML formats describing the robot's links, joints, meshes, inertia, and ros2_control plugins."],
                ["RViz2", "3D visualization tool for displaying robot models, TF frames, and MoveIt2 motion plans."],
                ["MoveIt2", "ROS 2 motion planning framework providing inverse kinematics, collision checking, and trajectory execution."],
                ["ros2_control", "Hardware abstraction and controller manager framework used by Gazebo and MoveIt2."],
                ["Gazebo Classic", "Physics simulator integrated via gazebo_ros2_control to simulate dynamics and controllers."],
                ["MuJoCo", "Fast, accurate physics engine used via DeepMind's official Python bindings and interactive viewer."],
                ["Drag-Teaching Mode", "PiPER hardware mode (ctrl_mode: 2) where joints move freely by hand while streaming live encoder angles."],
                ["Master–Slave Teleop", "Control topology where a human moves the Master arm (can0) by hand and the Slave arm (can1) mirrors it."],
                ["TF Prefix", "Namespace prefix (e.g., master/, slave/) allowing multiple identical robots to coexist in one TF tree."],
            ],
            [42 * mm, CONTENT_W - 42 * mm],
            styles,
        )
    )

    # =========================================================================
    # SECTION 9: GUIDED LABORATORY DEMONSTRATIONS
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("9. Guided Laboratory Demonstrations", styles["H1"]))
    story.append(
        Paragraph(
            "This section contains seven self-contained laboratory demonstrations covering every verified "
            "operating mode of the AgileX PiPER dual-arm platform on ROS 2 Humble. Each lesson plan includes "
            "a target duration, learning objective, materials, prerequisites, exact terminal commands, "
            "discussion questions, and a safety reminder.",
            styles["Body"],
        )
    )
    story.extend(
        make_callout(
            "Instructor tip",
            "Before starting any new demo, press Ctrl+C in all terminals from the previous demo so old "
            "publishers on /joint_states do not conflict with the next setup.",
            styles,
            icon="★",
        )
    )

    story.append(Paragraph("At a Glance", styles["H2"]))
    story.extend(
        make_table(
            ["Demo", "Title", "Focus", "Duration"],
            [
                ["1", "PiPER Hardware with RViz + GUI Sliders", "Direct joint &amp; gripper control", "25 min"],
                ["2", "PiPER Hardware with RViz + MoveIt2", "3D IK planning on real arm", "35 min"],
                ["3", "PiPER Simulation (Gazebo) with RViz + MoveIt2", "Gazebo + ros2_control + MoveIt2", "35 min"],
                ["4", "PiPER Simulation (MuJoCo) with RViz + MoveIt2", "Modern MuJoCo + MoveIt2", "30 min"],
                ["5", "Gazebo + RViz + MoveIt2 + Hardware Sync", "Gazebo digital-twin mirroring", "35 min"],
                ["6", "MuJoCo + RViz + MoveIt2 + Hardware Sync", "MuJoCo digital-twin mirroring", "35 min"],
                ["7", "Dual-Arm PiPER Teleoperation (Master–Slave)", "2-arm mirroring + Dual RViz", "45 min"],
            ],
            [14 * mm, 76 * mm, 52 * mm, CONTENT_W - 142 * mm],
            styles,
        )
    )

    # --- DEMO 1 ---
    add_demo(
        story,
        styles,
        number=1,
        title="PiPER Hardware with RViz + GUI Sliders",
        duration="25 minutes",
        objective="Establish live interactive control of the physical PiPER arm and gripper using RViz2 and joint_state_publisher_gui sliders.",
        materials=[
            "1× AgileX PiPER arm powered on and connected via USB-to-CAN (can0)",
            "Ubuntu 22.04 workstation with ROS 2 Humble and built piper_ros workspace",
            "Clear desktop workspace around the arm",
        ],
        prerequisites=[
            "Software setup complete (§5) and can0 activated at 1,000,000 bps",
            "Arm exited from drag-teaching mode (teach_status: 0 or 2)",
        ],
        reading=[
            "§3.4 The 6 Arm Joints &amp; Parallel Gripper",
            "§5.2 CAN Interface Configuration",
            "§5.5 Safety Guidelines",
        ],
        outline_sections=[
            (
                "1. Launch Driver + RViz + GUI Sliders (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch piper start_single_piper_rviz.launch.py \\
  can_port:=can0 auto_enable:=true gripper_val_mutiple:=2""",
                [
                    "The launch file starts robot_state_publisher, joint_state_publisher_gui (at 200 Hz), rviz2, and piper_single_ctrl.",
                    "Confirm the arm enables smoothly and the 3D URDF model appears in RViz2.",
                ],
            ),
            (
                "2. Exercise Individual Joints &amp; Gripper (10 minutes)",
                None,
                [
                    "Drag sliders for joint1 through joint6 slowly one at a time and observe the physical arm mirroring RViz2.",
                    "Drag the joint7 slider between 0.0 and 0.035 m — because gripper_val_mutiple:=2, the real gripper opens across its full 0–0.07 m travel.",
                ],
            ),
            (
                "3. Inspect Live Telemetry &amp; Shutdown (5 minutes)",
                """ros2 topic echo /joint_states_single --once
ros2 topic echo /arm_status --once""",
                [
                    "Compare commanded /joint_states values against actual encoder feedback on /joint_states_single.",
                    "Support the arm if disabling, then press Ctrl+C to shut down cleanly.",
                ],
            ),
        ],
        discussion=[
            "Why is gripper_val_mutiple set to 2 when driving from RViz sliders instead of 1?",
            "What happens inside piper_ctrl_single_node.py if you drag a slider too quickly across a large angle?",
        ],
        safety="Move one slider at a time with small increments. Keep fingers away from the parallel gripper jaws and elbow pinch points.",
    )

    # --- DEMO 2 ---
    add_demo(
        story,
        styles,
        number=2,
        title="PiPER Hardware with RViz + MoveIt2",
        duration="35 minutes",
        objective="Plan and execute smooth, collision-aware 3D end-effector trajectories on the physical PiPER arm using MoveIt2 and RViz2.",
        materials=[
            "1× AgileX PiPER arm on can0 (out of drag-teaching mode)",
            "Ubuntu 22.04 workstation with ROS 2 Humble and MoveIt2 installed",
        ],
        prerequisites=[
            "Demo 1 completed (CAN communication and enabling verified)",
            "§4.2 RViz2 &amp; MoveIt2 Motion Planning read",
        ],
        reading=[
            "§4.2 RViz2 &amp; MoveIt2 Motion Planning",
            "§5.3 ROS 2 Humble Compatibility Patches",
        ],
        outline_sections=[
            (
                "1. Start the PiPER Hardware Driver — Terminal 1 (5 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch piper start_single_piper.launch.py \\
  can_port:=can0 auto_enable:=true gripper_val_mutiple:=2""",
                [
                    "The driver enables the arm and listens on /joint_states (remapped from joint_ctrl_single).",
                ],
            ),
            (
                "2. Launch MoveIt2 + RViz2 — Terminal 2 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
LC_NUMERIC=en_US.UTF-8 ros2 launch piper_with_gripper_moveit demo.launch.py""",
                [
                    "Wait until the MotionPlanning panel loads and the interactive 3D marker (arrows + rings) appears on the end-effector.",
                ],
            ),
            (
                "3. Plan &amp; Execute Arm and Gripper Trajectories (20 minutes)",
                None,
                [
                    "With Planning Group set to arm, drag the 3D marker to a reachable nearby pose.",
                    "Click Plan first to preview the animated ghost trajectory, then click Execute (or Plan &amp; Execute) to move the real arm.",
                    "Switch Planning Group to gripper, choose open/close target states, and click Plan &amp; Execute to actuate the real gripper.",
                    "Adjust the Velocity Scaling slider (default 0.1) to compare slow vs. moderate execution speeds.",
                ],
            ),
        ],
        discussion=[
            "How does MoveIt2's IK solver decide joint1–joint6 angles from a 3D end-effector pose?",
            "Why should students always click Plan before Execute on real hardware?",
        ],
        safety="Always preview the planned path in RViz2 before clicking Execute. Keep Velocity Scaling at 0.1–0.3 during classroom sessions.",
    )

    # --- DEMO 3 ---
    add_demo(
        story,
        styles,
        number=3,
        title="PiPER Simulation (Gazebo) with RViz + MoveIt2",
        duration="35 minutes",
        objective="Simulate the PiPER arm with full physics and ros2_control trajectory controllers in Gazebo Classic, driven by MoveIt2 in RViz2 (no real hardware required).",
        materials=[
            "Ubuntu 22.04 workstation with Gazebo Classic, gazebo_ros2_control, and MoveIt2",
            "Built piper_ros workspace (with executable joint8_ctrl.py)",
        ],
        prerequisites=[
            "§4.3 Gazebo vs. MuJoCo Physics Simulation read",
            "No physical PiPER driver running (pure simulation)",
        ],
        reading=[
            "§4.3 Gazebo vs. MuJoCo Physics Simulation",
            "§7 Troubleshooting Reference",
        ],
        outline_sections=[
            (
                "1. Launch Gazebo &amp; Spawn PiPER — Terminal 1 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch piper_gazebo piper_gazebo.launch.py""",
                [
                    "Wait until the robot spawns in Gazebo and Terminal 1 confirms joint_state_broadcaster, arm_controller, gripper_controller, and gripper8_controller are active.",
                    "joint8_ctrl.py automatically mirrors joint7 commands to joint8 so both gripper fingers move symmetrically.",
                ],
            ),
            (
                "2. Launch MoveIt2 for Gazebo — Terminal 2 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
LC_NUMERIC=en_US.UTF-8 ros2 launch piper_with_gripper_moveit piper_moveit.launch.py""",
                [
                    "Note: use piper_moveit.launch.py (not demo.launch.py) so MoveIt2 uses simulation time (use_sim_time:=true) and connects to Gazebo's controllers.",
                ],
            ),
            (
                "3. Plan, Execute &amp; Observe Dynamics (15 minutes)",
                None,
                [
                    "Drag the end-effector marker in RViz2 and click Plan &amp; Execute — observe the simulated arm moving under gravity and physics in Gazebo.",
                    "Switch Planning Group to gripper and test opening and closing both fingers in Gazebo.",
                ],
            ),
        ],
        discussion=[
            "Why must Gazebo finish loading controllers before piper_moveit.launch.py is started?",
            "What is the architectural difference between demo.launch.py (Demo 2) and piper_moveit.launch.py (Demo 3)?",
        ],
        safety="Pure simulation — no physical robot motion occurs in this demo. Verify no hardware driver node is running in the background.",
    )

    # --- DEMO 4 ---
    add_demo(
        story,
        styles,
        number=4,
        title="PiPER Simulation (MuJoCo) with RViz + MoveIt2",
        duration="30 minutes",
        objective="Run fast, lightweight physics simulation of the PiPER arm in modern MuJoCo driven in real time by MoveIt2 and RViz2.",
        materials=[
            "Ubuntu 22.04 workstation with DeepMind's mujoco Python package installed",
            "Built piper_ros workspace with updated piper_mujoco_ctrl.py",
        ],
        prerequisites=[
            "pip3 install mujoco completed (§5.1)",
            "§4.3 Gazebo vs. MuJoCo Physics Simulation read",
        ],
        reading=[
            "§4.3 Gazebo vs. MuJoCo Physics Simulation",
            "§5.3 Workspace Build &amp; ROS 2 Humble Compatibility Patches",
        ],
        outline_sections=[
            (
                "1. Launch MoveIt2 + RViz2 — Terminal 1 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
LC_NUMERIC=en_US.UTF-8 ros2 launch piper_with_gripper_moveit demo.launch.py""",
                [
                    "MoveIt2 publishes planned joint trajectories to /joint_states.",
                    "(Alternative: run ros2 launch piper_description display_urdf.launch.py to drive MuJoCo with GUI sliders instead of MoveIt2.)",
                ],
            ),
            (
                "2. Launch the MuJoCo Viewer Node — Terminal 2 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 run piper_mujoco piper_mujoco_ctrl.py""",
                [
                    "Confirm Terminal 2 logs Loading MuJoCo model and Receiving /joint_states.",
                    "The interactive MuJoCo viewer opens and steps 25 physics substeps per 100 Hz tick for responsive real-time tracking.",
                ],
            ),
            (
                "3. Plan &amp; Execute in RViz2, Observe in MuJoCo (10 minutes)",
                None,
                [
                    "Drag the 3D marker in RViz2 and click Plan &amp; Execute; watch the MuJoCo arm and mirrored gripper (joint8 = -joint7) follow smoothly.",
                    "Close the MuJoCo viewer window or press Ctrl+C in both terminals when finished.",
                ],
            ),
        ],
        discussion=[
            "Why did increasing physics substeps from 5 to 25 make MuJoCo tracking much more responsive without overloading the CPU?",
            "When would you choose MuJoCo over Gazebo for robotics research or imitation learning?",
        ],
        safety="Pure simulation — no physical robot motion occurs in this demo.",
    )

    # --- DEMO 5 ---
    add_demo(
        story,
        styles,
        number=5,
        title="PiPER Simulation (Gazebo) with RViz + MoveIt2 + Hardware Sync",
        duration="35 minutes",
        objective="Synchronize a live Gazebo + MoveIt2 simulation with the physical PiPER arm so both the simulated digital twin and real hardware execute planned trajectories together.",
        materials=[
            "1× AgileX PiPER arm on can0 (out of drag-teaching mode, clear workspace)",
            "Ubuntu 22.04 workstation with Gazebo, MoveIt2, and piper_ros",
        ],
        prerequisites=[
            "Demo 2 (MoveIt2 on hardware) and Demo 3 (Gazebo + MoveIt2) both verified",
            "§5.5 Safety Guidelines (zero-pose jump warning) read",
        ],
        reading=[
            "§4.4 Hardware-in-the-Loop Mirroring",
            "§5.5 Safety Guidelines",
        ],
        outline_sections=[
            (
                "1. Start Gazebo First — Terminal 1 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch piper_gazebo piper_gazebo.launch.py""",
                [
                    "Wait until the arm spawns at the zero pose and all controllers are active.",
                ],
            ),
            (
                "2. Start MoveIt2 for Gazebo — Terminal 2 (5 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
LC_NUMERIC=en_US.UTF-8 ros2 launch piper_with_gripper_moveit piper_moveit.launch.py""",
                [
                    "Verify you can plan a test motion in RViz2 before enabling hardware.",
                ],
            ),
            (
                "3. Connect Real Hardware Mirror — Terminal 3 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch piper start_single_piper.launch.py \\
  can_port:=can0 auto_enable:=true gripper_val_mutiple:=2""",
                [
                    "piper_single_ctrl subscribes to Gazebo's /joint_states topic. As soon as it enables, the real arm aligns to Gazebo's current pose.",
                ],
            ),
            (
                "4. Execute Synchronized Trajectories (10 minutes)",
                None,
                [
                    "Plan and Execute arm and gripper motions in RViz2 — observe Gazebo, RViz2, and the physical PiPER arm moving in lockstep.",
                    "Shut down Terminal 3 (hardware) first, then Terminal 2 and Terminal 1.",
                ],
            ),
        ],
        discussion=[
            "How does Gazebo's joint_state_broadcaster drive piper_single_ctrl without any custom bridge node?",
            "What happens if Gazebo's simulated arm collides with a virtual obstacle while the real arm is synced?",
        ],
        safety="Gazebo spawns at all-zero joint angles. Ensure the physical arm has a completely clear path to the zero pose before launching Terminal 3, and always stop Terminal 3 first.",
    )

    # --- DEMO 6 ---
    add_demo(
        story,
        styles,
        number=6,
        title="PiPER Simulation (MuJoCo) with RViz + MoveIt2 + Hardware Sync",
        duration="35 minutes",
        objective="Run MoveIt2 + RViz2 driving both the MuJoCo physics simulator and the physical PiPER arm simultaneously over /joint_states.",
        materials=[
            "1× AgileX PiPER arm on can0 (out of drag-teaching mode, clear workspace)",
            "Ubuntu 22.04 workstation with MuJoCo, MoveIt2, and piper_ros",
        ],
        prerequisites=[
            "Demo 2 (MoveIt2 on hardware) and Demo 4 (MuJoCo + MoveIt2) both verified",
            "§5.5 Safety Guidelines read",
        ],
        reading=[
            "§4.4 Hardware-in-the-Loop Mirroring",
            "§5.5 Safety Guidelines",
        ],
        outline_sections=[
            (
                "1. Start MoveIt2 + RViz2 — Terminal 1 (5 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
LC_NUMERIC=en_US.UTF-8 ros2 launch piper_with_gripper_moveit demo.launch.py""",
                [
                    "MoveIt2 becomes the single source of truth publishing /joint_states.",
                ],
            ),
            (
                "2. Start MuJoCo Viewer — Terminal 2 (5 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 run piper_mujoco piper_mujoco_ctrl.py""",
                [
                    "Confirm Receiving /joint_states appears in Terminal 2.",
                ],
            ),
            (
                "3. Start Real Hardware Driver — Terminal 3 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch piper start_single_piper.launch.py \\
  can_port:=can0 auto_enable:=true gripper_val_mutiple:=2""",
                [
                    "Both MuJoCo and the physical PiPER arm subscribe to MoveIt2's /joint_states topic simultaneously.",
                ],
            ),
            (
                "4. Plan &amp; Execute Synchronized Motions (15 minutes)",
                None,
                [
                    "Drag the 3D marker in RViz2 and click Plan &amp; Execute; compare timing, smoothness, and gripper stroke across RViz2, MuJoCo, and the real arm.",
                    "Stop Terminal 3 (hardware) first, then Terminal 2 and Terminal 1.",
                ],
            ),
        ],
        discussion=[
            "Compare the CPU load and responsiveness of Demo 5 (Gazebo sync) versus Demo 6 (MuJoCo sync).",
            "Why is ROS 2 publish–subscribe decoupling ideal for fanning one /joint_states topic out to multiple consumers?",
        ],
        safety="Verify the real arm has a clear path to MoveIt2's initial pose before launching Terminal 3, and keep Velocity Scaling low (0.1–0.2).",
    )

    # --- DEMO 7 ---
    add_demo(
        story,
        styles,
        number=7,
        title="Dual-Arm PiPER Teleoperation (Master–Slave + Dual RViz)",
        duration="45 minutes",
        objective="Teleoperate a second physical PiPER arm (Slave, can1) by moving the first PiPER arm (Master, can0) by hand in drag-teaching mode, while visualizing both arms and their grippers live side-by-side in RViz2.",
        materials=[
            "2× AgileX PiPER arms connected via two USB-to-CAN adapters (can0 = Master, can1 = Slave)",
            "Ubuntu 22.04 workstation with ROS 2 Humble and built piper_ros workspace",
            "Generous clear table space separating Master and Slave arms",
        ],
        prerequisites=[
            "Both can0 and can1 activated at 1,000,000 bps (§5.2)",
            "Master arm (can0) placed in drag-teaching mode; Slave arm (can1) out of drag-teaching mode",
            "Both arms positioned in a similar starting pose",
        ],
        reading=[
            "§4.4 Hardware-in-the-Loop Mirroring &amp; Master–Slave Teleoperation",
            "§5.5 Safety Guidelines",
        ],
        outline_sections=[
            (
                "1. Start the Master Arm Node (can0, Read-Only) — Terminal 1 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 run piper piper_single_ctrl --ros-args \\
  -r __node:=piper_master_node \\
  -p can_port:=can0 -p auto_enable:=false -p gripper_exist:=true \\
  -r joint_states_single:=/master/joint_states \\
  -r arm_status:=/master/arm_status \\
  -r enable_srv:=/master/enable_srv \\
  -r joint_ctrl_single:=/master/joint_ctrl_unused""",
                [
                    "Move the Master arm gently by hand and verify live joint + gripper telemetry on /master/joint_states (including joint7 and joint8).",
                ],
            ),
            (
                "2. Start the Slave Arm Node (can1, Mirrors Master) — Terminal 2 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 run piper piper_single_ctrl --ros-args \\
  -r __node:=piper_slave_node \\
  -p can_port:=can1 -p auto_enable:=true -p gripper_exist:=true \\
  -p gripper_val_mutiple:=1 \\
  -r joint_ctrl_single:=/master/joint_states \\
  -r joint_states_single:=/slave/joint_states \\
  -r arm_status:=/slave/arm_status \\
  -r enable_srv:=/slave/enable_srv""",
                [
                    "The Slave arm enables and immediately mirrors the Master arm's 6 joints and gripper at 200 Hz.",
                    "Note gripper_val_mutiple:=1 because /master/joint_states already publishes full gripper stroke in meters.",
                ],
            ),
            (
                "3. Launch Side-by-Side Dual-Arm RViz2 — Terminal 3 (10 minutes)",
                """cd ~/piper_ros/piper_ros
source install/setup.bash
ros2 launch src/piper/launch/view_master_slave_rviz.launch.py""",
                [
                    "Opens RViz2 pre-configured with Fixed Frame = world, MasterArm (TF Prefix: master), and SlaveArm (TF Prefix: slave) spaced 0.7 m apart.",
                    "Both arms and both parallel grippers (link7 / link8) update in real time as you move the Master arm.",
                ],
            ),
            (
                "4. Perform Teleoperation Tasks &amp; Safe Shutdown (15 minutes)",
                None,
                [
                    "Guide the Master arm through pick-and-place gestures and observe tracking latency and accuracy on the Slave arm and in Dual RViz2.",
                    "Stop Terminal 2 (Slave) first, then Terminal 3 (RViz2) and Terminal 1 (Master).",
                ],
            ),
        ],
        discussion=[
            "Why must gripper_val_mutiple be 1 in Master–Slave teleoperation when it was 2 in RViz/MoveIt2 demos?",
            "How do namespaces and TF prefixes (master/ and slave/) let two identical URDF models appear side by side without TF collisions?",
            "How could you record /master/joint_states and /slave/joint_states with ros2 bag to build an imitation learning dataset?",
        ],
        safety="Always align Master and Slave poses before starting Terminal 2. Move the Master smoothly — sudden jerky motions are mirrored at 200 Hz on the Slave arm. Keep one operator ready to press Ctrl+C in Terminal 2.",
    )

    # =========================================================================
    # SOURCE DOCUMENTATION (FINAL PAGE)
    # =========================================================================
    story.append(PageBreak())
    story.append(Paragraph("Source Documentation", styles["H1"]))
    story.append(
        Paragraph(
            "This guide is built directly from the verified ROS 2 Humble " + inline_code("piper_ros")
            + " workspace. The table below maps each ROS 2 package and key launch/script file to the "
            "demonstration(s) in which it is used:",
            styles["Body"],
        )
    )
    story.extend(
        make_table(
            ["ROS 2 Package", "Key Launch / Script / Config", "Covered In"],
            [
                [inline_code("piper"), inline_code("start_single_piper_rviz.launch.py"), "Demo 1"],
                [inline_code("piper"), inline_code("start_single_piper.launch.py") + " / " + inline_code("piper_ctrl_single_node.py"), "Demos 2, 5, 6, 7"],
                [inline_code("piper"), inline_code("start_two_piper.launch.py"), "§6.3 (Dual-Arm)"],
                [inline_code("piper"), inline_code("view_master_slave_rviz.launch.py") + " + " + inline_code("master_slave.rviz"), "Demo 7"],
                [inline_code("piper_msgs"), inline_code("PiperStatusMsg.msg") + ", " + inline_code("PosCmd.msg") + ", " + inline_code("Enable.srv"), "All Hardware Demos"],
                [inline_code("piper_description"), inline_code("piper_description.urdf") + ", " + inline_code("piper_description_gazebo.xacro") + ", " + inline_code("piper_description.xml"), "All Demos"],
                [inline_code("piper_with_gripper_moveit"), inline_code("demo.launch.py") + " &amp; " + inline_code("piper_moveit.launch.py"), "Demos 2, 3, 4, 5, 6"],
                [inline_code("piper_gazebo"), inline_code("piper_gazebo.launch.py") + " + " + inline_code("joint8_ctrl.py"), "Demos 3, 5"],
                [inline_code("piper_mujoco"), inline_code("piper_mujoco_ctrl.py"), "Demos 4, 6"],
            ],
            [44 * mm, 82 * mm, CONTENT_W - 126 * mm],
            styles,
        )
    )
    story.append(
        Paragraph(
            "All demonstrations share the ROS 2 Humble workspace setup (§5), CAN activation commands (§5.2), "
            "and common enable/status patterns (§6). All ROS 2 Humble compatibility patches summarized in §5.3 "
            "are already applied and verified in " + inline_code("~/piper_ros/piper_ros") + ".",
            styles["Body"],
        )
    )

    return story


def main():
    register_fonts()
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_pdf = os.path.join(out_dir, "PiPER_Dual_Arm_ROS2_Humble_Documentation.pdf")

    styles = build_styles()
    doc = PiperDocTemplate(
        out_pdf,
        title="AgileX PiPER Dual-Arm Robotic Platform — Instructor Course Documentation & Laboratory Guide",
        author="ROS 2 Humble Robotics Lab",
    )
    story = build_story(styles)
    doc.multiBuild(story, canvasmaker=NumberedCanvas)
    print(f"Generated: {out_pdf}")


if __name__ == "__main__":
    main()
