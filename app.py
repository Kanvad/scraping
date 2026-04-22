import streamlit as st
import asyncio
import json
from crawler import simple_crawl, css_extraction, llm_extraction, CSS_PRESETS

st.set_page_config(
    page_title="Crawl4AI Web Scraper",
    page_icon="🕷️",
    layout="wide"
)

st.title("🕷️ Crawl4AI Web Scraper")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📝 Crawl đơn giản", "🎯 CSS Extraction", "🤖 LLM Extraction"])

with tab1:
    st.header("Crawl URL và lấy Markdown")
    
    url_simple = st.text_input("Nhập URL:", key="url_simple", placeholder="https://example.com")
    
    if st.button("🚀 Crawl", key="btn_simple"):
        if url_simple:
            with st.spinner("Đang crawl..."):
                result = asyncio.run(simple_crawl(url_simple))
                
                if result["success"]:
                    st.success(f"✅ Đã lưu: {result['filepath']}")
                    st.markdown("### Kết quả:")
                    st.markdown(result["content"])
                else:
                    st.error(f"❌ Lỗi: {result['error']}")
        else:
            st.warning("Vui lòng nhập URL!")

with tab2:
    st.header("Trích xuất dữ liệu với CSS Selector")
    
    url_css = st.text_input("Nhập URL:", key="url_css", placeholder="https://example.com")
    
    col1, col2 = st.columns(2)
    with col1:
        preset = st.selectbox(
            "Chọn preset schema:",
            options=["custom"] + list(CSS_PRESETS.keys()),
            format_func=lambda x: CSS_PRESETS.get(x, {}).get("name", x.title()) if x != "custom" else "Tùy chỉnh"
        )
    
    if preset == "custom":
        schema_json = st.text_area(
            "Nhập Schema JSON:",
            height=200,
            placeholder='{"name": "Items", "baseSelector": "div.item", "fields": [...]}'
        )
        schema = json.loads(schema_json) if schema_json else None
    else:
        schema = CSS_PRESETS[preset]
        st.json(schema)
    
    if st.button("🚀 Crawl & Extract", key="btn_css"):
        if url_css and schema:
            with st.spinner("Đang crawl và trích xuất..."):
                result = asyncio.run(css_extraction(url_css, schema))
                
                if result["success"]:
                    st.success(f"✅ Đã lưu: {result['filepath']}")
                    st.markdown("### Kết quả:")
                    try:
                        data = json.loads(result["content"])
                        st.json(data)
                    except:
                        st.code(result["content"])
                else:
                    st.error(f"❌ Lỗi: {result['error']}")
        else:
            if not url_css:
                st.warning("Vui lòng nhập URL!")
            if not schema:
                st.warning("Vui lòng nhập schema!")

with tab3:
    st.header("Trích xuất dữ liệu với LLM (Mistral)")
    
    url_llm = st.text_input("Nhập URL:", key="url_llm", placeholder="https://example.com")
    
    prompt = st.text_area(
        "Prompt hướng dẫn LLM:",
        height=150,
        placeholder="Trích xuất tất cả thông tin sản phẩm bao gồm: tên, giá, mô tả, đánh giá. Trả về JSON array."
    )
    
    if st.button("🚀 Crawl & Extract", key="btn_llm"):
        if url_llm and prompt:
            with st.spinner("Đang crawl với LLM (có thể mất vài phút)..."):
                result = asyncio.run(llm_extraction(url_llm, prompt))
                
                if result["success"]:
                    st.success(f"✅ Đã lưu: {result['filepath']}")
                    st.markdown("### Kết quả:")
                    try:
                        data = json.loads(result["content"])
                        st.json(data)
                    except:
                        st.code(result["content"])
                else:
                    st.error(f"❌ Lỗi: {result['error']}")
        else:
            if not url_llm:
                st.warning("Vui lòng nhập URL!")
            if not prompt:
                st.warning("Vui lòng nhập prompt!")

st.markdown("---")
st.markdown("💾 Kết quả được tự động lưu vào thư mục `output/`")