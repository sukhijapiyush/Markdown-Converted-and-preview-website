import argparse
import os
import time
from fpdf import FPDF, HTMLMixin
from docx import Document
from docx.shared import Inches
import re
from PIL import Image
import mistune
from tqdm import tqdm
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import requests
import ebooklib
from ebooklib import epub
import uuid
import html

# PDF class with clickable links
class PDF(FPDF, HTMLMixin):
    pass

def get_video_thumbnail(video_url, assets_dir="assets"):
    """
    Return the path to a thumbnail image for a video link.
    Supports YouTube, Vimeo, and direct video files. Falls back to standard link image if not available.
    """
    print(f"[DEBUG] Processing video/link URL: {video_url}")
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)
    # YouTube
    yt_patterns = [
        r"youtu\.be/([\w-]{11})",
        r"youtube\.com/embed/([\w-]{11})",
        r"youtube\.com/v/([\w-]{11})",
        r"youtube\.com/watch\?v=([\w-]{11})",
        r"youtube\.com/.*[&?]v=([\w-]{11})"
    ]
    for pat in yt_patterns:
        match = re.search(pat, video_url)
        if match:
            video_id = match.group(1)
            thumb_url = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
            thumb_path = os.path.join(assets_dir, f"youtube_thumb_{video_id}.jpg")
            print(f"[DEBUG] Identified as YouTube. Video ID: {video_id}, Thumb: {thumb_path}")
            if not os.path.exists(thumb_path):
                try:
                    r = requests.get(thumb_url, timeout=5)
                    if r.status_code == 200:
                        with open(thumb_path, "wb") as f:
                            f.write(r.content)
                        print(f"[DEBUG] Downloaded YouTube thumbnail: {thumb_path}")
                except Exception as e:
                    print(f"[ERROR] Failed to download YouTube thumbnail: {e}")
                    break
            if os.path.exists(thumb_path):
                return thumb_path
    # Vimeo (public API for thumbnail)
    vimeo_match = re.search(r"vimeo\.com/(\d+)", video_url)
    if vimeo_match:
        vimeo_id = vimeo_match.group(1)
        api_url = f"https://vimeo.com/api/v2/video/{vimeo_id}.json"
        try:
            r = requests.get(api_url, timeout=5)
            if r.status_code == 200:
                data = r.json()
                thumb_url = data[0].get("thumbnail_large")
                if thumb_url:
                    thumb_path = os.path.join(assets_dir, f"vimeo_thumb_{vimeo_id}.jpg")
                    if not os.path.exists(thumb_path):
                        img_r = requests.get(thumb_url, timeout=5)
                        if img_r.status_code == 200:
                            with open(thumb_path, "wb") as f:
                                f.write(img_r.content)
                            print(f"[DEBUG] Downloaded Vimeo thumbnail: {thumb_path}")
                    if os.path.exists(thumb_path):
                        return thumb_path
        except Exception as e:
            print(f"[ERROR] Failed to download Vimeo thumbnail: {e}")
    # Direct video file (use default image)
    ext = os.path.splitext(video_url)[1].lower()
    if ext in [".mp4", ".webm", ".mov", ".avi", ".mkv"]:
        print(f"[DEBUG] Direct video file detected, using standard link image.")
        return get_standard_link_image(assets_dir)
    # Fallback: standard image
    print(f"[DEBUG] No video preview found, using standard link image.")
    return get_standard_link_image(assets_dir)

def get_standard_link_image(assets_dir="assets"):
    """
    Ensure a standard link preview image exists in assets_dir. Download if not present.
    Returns the path to the image.
    """
    img_path = os.path.join(assets_dir, "standard_link.png")
    if not os.path.exists(img_path):
        # Download a visually appealing standard link icon (CC0)
        url = "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/External_link_font_awesome.svg/120px-External_link_font_awesome.svg.png"
        try:
            r = requests.get(url, timeout=5)
            if r.status_code == 200:
                with open(img_path, "wb") as f:
                    f.write(r.content)
        except Exception:
            return None
    return img_path if os.path.exists(img_path) else None

# PDF class with clickable links
class PDF(FPDF, HTMLMixin):
    pass

