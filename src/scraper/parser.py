import re
import urllib.parse
from typing import List, Dict, Tuple, Optional
from bs4 import BeautifulSoup
from ..models.company import Company, Category
from ..utils.logger import logger

class AIxploriaParser:
    """HTML Parser for AIxploria pages"""

    def __init__(self, base_url: str = "https://www.aixploria.com"):
        self.base_url = base_url

    def parse_categories(self, html_content: str) -> List[Category]:
        """Extract category list from select dropdown (#cat)"""
        soup = BeautifulSoup(html_content, "lxml")
        categories = []
        
        select_cat = soup.find("select", id="cat")
        if not select_cat:
            logger.warning("Category select tag #cat not found in HTML.")
            return categories

        for option in select_cat.find_all("option"):
            val = option.get("value", "").strip()
            title = option.get("data-title", "").strip() or option.text.strip()
            
            if not val or not title or "-- Select" in title:
                continue

            # Extract count from text e.g. "3D model (92)"
            count_match = re.search(r"\((\d+)\)", option.text)
            count = int(count_match.group(1)) if count_match else 0
            
            # Clean title e.g. "3D model (92)" -> "3D model"
            clean_title = re.sub(r"\s*\(\d+\)$", "", title).strip()

            cat_slug = clean_title.lower().replace(" & ", "-").replace("&", "-").replace(" ", "-")
            url = f"{self.base_url}/en/category/{cat_slug}/"

            categories.append(Category(
                id=val,
                title=clean_title,
                count=count,
                url=url
            ))

        logger.info(f"Parsed {len(categories)} categories from dropdown menu.")
        return categories

    def parse_featured_posts(self, html_content: str) -> List[Company]:
        """Extract featured banner tools (.post-item)"""
        soup = BeautifulSoup(html_content, "lxml")
        companies = []

        for item in soup.find_all("div", class_="post-item"):
            post_title_el = item.find("span", class_="post-title")
            if not post_title_el:
                continue

            link_el = post_title_el.find("a")
            if not link_el:
                continue

            name = link_el.text.strip()
            post_id = link_el.get("data-postid", "").strip()
            website_url = link_el.get("href", "").strip()

            # Icon
            icon_el = item.find("img", class_="site-icon")
            icon_url = icon_el.get("src", "") if icon_el else ""
            if icon_url and not icon_url.startswith("http"):
                icon_url = urllib.parse.urljoin(self.base_url, icon_url)

            # Verification
            is_verified = bool(item.find("img", class_="verification-icon"))

            # Excerpt / Description
            excerpt_el = item.find("p", class_="post-excerpt")
            description = ""
            if excerpt_el:
                description = excerpt_el.get("data-title", "").strip() or excerpt_el.text.strip()
                description = re.sub(r"^[«\s]+|[»\s]+$", "", description)

            # Upvotes
            upvote_el = item.find("span", class_="numbers-upvote")
            upvotes = 0
            if upvote_el:
                upvote_text = re.sub(r"[^\d]", "", upvote_el.text)
                if upvote_text.isdigit():
                    upvotes = int(upvote_text)

            # ID slug
            tool_id = post_id if post_id else name.lower().replace(" ", "-")

            company = Company(
                id=tool_id,
                name=name,
                category="Featured",
                category_slug="featured",
                description=description,
                pricing_type="Unknown",
                website_url=website_url,
                aixploria_url=website_url,
                icon_url=icon_url,
                upvotes=upvotes,
                is_featured=True,
                is_verified=is_verified,
                is_sponsored=True,
            )
            companies.append(company)

        return companies

    def parse_grid_companies(self, html_content: str) -> List[Company]:
        """Extract tools listed inside category grid blocks (.grid-item)"""
        soup = BeautifulSoup(html_content, "lxml")
        companies = []
        seen_ids = set()

        for grid_item in soup.find_all("div", class_="grid-item"):
            # Category title
            category_name = "General"
            category_slug = "general"

            cat_header = grid_item.find("span", class_="title-list")
            if cat_header:
                data_title_el = cat_header.find(attrs={"data-title": True})
                if data_title_el:
                    category_name = data_title_el.get("data-title").strip()
                else:
                    category_name = cat_header.text.strip()
                category_slug = category_name.lower().replace(" & ", "-").replace("&", "-").replace(" ", "-")

            # Link items inside list
            link_list = grid_item.find("div", class_="link-list")
            if not link_list:
                continue

            for li in link_list.find_all("li"):
                tool = self._parse_list_item(li, category_name, category_slug)
                if tool and tool.id not in seen_ids:
                    seen_ids.add(tool.id)
                    companies.append(tool)

        return companies

    def parse_trending_companies(self, html_content: str) -> List[Company]:
        """Extract tools listed in 24H Trending block (#hourly-rankings)"""
        soup = BeautifulSoup(html_content, "lxml")
        companies = []

        trend_container = soup.find("div", id="hourly-rankings")
        if not trend_container:
            return companies

        for li in trend_container.find_all("li"):
            tool = self._parse_list_item(li, category_name="Trending 24H", category_slug="trending-24h")
            if tool:
                companies.append(tool)

        return companies

    def _parse_list_item(self, li_tag, category_name: str, category_slug: str) -> Optional[Company]:
        """Parse individual <li> tool element"""
        # Search for main tool link
        a_tool = li_tag.find("a", class_=lambda c: c and ("hourly-tooltip" in c or "tooltips" in c))
        if not a_tool:
            a_tool = li_tag.find("a", href=True)
            if not a_tool:
                return None

        # Description from data-tooltip or title
        description = a_tool.get("data-tooltip", "").strip() or a_tool.get("title", "").strip()
        # Clean cleanups in tooltip
        description = re.sub(r"^\s*&nbsp;*★+&nbsp;*Featured Tool&nbsp;*★+&nbsp;*", "", description, flags=re.IGNORECASE)
        description = re.sub(r"^[^\b]+➔\s*", "", description)  # Remove tool name prefix e.g. "Shoomble ➔ "

        # Name
        name_span = a_tool.find("span", class_=lambda c: c and "stop-wordy" in c)
        name = name_span.text.strip() if name_span else a_tool.text.strip()

        # Pricing type from element ID or class attributes
        element_id = a_tool.get("id", "")
        pricing_raw = "Unknown"
        if "websites-ground-type-" in element_id:
            pricing_raw = element_id.replace("websites-ground-type-", "").replace("xwebsites-ground-type-", "")

        # External website link vs Aixploria link
        aixploria_url = a_tool.get("href", "").strip()
        if aixploria_url and not aixploria_url.startswith("http"):
            aixploria_url = urllib.parse.urljoin(self.base_url, aixploria_url)

        # Website direct link from secondary site-review link
        a_visit = li_tag.find("a", class_=lambda c: c and ("site-review" in c))
        website_url = aixploria_url
        if a_visit and a_visit.get("href"):
            visit_href = a_visit.get("href", "").strip()
            if visit_href and not visit_href.startswith("http"):
                visit_href = urllib.parse.urljoin(self.base_url, visit_href)
            website_url = visit_href

            # Pricing secondary fallback check
            type_span = a_visit.find("span", class_=lambda c: c and "websites-type-" in c)
            if type_span and pricing_raw == "Unknown":
                for cls in type_span.get("class", []):
                    if cls.startswith("websites-type-") or cls.startswith("xwebsites-type-"):
                        pricing_raw = cls.replace("websites-type-", "").replace("xwebsites-type-", "")

        # Post ID or unique slug
        post_id = ""
        if name_span and name_span.get("data-postid"):
            post_id = name_span.get("data-postid")

        tool_id = post_id if post_id else re.sub(r"[^\w\-]", "", name.lower().replace(" ", "-"))
        if not tool_id:
            return None

        # Favicon / Icon URL
        icon_url = ""
        icon_img = li_tag.find("img", class_="site-icon") or li_tag.find("span", class_="site-icon")
        if icon_img:
            if icon_img.name == "img":
                icon_url = icon_img.get("data-src", "") or icon_img.get("src", "")
            elif icon_img.name == "span" and icon_img.get("style"):
                bg_match = re.search(r"url\((.*?)\)", icon_img.get("style"))
                if bg_match:
                    icon_url = bg_match.group(1).strip("'\"")

        if icon_url and not icon_url.startswith("http") and not icon_url.startswith("data:"):
            icon_url = urllib.parse.urljoin(self.base_url, icon_url)

        # Sponsored flag
        is_sponsored = bool(li_tag.find("div", class_="sponsor-biglist") or li_tag.find("span", class_="ai-sponsored-badge"))

        return Company(
            id=tool_id,
            name=name,
            category=category_name,
            category_slug=category_slug,
            description=description,
            pricing_type=pricing_raw,
            website_url=website_url,
            aixploria_url=aixploria_url,
            icon_url=icon_url,
            upvotes=0,
            is_featured=False,
            is_verified=False,
            is_sponsored=is_sponsored,
        )

    def parse_all(self, html_content: str) -> Tuple[List[Category], List[Company]]:
        """Parse all components from AIxploria HTML"""
        categories = self.parse_categories(html_content)

        companies_dict: Dict[str, Company] = {}

        # 1. Parse Featured Posts
        for company in self.parse_featured_posts(html_content):
            companies_dict[company.id] = company

        # 2. Parse Category Grids
        for company in self.parse_grid_companies(html_content):
            if company.id not in companies_dict:
                companies_dict[company.id] = company
            else:
                # Merge category if higher accuracy
                existing = companies_dict[company.id]
                if existing.category == "General" and company.category != "General":
                    existing.category = company.category
                    existing.category_slug = company.category_slug

        # 3. Parse Trending Posts
        for company in self.parse_trending_companies(html_content):
            if company.id not in companies_dict:
                companies_dict[company.id] = company

        logger.info(f"Total unique companies parsed from page: {len(companies_dict)}")
        return categories, list(companies_dict.values())
