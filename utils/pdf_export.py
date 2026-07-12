"""pdf_export.py — exports the roadmap + weekly plan to a downloadable PDF."""

from fpdf import FPDF
from datetime import datetime
import io

PRIMARY = (99, 102, 241)   # indigo
DARK = (30, 30, 40)
GREY = (110, 110, 120)


class RoadmapPDF(FPDF):
    def header(self):
        self.set_fill_color(*PRIMARY)
        self.rect(0, 0, 210, 22, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 16)
        self.set_xy(10, 6)
        self.cell(0, 10, "AI Agent Learning Pathway", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.set_xy(10, 15)
        self.cell(0, 6, f"Generated {datetime.now().strftime('%B %d, %Y')}", new_x="LMARGIN", new_y="NEXT")
        self.ln(12)
        self.set_text_color(*DARK)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*GREY)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def section_title(self, text):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*PRIMARY)
        self.set_x(self.l_margin)
        self.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*DARK)
        self.ln(1)

    def body_text(self, text, size=10, bold=False, italic=False):
        style = ""
        if bold:
            style += "B"
        if italic:
            style += "I"
        self.set_font("Helvetica", style, size)
        self.set_x(self.l_margin)
        self.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")


def _safe(text):
    """fpdf core fonts are latin-1 only; strip unsupported chars."""
    if text is None:
        return ""
    return str(text).encode("latin-1", "replace").decode("latin-1")


def build_roadmap_pdf(profile: dict, roadmap: dict, weekly_plan: list | None = None) -> bytes:
    pdf = RoadmapPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    name = profile.get("name") or "Learner"
    pdf.body_text(_safe(f"Learner: {name}"), size=11, bold=True)
    pdf.body_text(_safe(f"Level: {roadmap.get('level', 'N/A')}    |    Goal: {roadmap.get('goal', '')}"))
    pdf.body_text(_safe(f"Estimated duration: {roadmap.get('duration_weeks')} weeks "
                         f"at ~{roadmap.get('hours_per_week')} hrs/week"))
    pdf.ln(4)

    pdf.section_title("Roadmap Milestones")
    for i, m in enumerate(roadmap.get("milestones", []), start=1):
        pdf.body_text(_safe(f"{i}. {m['phase']}  (Weeks {m['weeks']})"), bold=True, size=11)
        pdf.body_text(_safe(f"Topics: {', '.join(m['topics'])}"), size=10)
        pdf.body_text(_safe(f"Outcome: {m['outcome']}"), size=10, italic=True)
        for c in m.get("courses", []):
            pdf.body_text(_safe(f"   - {c['title']} ({c['provider']}, {c['level']}, ~{c['hours']}h)"), size=9)
        pdf.ln(2)

    if weekly_plan:
        pdf.add_page()
        pdf.section_title("Weekly Study Plan")
        for w in weekly_plan:
            pdf.body_text(_safe(f"Week {w['week']}: {w['phase']}"), bold=True, size=11)
            for s in w["sessions"]:
                pdf.body_text(_safe(f"   {s['day']}: {s['task']}  ({s['hours']}h)"), size=9)
            pdf.ln(2)

    out = pdf.output(dest="S")
    if isinstance(out, str):
        out = out.encode("latin-1")
    return bytes(out)