def parse_markdown(md_content):
    """
    Parse markdown for text, images, video links, headings, lists, links, tables, code blocks, and blockquotes.
    Returns a list of dicts with type and content.
    """
    elements = []
    lines = md_content.split('\n')
    image_pattern = re.compile(r'!\[(.*?)\]\((.*?)\)')
    video_pattern = re.compile(r'\[!video\]\((.*?)\)')
    link_pattern = re.compile(r'\[(.*?)\]\((.*?)\)')
    heading_pattern = re.compile(r'^(#{1,6}) (.+)$')
    list_pattern = re.compile(r'^([\*-]|\d+\.) (.+)$')
    table_row_pattern = re.compile(r'^\s*\|(.+)\|\s*$')
    table_sep_pattern = re.compile(r'^\s*\|([\s\-\|:]+)\|\s*$')
    blockquote_pattern = re.compile(r'^\s*>\s*(.+)$')
    code_start_pattern = re.compile(r'^```(\w*)\s*$')
    code_end_pattern = re.compile(r'^```\s*$')
    
    i = 0
    in_code_block = False
    code_language = ''
    code_content = []
    
    while i < len(lines):
        line = lines[i]
        
        # Code block detection
        if not in_code_block and code_start_pattern.match(line):
            in_code_block = True
            code_language = code_start_pattern.match(line).group(1) or 'text'
            code_content = []
            i += 1
            continue
        elif in_code_block and code_end_pattern.match(line):
            elements.append({'type': 'code_block', 'language': code_language, 'content': '\n'.join(code_content)})
            in_code_block = False
            i += 1
            continue
        elif in_code_block:
            code_content.append(line)
            i += 1
            continue
            
        # Blockquote detection
        blockquote_match = blockquote_pattern.match(line)
        if blockquote_match:
            elements.append({'type': 'blockquote', 'content': blockquote_match.group(1)})
            i += 1
            continue
            
        # Table detection
        if table_row_pattern.match(line):
            # Check if next line is a separator (|---|)
            if i+1 < len(lines) and table_sep_pattern.match(lines[i+1]):
                headers = [c.strip() for c in line.strip().strip('|').split('|')]
                rows = []
                i += 2
                while i < len(lines) and table_row_pattern.match(lines[i]):
                    row = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                    rows.append(row)
                    i += 1
                elements.append({'type': 'table', 'headers': headers, 'rows': rows})
                continue
        # Headings
        heading = heading_pattern.match(line)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2)
            elements.append({'type': 'heading', 'level': level, 'content': text})
            i += 1
            continue
        # Lists
        list_match = list_pattern.match(line)
        if list_match:
            content = list_match.group(2)
            img_match = image_pattern.search(content)
            while img_match:
                alt, src = img_match.groups()
                elements.append({'type': 'image', 'alt': alt, 'src': src})
                content = image_pattern.sub('', content, count=1)
                img_match = image_pattern.search(content)
            vid_match = video_pattern.search(content)
            while vid_match:
                url = vid_match.group(1)
                elements.append({'type': 'video', 'url': url})
                content = video_pattern.sub('', content, count=1)
                vid_match = video_pattern.search(content)
            link_match = link_pattern.search(content)
            while link_match:
                text, url = link_match.groups()
                elements.append({'type': 'link', 'text': text, 'url': url})
                content = link_pattern.sub('', content, count=1)
                link_match = link_pattern.search(content)
            if content.strip():
                elements.append({'type': 'list_item', 'content': content.strip()})
            i += 1
            continue
        img_match = image_pattern.search(line)
        while img_match:
            alt, src = img_match.groups()
            elements.append({'type': 'image', 'alt': alt, 'src': src})
            line = image_pattern.sub('', line, count=1)
            img_match = image_pattern.search(line)
        vid_match = video_pattern.search(line)
        while vid_match:
            url = vid_match.group(1)
            elements.append({'type': 'video', 'url': url})
            line = video_pattern.sub('', line, count=1)
            vid_match = video_pattern.search(line)
        link_match = link_pattern.search(line)
        while link_match:
            text, url = link_match.groups()
            elements.append({'type': 'link', 'text': text, 'url': url})
            line = link_pattern.sub('', line, count=1)
            link_match = link_pattern.search(line)
        if line.strip():
            elements.append({'type': 'text', 'content': line.strip()})
        i += 1
    return elements

