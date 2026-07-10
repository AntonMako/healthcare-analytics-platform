"""Executive report generation in operational file formats."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from src.appointments.analytics import appointment_kpis
from src.operations.analytics import OperationsAnalytics
from src.patients.analytics import PatientAnalytics

LOGGER = logging.getLogger(__name__)


class ReportGenerator:
    """Generate auditable executive summaries as PDF, Excel, and CSV."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def executive(self, tables: dict[str, pd.DataFrame]) -> dict[str, Path]:
        """Create an executive report bundle and return created paths."""
        patient_metrics = PatientAnalytics(tables["patients"], tables["admissions"]).kpis()
        appointment_metrics = appointment_kpis(tables["appointments"])
        metrics = pd.DataFrame([
            {"metric": key, "value": value}
            for key, value in {**patient_metrics, **appointment_metrics}.items()
        ])
        pressure = OperationsAnalytics(
            tables["admissions"], tables["daily_operations"]
        ).department_pressure()
        csv_path = self.output_dir / "executive_kpis.csv"
        excel_path = self.output_dir / "executive_report.xlsx"
        pdf_path = self.output_dir / "executive_report.pdf"
        metrics.to_csv(csv_path, index=False)
        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            metrics.to_excel(writer, sheet_name="KPIs", index=False)
            pressure.to_excel(writer, sheet_name="Department Pressure", index=False)
        document = canvas.Canvas(str(pdf_path), pagesize=A4)
        document.setTitle("Healthcare Network Executive Report")
        document.setFont("Helvetica-Bold", 18)
        document.drawString(50, 790, "Healthcare Network Executive Report")
        document.setFont("Helvetica", 10)
        y_position = 755
        for row in metrics.itertuples(index=False):
            value = f"{row.value:.2%}" if "rate" in row.metric else f"{row.value:,.2f}"
            document.drawString(55, y_position, f"{row.metric.replace('_', ' ').title()}: {value}")
            y_position -= 20
        document.drawString(55, y_position - 15,
                            "Synthetic demonstration data. Validate locally before operational use.")
        document.save()
        LOGGER.info("Generated executive report bundle in %s", self.output_dir)
        return {"csv": csv_path, "excel": excel_path, "pdf": pdf_path}

