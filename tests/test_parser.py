import pytest
from src.scraper.parser import AIxploriaParser
from src.models.company import Company, Category

SAMPLE_HTML = """
<html>
<body>
  <select name="cat" id="cat">
    <option value=""> -- Select a category --</option>
    <option value="1682" data-title="3D model">3D model (92)</option>
    <option value="1671" data-title="AI Chat &amp; Assistant">AI Chat & Assistant (45)</option>
  </select>

  <div class="post-item">
    <span class="post-title">
      <a data-postid="12345" href="https://example-ai.com">Example AI</a>
    </span>
    <p class="post-excerpt" data-title="Awesome test AI tool excerpt"></p>
    <span class="numbers-upvote"> 500</span>
  </div>

  <div class="grid-list">
    <div class="grid-item">
      <div class="blog-list">
        <span class="title-list">
          <span data-title="AI Chat &amp; Assistant">AI Chat & Assistant</span>
        </span>
        <div class="link-list">
          <ol>
            <li>
              <a class="hourly-tooltip" data-tooltip="Conversational chatbot tool" id="websites-ground-type-Gratuit" href="https://aixploria.com/testbot">
                <span class="stop-wordy" data-postid="999">TestBot AI</span>
              </a>
              <a class="site-review2" href="https://testbot.com">
                <span class="websites-type-Gratuit">Free</span>
              </a>
            </li>
          </ol>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""

def test_parse_categories():
    parser = AIxploriaParser()
    categories = parser.parse_categories(SAMPLE_HTML)
    assert len(categories) == 2
    assert categories[0].title == "3D model"
    assert categories[0].count == 92
    assert categories[1].title == "AI Chat & Assistant"

def test_parse_featured_posts():
    parser = AIxploriaParser()
    companies = parser.parse_featured_posts(SAMPLE_HTML)
    assert len(companies) == 1
    assert companies[0].name == "Example AI"
    assert companies[0].website_url == "https://example-ai.com"
    assert companies[0].upvotes == 500

def test_parse_grid_companies():
    parser = AIxploriaParser()
    companies = parser.parse_grid_companies(SAMPLE_HTML)
    assert len(companies) == 1
    assert companies[0].name == "TestBot AI"
    assert companies[0].category == "AI Chat & Assistant"
    assert companies[0].pricing_type == "Free"
    assert companies[0].website_url == "https://testbot.com"