def convert_markdown(input_file, output_format, output_dir=None, font='Arial', font_size=12, margin=15):
    if output_format not in ['pdf', 'html', 'docx', 'epub']:
        raise ValueError('Unsupported format: ' + output_format)
    # Ensure standard link image exists before conversion
    get_standard_link_image()

    output_ext = output_format
    # Set default output directory if not specified
    if output_dir is None:
        output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    output_file = os.path.join(output_dir, os.path.basename(os.path.splitext(input_file)[0] + '.' + output_ext))

    with open(input_file, encoding='utf-8') as f:
        md_content = f.read()

    if output_format == 'html':
        html = mistune.create_markdown()(md_content)
        with open(output_file, 'w', encoding='utf-8') as out:
            out.write(html)
        print(f'Converted to {output_file}')

    elif output_format == 'epub':
        # Create a new EPUB book
        book = epub.EpubBook()
        
        # Set metadata
        title = os.path.splitext(os.path.basename(input_file))[0]
        book.set_title(title)
        book.set_language('en')
        book.add_author('Markdown Converter')
        
        # Parse markdown content
        elements = parse_markdown(md_content)
        
        # Create chapters based on headings or use a single chapter if no headings
        chapters = []
        current_chapter = None
        current_chapter_content = []
        chapter_counter = 1
        
        # CSS for styling
        css_content = """
        body { font-family: serif; }
        h1 { font-size: 2em; font-weight: bold; }
        h2 { font-size: 1.5em; font-weight: bold; }
        h3 { font-size: 1.3em; font-weight: bold; }
        h4, h5, h6 { font-size: 1.2em; font-weight: bold; }
        img { max-width: 100%; height: auto; }
        pre { background-color: #f5f5f5; padding: 10px; border: 1px solid #ccc; white-space: pre-wrap; }
        code { font-family: monospace; }
        blockquote { margin-left: 20px; padding-left: 10px; border-left: 3px solid #ccc; font-style: italic; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; }
        th { background-color: #f2f2f2; }
        """
        
        css = epub.EpubItem(uid="style", file_name="style/style.css", 
                          media_type="text/css", content=css_content)
        book.add_item(css)
        
        def create_chapter(title, content, file_name):
            chapter = epub.EpubHtml(title=title, file_name=file_name)
            chapter.content = content
            chapter.add_item(css)
            return chapter
        
        # Define element_to_html function outside of the loop
        def element_to_html(el):
            import html as html_module  # Import within function to avoid namespace issues
            
            if el['type'] == 'heading':
                level = el['level']
                return f"<h{level}>{html_module.escape(el['content'])}</h{level}>"
            elif el['type'] == 'list_item':
                return f"<li>{html_module.escape(el['content'])}</li>"
            elif el['type'] == 'text':
                return f"<p>{html_module.escape(el['content'])}</p>"
            elif el['type'] == 'image':
                alt = html_module.escape(el.get('alt', ''))
                src = el['src']
                if os.path.isfile(src):
                    try:
                        # Add image to EPUB
                        img_name = os.path.basename(src)
                        img_id = f"image_{str(uuid.uuid4())[:8]}"
                        with open(src, 'rb') as img_file:
                            img_content = img_file.read()
                            img_item = epub.EpubItem(uid=img_id, file_name=f"images/{img_name}",
                                                   media_type=f"image/{os.path.splitext(src)[1][1:]}", content=img_content)
                            book.add_item(img_item)
                        return f"<img src='images/{img_name}' alt='{alt}' />"
                    except Exception as e:
                        return f"<p>[Image error: {html_module.escape(src)}]</p>"
                else:
                    return f"<p>[Image not found: {html_module.escape(src)}]</p>"
            elif el['type'] == 'video':
                url = el['url']
                return f"<p><a href='{url}'>Video: {html_module.escape(url)}</a></p>"
            elif el['type'] == 'link':
                text = html_module.escape(el['text'])
                url = el['url']
                return f"<p><a href='{url}'>{text}</a></p>"
            elif el['type'] == 'table':
                table_html = "<table>"
                # Headers
                table_html += "<tr>"
                for header in el['headers']:
                    table_html += f"<th>{html_module.escape(header)}</th>"
                table_html += "</tr>"
                # Rows
                for row in el['rows']:
                    table_html += "<tr>"
                    for cell in row:
                        table_html += f"<td>{html_module.escape(cell)}</td>"
                    table_html += "</tr>"
                table_html += "</table>"
                return table_html
            elif el['type'] == 'code_block':
                lang = html_module.escape(el['language'])
                code = html_module.escape(el['content'])
                return f"<pre><code class='language-{lang}'>{code}</code></pre>"
            elif el['type'] == 'blockquote':
                return f"<blockquote>{html_module.escape(el['content'])}</blockquote>"
            else:
                return ""
        
        # Process elements and build chapters
        for el in elements:
            if el['type'] == 'heading' and el['level'] == 1:
                # If we have content for the previous chapter, add it
                if current_chapter_content:
                    if current_chapter is None:
                        current_chapter = f"Chapter {chapter_counter}"
                        chapter_counter += 1
                    
                    chapter_html = ''.join(current_chapter_content)
                    file_name = f"chapter_{len(chapters)+1}.xhtml"
                    chapter = create_chapter(current_chapter, chapter_html, file_name)
                    book.add_item(chapter)
                    chapters.append(chapter)
                
                # Start a new chapter
                current_chapter = el['content']
                current_chapter_content = [element_to_html(el)]
            else:
                html_content = element_to_html(el)
                current_chapter_content.append(html_content)
        
        # Add the last chapter if there's content
        if current_chapter_content:
            if current_chapter is None:
                current_chapter = f"Chapter {chapter_counter}"
            
            chapter_html = ''.join(current_chapter_content)
            file_name = f"chapter_{len(chapters)+1}.xhtml"
            chapter = create_chapter(current_chapter, chapter_html, file_name)
            book.add_item(chapter)
            chapters.append(chapter)
        
        # Add chapters to the book
        book.toc = chapters
        book.spine = ['nav'] + chapters
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())
        
        # Write the EPUB file
        epub.write_epub(output_file, book, {})
        print(f'Converted to {output_file}')

    elif output_format == 'pdf':
        pdf = PDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=margin)
        pdf.set_font(font, size=font_size)
        elements = parse_markdown(md_content)
        for el in elements:
            if el['type'] == 'heading':
                size = font_size + (8 - el['level'] * 2)
                pdf.set_font(font, 'B', size)
                pdf.multi_cell(0, 10, el['content'])
                pdf.set_font(font, '', font_size)
            elif el['type'] == 'code_block':
                # Format code block with gray background, monospace font and border
                original_font = pdf.font_family
                original_style = pdf.font_style
                original_size = pdf.font_size_pt
                
                # Save current position
                x = pdf.get_x()
                y = pdf.get_y()
                
                # Draw background and border
                pdf.set_fill_color(240, 240, 240)  # Light gray
                pdf.set_draw_color(200, 200, 200)  # Border color
                
                # Calculate height of code block
                pdf.set_font('Courier', '', font_size - 1)
                lines = el['content'].split('\n')
                line_height = 6  # Height per line of code
                padding = 10     # Padding around code block
                block_height = len(lines) * line_height + 2 * padding
                
                # Draw rectangle with border and fill
                pdf.rect(x, y, pdf.w - 2*x, block_height, 'DF')
                
                # Add language label if provided
                if el['language'] and el['language'] != 'text':
                    pdf.set_xy(x + 5, y + 5)
                    pdf.set_text_color(100, 100, 100)  # Dark gray
                    pdf.set_font('Courier', 'B', font_size - 2)
                    pdf.cell(30, 4, el['language'], 0, 1, 'L')
                    code_start_y = y + padding + 4
                else:
                    code_start_y = y + padding
                
                # Print code content with preserved spacing
                pdf.set_text_color(0, 0, 0)  # Black text
                pdf.set_font('Courier', '', font_size - 1)
                
                # Position for code content
                pdf.set_xy(x + padding, code_start_y)
                
                # Print each line of code, preserving indentation
                for line in lines:
                    # Replace tabs with spaces to ensure consistent indentation
                    line = line.replace('\t', '    ')
                    pdf.cell(0, line_height, line, 0, 1, 'L')
                
                # Reset position and font
                pdf.set_y(y + block_height + 5)  # Add some space after code block
                pdf.set_font(original_font, original_style, original_size)
                pdf.set_text_color(0, 0, 0)  # Reset text color
                
            elif el['type'] == 'blockquote':
                # Format blockquote with left border and italic style
                x = pdf.get_x()
                y = pdf.get_y()
                
                # Draw left border
                pdf.set_draw_color(100, 100, 100)  # Gray border
                pdf.line(x + 2, y, x + 2, y + 10)  # Vertical line
                
                # Set italic style
                pdf.set_font(font, 'I', font_size)
                pdf.set_text_color(80, 80, 80)  # Dark gray text
                
                # Print blockquote with indent
                pdf.set_xy(x + 8, y)
                pdf.multi_cell(0, 10, el['content'])
                
                # Reset font
                pdf.set_font(font, '', font_size)
                pdf.set_text_color(0, 0, 0)  # Black text
            elif el['type'] == 'table':
                # Render table headers
                col_width = pdf.w / (len(el['headers']) + 1)
                pdf.set_font(font, 'B', font_size)
                for header in el['headers']:
                    pdf.cell(col_width, 10, header, border=1)
                pdf.ln(10)
                pdf.set_font(font, '', font_size)
                # Render table rows
                for row in el['rows']:
                    for cell in row:
                        pdf.cell(col_width, 10, cell, border=1)
                    pdf.ln(10)
            elif el['type'] == 'list_item':
                pdf.cell(10)
                pdf.multi_cell(0, 10, "- " + el['content'])
            elif el['type'] == 'image':
                img_path = el['src']
                if os.path.isfile(img_path):
                    try:
                        img = Image.open(img_path)
                        width, height = img.size
                        max_width = 160  # mm
                        aspect = height / width
                        new_width = min(max_width, width * 0.264583)
                        new_height = new_width * aspect
                        pdf.ln(2)
                        pdf.image(img_path, w=new_width, h=new_height)
                        pdf.ln(2)
                    except Exception as e:
                        pdf.multi_cell(0, 10, f"[Image error: {img_path}]")
                else:
                    pdf.multi_cell(0, 10, f"[Image not found: {img_path}]")
            elif el['type'] == 'video':
                url = el['url']
                thumb_path = get_video_thumbnail(url)
                print(f"[DEBUG] Using preview for video: {url}, thumb_path: {thumb_path}")
                if thumb_path and os.path.isfile(thumb_path):
                    try:
                        img = Image.open(thumb_path)
                        width, height = img.size
                        max_width = 40  # mm (smaller for inline)
                        aspect = height / width
                        new_width = min(max_width, width * 0.264583)
                        new_height = new_width * aspect
                        x = pdf.get_x()
                        y = pdf.get_y()
                        pdf.image(thumb_path, x=x, y=y, w=new_width, h=new_height, link=url)
                        pdf.set_xy(x + new_width + 2, y)
                        pdf.set_text_color(0, 0, 255)
                        pdf.cell(0, new_height, f"YouTube Video", ln=1, link=url)
                        pdf.set_text_color(0, 0, 0)
                        pdf.ln(2)
                    except Exception as e:
                        print(f"[ERROR] Failed to embed video preview: {e}")
                        pdf.set_text_color(0, 0, 255)
                        pdf.cell(0, 10, f"[Video link] {url}", ln=1, link=url)
                        pdf.set_text_color(0, 0, 0)
                else:
                    print(f"[DEBUG] Fallback to text for video: {url}")
                    pdf.set_text_color(0, 0, 255)
                    pdf.cell(0, 10, f"[Video link] {url}", ln=1, link=url)
                    pdf.set_text_color(0, 0, 0)
            elif el['type'] == 'link':
                url = el['url']
                thumb_path = get_video_thumbnail(url)
                print(f"[DEBUG] Using preview for link: {url}, thumb_path: {thumb_path}")
                if thumb_path and os.path.isfile(thumb_path):
                    try:
                        img = Image.open(thumb_path)
                        width, height = img.size
                        max_width = 10
                        aspect = height / width
                        new_width = min(max_width, width * 0.264583)
                        new_height = new_width * aspect
                        x = pdf.get_x()
                        y = pdf.get_y()
                        pdf.image(thumb_path, x=x, y=y, w=new_width, h=new_height, link=url)
                        pdf.set_xy(x + new_width + 2, y)
                        pdf.set_text_color(0, 0, 255)
                        pdf.cell(0, new_height, f"{el['text']}", ln=1, link=url)
                        pdf.set_text_color(0, 0, 0)
                        pdf.ln(2)
                    except Exception as e:
                        print(f"[ERROR] Failed to embed link preview: {e}")
                        pdf.set_text_color(0, 0, 255)
                        pdf.cell(0, 10, f"{el['text']} ({url})", ln=1, link=url)
                        pdf.set_text_color(0, 0, 0)
                else:
                    print(f"[DEBUG] Fallback to text for link: {url}")
                    pdf.set_text_color(0, 0, 255)
                    pdf.cell(0, 10, f"{el['text']} ({url})", ln=1, link=url)
                    pdf.set_text_color(0, 0, 0)
            elif el['type'] == 'text':
                pdf.multi_cell(0, 10, el['content'])
        pdf.output(output_file)
        print(f'Converted to {output_file}')

    elif output_format == 'docx':
        doc = Document()
        elements = parse_markdown(md_content)
        for el in elements:
            if el['type'] == 'heading':
                doc.add_heading(el['content'], level=min(el['level'], 4))
            elif el['type'] == 'list_item':
                doc.add_paragraph(el['content'], style='List Bullet')
            elif el['type'] == 'image':
                img_path = el['src']
                if os.path.isfile(img_path):
                    try:
                        doc.add_picture(img_path, width=Inches(4))
                    except Exception as e:
                        doc.add_paragraph(f"[Image error: {img_path}]")
                else:
                    doc.add_paragraph(f"[Image not found: {img_path}]")
            elif el['type'] == 'video':
                doc.add_paragraph(f"[Video link] {el['url']}")
            elif el['type'] == 'link':
                doc.add_paragraph(f"{el['text']} ({el['url']})")
            elif el['type'] == 'text':
                doc.add_paragraph(el['content'])
        doc.save(output_file)
        print(f'Converted to {output_file}')

