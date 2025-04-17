# Modern Markdown Content Converter & Previewer

A project to manage your content in a single Markdown file, convert it to PDF/HTML/DOCX/EPUB, and preview it as a modern, animated website.

## Project Structure

- `content.md` — Your main content file
- `convert.py` — Script to convert Markdown to PDF/HTML/DOCX/EPUB (pure Python)
- `web-preview/` — Modern web preview app (React + Vite)
- `README.md` — Setup and usage instructions
- `PRD.md` — Product requirements document

---

## Requirements

- Python 3.8+
- Node.js 18+
- [Pandoc](https://pandoc.org/installing.html) (optional, not required for conversion)

### Python Dependencies
Install all required Python packages:
```sh
pip install mistune fpdf python-docx pillow tqdm watchdog requests ebooklib
```

---

## Quick Start

### 1. Place your content
Edit `content.md` or add multiple `.md` files.

### 2. Convert Markdown

**Basic usage:**
```sh
python convert.py --format pdf
python convert.py --format html
python convert.py --format docx
python convert.py --format epub
```

**Batch conversion:**
```sh
python convert.py --format pdf --input file1.md file2.md file3.md
```

**Auto-convert on changes (watch mode):**
```sh
python convert.py --format pdf --watch
```

**Custom PDF options:**
```sh
python convert.py --format pdf --font "Times" --font-size 14 --margin 20
```

**Output to specific directory:**
```sh
python convert.py --format pdf --output-dir ./exports
```

---

## Features

### Markdown to PDF/HTML/DOCX
- **Headings**: Rendered with larger, bold fonts in PDF/DOCX.
- **Lists**: Markdown lists are rendered as bullets.
- **Links**: Clickable links in PDF and DOCX.
- **Images**: Local images embedded in PDF and DOCX, scaled to fit.
- **Videos**: `[!video](url)` syntax displays clickable video links.
- **Batch Conversion**: Convert multiple files at once, with a progress bar.
- **Watch Mode**: Auto-convert when your markdown file changes.
- **Custom PDF Styles**: Set font, font size, and page margins.
- **Error Handling**: Missing images and conversion errors are reported.

### HTML Export
- Uses `mistune` for modern, standards-compliant HTML output.

### DOCX Export
- Headings, lists, images, and links are mapped to native DOCX elements.

---

## Web Preview

Preview your Markdown as a beautiful, animated website.

```sh
cd web-preview
npm install
npm run preview-web
```
Then open the provided local URL in your browser.

---

## Advanced Usage & Examples

- Convert with custom font and margin:
  ```sh
  python convert.py --format pdf --font "Times" --font-size 14 --margin 20
  ```
- Watch for changes and auto-convert:
  ```sh
  python convert.py --format pdf --watch
  ```
- Batch convert multiple files:
  ```sh
  python convert.py --format pdf --input file1.md file2.md
  ```

---

## Troubleshooting

- **Images not showing in PDF/DOCX?**
  - Check that the image path is correct and file exists.
- **Video/remote images?**
  - Video links are clickable, but videos are not embedded. Only local images are embedded.
- **Fonts not found?**
  - Ensure the font is available to FPDF on your system, or use the default Arial.
- **Conversion errors?**
  - Check error messages for missing files or unsupported formats.

---

## FAQ

- **Can I use remote images?**
  - Only local images are embedded. Remote image support can be added with extra logic.
- **Can I customize the web preview?**
  - Yes, edit files in `web-preview/`.
- **How do I add videos?**
  - Use `[!video](https://your.video.url)` syntax in your markdown.

---

For more details, see `PRD.md`.
