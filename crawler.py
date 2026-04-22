import os
import json
import asyncio
from datetime import datetime
from urllib.parse import urlparse
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy, LLMExtractionStrategy
from crawl4ai import LLMConfig
from dotenv import load_dotenv

load_dotenv()

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_domain(url: str) -> str:
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path.split("/")[0]
    return domain.replace("www.", "")


def get_timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_output(content: str, extension: str, url: str) -> str:
    domain = get_domain(url)
    timestamp = get_timestamp()
    filename = f"{domain}_{timestamp}.{extension}"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    
    return filepath


async def simple_crawl(url: str) -> dict:
    browser_config = BrowserConfig(headless=True)
    run_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=run_config)
        
        if result.success:
            markdown_content = result.markdown.raw_markdown
            filepath = save_output(markdown_content, "md", url)
            return {
                "success": True,
                "content": markdown_content,
                "filepath": filepath
            }
        else:
            return {
                "success": False,
                "error": result.error_message
            }


async def css_extraction(url: str, schema: dict) -> dict:
    browser_config = BrowserConfig(headless=True)
    extraction_strategy = JsonCssExtractionStrategy(schema)
    run_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        extraction_strategy=extraction_strategy
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=run_config)
        
        if result.success:
            extracted = result.extracted_content
            if extracted:
                try:
                    json_data = json.loads(extracted)
                    json_content = json.dumps(json_data, ensure_ascii=False, indent=2)
                    filepath = save_output(json_content, "json", url)
                    return {
                        "success": True,
                        "content": json_content,
                        "filepath": filepath
                    }
                except json.JSONDecodeError:
                    return {
                        "success": False,
                        "error": "Failed to parse JSON"
                    }
            return {
                "success": False,
                "error": "No content extracted"
            }
        else:
            return {
                "success": False,
                "error": result.error_message
            }


async def llm_extraction(url: str, prompt: str) -> dict:
    mistral_api_key = os.getenv("MISTRAL_API_KEY")
    
    if not mistral_api_key:
        return {
            "success": False,
            "error": "MISTRAL_API_KEY not found in .env file"
        }
    
    browser_config = BrowserConfig(headless=True)
    
    llm_strategy = LLMExtractionStrategy(
        llm_config=LLMConfig(
            provider="mistral/mistral-large-latest",
            api_token=mistral_api_key
        ),
        instruction=prompt
    )
    
    run_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        extraction_strategy=llm_strategy
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=run_config)
        
        if result.success:
            extracted = result.extracted_content
            if extracted:
                try:
                    json_data = json.loads(extracted)
                    json_content = json.dumps(json_data, ensure_ascii=False, indent=2)
                    filepath = save_output(json_content, "json", url)
                    return {
                        "success": True,
                        "content": json_content,
                        "filepath": filepath
                    }
                except json.JSONDecodeError:
                    return {
                        "success": True,
                        "content": extracted,
                        "filepath": save_output(extracted, "json", url)
                    }
            return {
                "success": False,
                "error": "No content extracted"
            }
        else:
            return {
                "success": False,
                "error": result.error_message
            }


CSS_PRESETS = {
    "products": {
        "name": "Products",
        "baseSelector": "div.product, li.product, article.product",
        "fields": [
            {"name": "title", "selector": "h2, h3, .title, .product-title", "type": "text"},
            {"name": "price", "selector": ".price, span[class*='price']", "type": "text"},
            {"name": "description", "selector": ".description, .desc, p", "type": "text"},
            {"name": "image", "selector": "img", "type": "attribute", "attribute": "src"},
            {"name": "link", "selector": "a", "type": "attribute", "attribute": "href"}
        ]
    },
    "articles": {
        "name": "Articles",
        "baseSelector": "article, div.post, div.article, .news-item",
        "fields": [
            {"name": "title", "selector": "h1, h2, .title, .post-title", "type": "text"},
            {"name": "author", "selector": ".author, .by, [class*='author']", "type": "text"},
            {"name": "date", "selector": ".date, .time, [class*='date']", "type": "text"},
            {"name": "content", "selector": ".content, .body, .post-content, p", "type": "text"},
            {"name": "link", "selector": "a", "type": "attribute", "attribute": "href"}
        ]
    }
}