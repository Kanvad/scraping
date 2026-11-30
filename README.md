# Crawl4AI Web Scraper

Streamlit web app sử dụng Crawl4AI để crawl và trích xuất dữ liệu từ website.

## Tính năng

- 📝 **Crawl đơn giản**: Lấy nội dung Markdown từ URL
- 🎯 **CSS Extraction**: Trích xuất dữ liệu có cấu trúc bằng CSS selector
- 🤖 **LLM Extraction**: Trích xuất dữ liệu bằng AI (Mistral)

## Cài đặt

```bash
pip install -r requirements.txt
```

## Cấu hình

Tạo file `.env` và thêm Mistral API Key:

```
MISTRAL_API_KEY=your_api_key_here
```

## Chạy app

```bash
streamlit run app.py
```

## Output

Kết quả được tự động lưu vào thư mục `output/`:
- Markdown: `{domain}_{timestamp}.md`
- JSON: `{domain}_{timestamp}.json`

## License

Dự án được cấp phép theo [MIT License](LICENSE).