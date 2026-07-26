from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field, field_validator

class Category(BaseModel):
    id: str
    title: str
    count: Optional[int] = 0
    url: Optional[str] = ""

class Company(BaseModel):
    id: str = Field(..., description="Unique slug or identifier for the tool")
    name: str = Field(..., description="Name of the AI company or tool")
    category: str = Field(default="General", description="Category name")
    category_slug: str = Field(default="", description="Category URL slug")
    description: str = Field(default="", description="Tool description or excerpt")
    pricing_type: str = Field(default="Unknown", description="Pricing model: Free, Freemium, Free Trial, Paid, Unknown")
    website_url: str = Field(default="", description="Direct link to company website")
    aixploria_url: str = Field(default="", description="Link to AIxploria page")
    icon_url: str = Field(default="", description="Logo or favicon URL")
    upvotes: int = Field(default=0, description="Upvote count")
    is_featured: bool = Field(default=False, description="Is featured banner tool")
    is_verified: bool = Field(default=False, description="Is verified AI tool")
    is_sponsored: bool = Field(default=False, description="Is sponsored tool")
    scraped_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @field_validator('pricing_type', mode='before')
    def normalize_pricing(cls, v):
        if not v:
            return "Unknown"
        v_str = str(v).strip().lower()
        if "gratuit" in v_str and "essai" not in v_str:
            return "Free"
        elif "freemium" in v_str:
            return "Freemium"
        elif "essai" in v_str or "trial" in v_str:
            return "Free Trial"
        elif "payant" in v_str or "paid" in v_str:
            return "Paid"
        return str(v).strip().title()
