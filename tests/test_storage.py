import pytest
from pathlib import Path
from src.models.company import Company, Category
from src.storage.exporter import Exporter

def test_exporter_files(tmp_path):
    json_path = tmp_path / "out.json"
    csv_path = tmp_path / "out.csv"
    excel_path = tmp_path / "out.xlsx"

    test_company = Company(
        id="export-ai",
        name="Export AI",
        category="Export",
        pricing_type="Freemium",
        description="Test export",
        website_url="https://export.ai"
    )

    test_cat = Category(id="1", title="Export", count=1, url="https://aixploria.com/test")

    Exporter.export_json([test_company], [test_cat], output_path=json_path)
    Exporter.export_csv([test_company], output_path=csv_path)
    Exporter.export_excel([test_company], [test_cat], output_path=excel_path)

    assert json_path.exists()
    assert csv_path.exists()
    assert excel_path.exists()

    # Load dataset back
    cats, comps = Exporter.load_dataset(json_path=json_path)
    assert len(comps) == 1
    assert comps[0].name == "Export AI"
    assert comps[0].pricing_type == "Freemium"
    assert len(cats) == 1
