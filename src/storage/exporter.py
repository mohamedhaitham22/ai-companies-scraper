import csv
import json
import pandas as pd
from pathlib import Path
from typing import List, Tuple
from ..config import JSON_PATH, CSV_PATH, EXCEL_PATH
from ..models.company import Company, Category
from ..utils.logger import logger

class Exporter:
    """Exporter for JSON, CSV, and Excel file formats"""

    @staticmethod
    def export_all(companies: List[Company], categories: List[Category]):
        """Export dataset to JSON, CSV, and Excel files"""
        Exporter.export_json(companies, categories, JSON_PATH)
        Exporter.export_csv(companies, CSV_PATH)
        Exporter.export_excel(companies, categories, EXCEL_PATH)

    @staticmethod
    def export_json(companies: List[Company], categories: List[Category], output_path: Path = JSON_PATH):
        """Export dataset to JSON file format"""
        data = {
            "metadata": {
                "total_companies": len(companies),
                "total_categories": len(categories),
                "source": "AIxploria Ultimate AI List",
                "scraped_at": companies[0].scraped_at if companies else ""
            },
            "categories": [c.model_dump() for c in categories],
            "companies": [c.model_dump() for c in companies]
        }
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported JSON dataset to: {output_path}")

    @staticmethod
    def export_csv(companies: List[Company], output_path: Path = CSV_PATH):
        """Export companies dataset to CSV file format"""
        fieldnames = [
            "id", "name", "category", "category_slug", "pricing_type",
            "description", "website_url", "aixploria_url", "icon_url",
            "upvotes", "is_featured", "is_verified", "is_sponsored", "scraped_at"
        ]
        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for c in companies:
                writer.writerow(c.model_dump())

        logger.info(f"Exported CSV dataset to: {output_path}")

    @staticmethod
    def export_excel(companies: List[Company], categories: List[Category], output_path: Path = EXCEL_PATH):
        """Export dataset to formatted Excel file (.xlsx) with multiple sheets"""
        companies_df = pd.DataFrame([c.model_dump() for c in companies])
        categories_df = pd.DataFrame([c.model_dump() for c in categories])

        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            companies_df.to_excel(writer, sheet_name="AI Companies", index=False)
            categories_df.to_excel(writer, sheet_name="Categories", index=False)

        logger.info(f"Exported Excel dataset to: {output_path}")

    @staticmethod
    def load_dataset(json_path: Path = JSON_PATH) -> Tuple[List[Category], List[Company]]:
        """Load dataset from saved JSON file"""
        if not json_path.exists():
            return [], []
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        categories = [Category(**c) for c in data.get("categories", [])]
        companies = [Company(**c) for c in data.get("companies", [])]
        return categories, companies
