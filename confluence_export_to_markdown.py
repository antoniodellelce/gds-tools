"""Export Atlassian Confluence Pages."""

import os
import re

from atlassian import Confluence

import html2text

# --- Configuration ---
URL = "https://govukverify.atlassian.net/wiki"
USERNAME = "antonio.dellelce@digital.cabinet-office.gov.uk"

OUTPUT_DIR = "confluence_export_width240"
with open(".in") as fh:
    API_TOKEN = fh.read().strip()

# Initialize Confluence and Markdown Converter
confluence = Confluence(
    url=URL, username=USERNAME, password=API_TOKEN, cloud=True
)
md_converter = html2text.HTML2Text(bodywidth=240)
md_converter.ignore_links = False  # Keep links in the markdown


def _cf_login(url: str, username: str, password: str):
    return Confluence(url, username, password, cloud=True)


def sanitize_filename(filename: str) -> str:
    """Remove characters that aren't allowed in filenames."""
    return re.sub(r'[\\/*?:"<>|]', "", filename)


def export_page_recursive(page_id: str, current_path: str):
    """Export Page in Recursive mode."""
    page = confluence.get_page_by_id(page_id, expand="body.storage")
    title = sanitize_filename(page["title"])
    print(title, flush=True) #DEBUG
    content_html = page["body"]["storage"]["value"]

    markdown_content = md_converter.handle(content_html)

    page_dir = os.path.join(current_path, title)
    if not os.path.exists(page_dir):
        os.makedirs(page_dir)

    file_path = os.path.join(page_dir, f"{title}.md")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"# {page['title']}\n\n")
        f.write(markdown_content)

    # Find and process children - WARNING: RECURSIVE AREA
    children = confluence.get_child_pages(page_id)
    for child in children:
        export_page_recursive(child["id"], page_dir)


if __name__ == "__main__":
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    PARENT_PAGE_ID = "3848339499"  # The ID of the top page in the section
    export_page_recursive(PARENT_PAGE_ID, OUTPUT_DIR)