def batch_convert(files, output_format, output_dir=None, **kwargs):
    for file in tqdm(files, desc="Batch converting"):
        try:
            convert_markdown(file, output_format, output_dir, **kwargs)
        except Exception as e:
            print(f"Error converting {file}: {e}")

class WatchHandler(FileSystemEventHandler):
    def __init__(self, input_file, output_format, output_dir, kwargs):
        self.input_file = input_file
        self.output_format = output_format
        self.output_dir = output_dir
        self.kwargs = kwargs
    def on_modified(self, event):
        if event.src_path.endswith(self.input_file):
            print(f"Detected change in {self.input_file}, converting...")
            convert_markdown(self.input_file, self.output_format, self.output_dir, **self.kwargs)

def main():
    parser = argparse.ArgumentParser(description='Convert Markdown to PDF, HTML, DOCX, or EPUB.')
    parser.add_argument('--format', choices=['pdf', 'html', 'docx', 'epub'], required=True, help='Output format')
    parser.add_argument('--input', nargs='+', default=['content.md'], help='Input markdown file(s)')
    parser.add_argument('--output-dir', default=None, help='Output directory')
    parser.add_argument('--font', default='Arial', help='PDF font')
    parser.add_argument('--font-size', type=int, default=12, help='PDF font size')
    parser.add_argument('--margin', type=int, default=15, help='PDF margin in mm')
    parser.add_argument('--watch', action='store_true', help='Watch for changes and auto-convert')
    args = parser.parse_args()
    
    if len(args.input) > 1:
        batch_convert(args.input, args.format, args.output_dir, font=args.font, font_size=args.font_size, margin=args.margin)
    else:
        if args.watch:
            event_handler = WatchHandler(args.input[0], args.format, args.output_dir, dict(font=args.font, font_size=args.font_size, margin=args.margin))
            observer = Observer()
            observer.schedule(event_handler, path=os.path.dirname(args.input[0]) or '.', recursive=False)
            observer.start()
            print(f"Watching {args.input[0]} for changes. Press Ctrl+C to stop.")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                observer.stop()
            observer.join()
        else:
            convert_markdown(args.input[0], args.format, args.output_dir, font=args.font, font_size=args.font_size, margin=args.margin)

if __name__ == '__main__':
    main()
