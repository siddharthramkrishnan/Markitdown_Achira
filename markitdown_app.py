"""
MarkItDown File Converter
=========================
Converts PDF, DOCX, PPTX, XLSX, images, HTML, CSV and more → Markdown
using Microsoft's MarkItDown library.

Usage:
    pip install markitdown[all] flask
    python markitdown_app.py

Then open:  http://localhost:5000
"""

import os
import tempfile
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string
from markitdown import MarkItDown

app = Flask(__name__)
_md_plain = MarkItDown()


def _get_md(api_key: str = "", model: str = "gpt-4o") -> MarkItDown:
    key = api_key or os.environ.get("OPENAI_API_KEY", "")
    if key:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        return MarkItDown(llm_client=client, llm_model=model)
    return _md_plain

SUPPORTED = [
    ".pdf", ".docx", ".doc", ".pptx", ".ppt",
    ".xlsx", ".xls", ".csv", ".html", ".htm",
    ".txt", ".md", ".jpg", ".jpeg", ".png",
    ".zip", ".epub", ".xml", ".json",
]

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MarkItDown Converter</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #0e0e0e;
    --surface: #161616;
    --surface2: #1f1f1f;
    --border: #2a2a2a;
    --accent: #78f5c6;
    --accent2: #c8f578;
    --text: #e8e8e8;
    --muted: #666;
    --danger: #f57878;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'IBM Plex Sans', sans-serif;
    font-weight: 300;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }
  header {
    border-bottom: 1px solid var(--border);
    padding: 1.2rem 2rem;
    display: flex;
    align-items: baseline;
    gap: 12px;
  }
  header h1 {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.1rem;
    font-weight: 500;
    color: var(--accent);
    letter-spacing: -0.02em;
  }
  header span {
    font-size: 0.78rem;
    color: var(--muted);
    font-family: 'IBM Plex Mono', monospace;
  }
  .main {
    display: grid;
    grid-template-columns: 380px 1fr;
    flex: 1;
    height: calc(100vh - 57px);
  }
  .left {
    border-right: 1px solid var(--border);
    padding: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 1.2rem;
    overflow-y: auto;
  }
  .drop-zone {
    border: 1.5px dashed var(--border);
    border-radius: 6px;
    padding: 2.5rem 1rem;
    text-align: center;
    cursor: pointer;
    transition: border-color 0.2s, background 0.2s;
    background: var(--surface);
  }
  .drop-zone:hover, .drop-zone.over {
    border-color: var(--accent);
    background: rgba(120,245,198,0.04);
  }
  .drop-icon {
    font-size: 2rem;
    margin-bottom: 0.6rem;
    display: block;
  }
  .drop-zone p {
    font-size: 0.82rem;
    color: var(--muted);
    line-height: 1.5;
  }
  .drop-zone p strong {
    color: var(--accent);
    font-weight: 500;
  }
  input[type="file"] { display: none; }
  .file-info {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.75rem 1rem;
    font-size: 0.8rem;
    display: none;
  }
  .file-info .fname {
    font-family: 'IBM Plex Mono', monospace;
    color: var(--accent2);
    word-break: break-all;
  }
  .file-info .fsize {
    color: var(--muted);
    margin-top: 3px;
  }
  .btn {
    background: var(--accent);
    color: #0e0e0e;
    border: none;
    border-radius: 4px;
    padding: 0.65rem 1rem;
    font-size: 0.85rem;
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 500;
    cursor: pointer;
    width: 100%;
    transition: opacity 0.15s, transform 0.1s;
    letter-spacing: 0.01em;
  }
  .btn:hover:not(:disabled) { opacity: 0.88; transform: translateY(-1px); }
  .btn:disabled { opacity: 0.35; cursor: not-allowed; transform: none; }
  .btn-outline {
    background: transparent;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.55rem 1rem;
    font-size: 0.8rem;
    font-family: 'IBM Plex Mono', monospace;
    cursor: pointer;
    width: 100%;
    transition: border-color 0.15s, color 0.15s;
  }
  .btn-outline:hover { border-color: var(--accent); color: var(--accent); }
  .section-label {
    font-size: 0.7rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    font-family: 'IBM Plex Mono', monospace;
    margin-bottom: 0.4rem;
  }
  .url-row { display: flex; flex-direction: column; gap: 0.5rem; }
  .url-input {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.6rem 0.8rem;
    color: var(--text);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    width: 100%;
    outline: none;
    transition: border-color 0.15s;
  }
  .url-input:focus { border-color: var(--accent); }
  .formats {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }
  .fmt-tag {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 3px;
    padding: 2px 7px;
    font-size: 0.68rem;
    font-family: 'IBM Plex Mono', monospace;
    color: var(--muted);
  }
  .ai-section {
    border: 1px solid var(--border);
    border-radius: 6px;
    overflow: hidden;
  }
  .ai-header {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0.55rem 0.75rem;
    cursor: pointer;
    background: var(--surface2);
    user-select: none;
    font-size: 0.78rem;
    font-family: 'IBM Plex Mono', monospace;
  }
  .ai-header:hover { background: #252525; }
  .ai-badge {
    font-size: 0.62rem;
    background: rgba(120,245,198,0.12);
    color: var(--accent);
    border: 1px solid rgba(120,245,198,0.25);
    border-radius: 3px;
    padding: 1px 5px;
    margin-left: auto;
  }
  .ai-toggle { font-size: 0.65rem; color: var(--muted); }
  .ai-body {
    padding: 0.8rem 0.75rem;
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
    border-top: 1px solid var(--border);
  }
  .ai-body.hidden { display: none; }
  .ai-row { display: flex; flex-direction: column; gap: 3px; }
  .ai-label { font-size: 0.68rem; color: var(--muted); font-family: 'IBM Plex Mono', monospace; }
  .ai-input {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.5rem 0.7rem;
    color: var(--text);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.76rem;
    width: 100%;
    outline: none;
    transition: border-color 0.15s;
  }
  .ai-input:focus { border-color: var(--accent); }
  .ai-select {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 0.5rem 0.7rem;
    color: var(--text);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.76rem;
    width: 100%;
    outline: none;
    cursor: pointer;
  }
  .ai-hint { font-size: 0.66rem; color: var(--muted); line-height: 1.4; }
  .llm-pill {
    display: inline-block;
    background: rgba(120,245,198,0.1);
    color: var(--accent);
    border: 1px solid rgba(120,245,198,0.2);
    border-radius: 3px;
    padding: 1px 6px;
    font-size: 0.66rem;
    font-family: 'IBM Plex Mono', monospace;
    vertical-align: middle;
    margin-left: 4px;
  }
  .right {
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .result-toolbar {
    border-bottom: 1px solid var(--border);
    padding: 0.7rem 1.5rem;
    display: flex;
    align-items: center;
    gap: 1rem;
    background: var(--surface);
  }
  .tab {
    font-size: 0.78rem;
    font-family: 'IBM Plex Mono', monospace;
    color: var(--muted);
    cursor: pointer;
    padding: 2px 0;
    border-bottom: 1.5px solid transparent;
    transition: color 0.15s, border-color 0.15s;
  }
  .tab.active { color: var(--accent); border-bottom-color: var(--accent); }
  .copy-btn {
    margin-left: auto;
    background: transparent;
    border: 1px solid var(--border);
    color: var(--muted);
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 0.72rem;
    font-family: 'IBM Plex Mono', monospace;
    cursor: pointer;
    transition: color 0.15s, border-color 0.15s;
  }
  .copy-btn:hover { color: var(--accent); border-color: var(--accent); }
  .result-body {
    flex: 1;
    overflow-y: auto;
    padding: 1.5rem;
  }
  #raw-view {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 1.2rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.75;
    color: #b8f5d8;
    white-space: pre-wrap;
    word-break: break-word;
    min-height: 200px;
  }
  #rendered-view {
    font-size: 0.9rem;
    line-height: 1.75;
    color: var(--text);
    max-width: 720px;
  }
  #rendered-view h1 { font-size: 1.5rem; font-weight: 500; margin: 1.2rem 0 0.6rem; color: var(--accent); }
  #rendered-view h2 { font-size: 1.15rem; font-weight: 500; margin: 1rem 0 0.5rem; }
  #rendered-view h3 { font-size: 1rem; font-weight: 500; margin: 0.8rem 0 0.4rem; color: var(--accent2); }
  #rendered-view p { margin: 0.5rem 0; }
  #rendered-view code { font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; background: var(--surface2); padding: 1px 5px; border-radius: 3px; color: var(--accent2); }
  #rendered-view pre { background: var(--surface2); border: 1px solid var(--border); border-radius: 6px; padding: 1rem; overflow-x: auto; margin: 0.8rem 0; }
  #rendered-view pre code { background: none; padding: 0; }
  #rendered-view ul, #rendered-view ol { padding-left: 1.5rem; margin: 0.5rem 0; }
  #rendered-view li { margin: 0.2rem 0; }
  #rendered-view blockquote { border-left: 3px solid var(--accent); padding-left: 1rem; color: var(--muted); margin: 0.8rem 0; }
  #rendered-view table { border-collapse: collapse; width: 100%; margin: 0.8rem 0; font-size: 0.82rem; }
  #rendered-view th { background: var(--surface2); padding: 6px 12px; border: 1px solid var(--border); color: var(--accent); font-weight: 500; text-align: left; }
  #rendered-view td { padding: 6px 12px; border: 1px solid var(--border); }
  #rendered-view hr { border: none; border-top: 1px solid var(--border); margin: 1rem 0; }
  #rendered-view strong { font-weight: 500; color: #fff; }
  .placeholder {
    color: var(--muted);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
    text-align: center;
    padding: 4rem 2rem;
  }
  .placeholder .big { font-size: 2.5rem; margin-bottom: 0.8rem; opacity: 0.3; }
  .status-bar {
    border-top: 1px solid var(--border);
    padding: 0.4rem 1.5rem;
    font-size: 0.7rem;
    font-family: 'IBM Plex Mono', monospace;
    color: var(--muted);
    display: flex;
    gap: 1.5rem;
  }
  .status-bar .ok { color: var(--accent); }
  .status-bar .err { color: var(--danger); }
  .spinner {
    display: inline-block; width: 12px; height: 12px;
    border: 1.5px solid var(--border); border-top-color: var(--accent);
    border-radius: 50%; animation: spin 0.7s linear infinite;
    vertical-align: middle; margin-right: 5px;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>
<header>
  <h1>⬛ markitdown</h1>
  <span>microsoft/markitdown — file → markdown converter</span>
</header>
<div class="main">
  <!-- LEFT PANEL -->
  <div class="left">
    <div>
      <div class="section-label">Upload file</div>
      <div class="drop-zone" id="dropZone" onclick="document.getElementById('fileInput').click()">
        <span class="drop-icon">📂</span>
        <p><strong>Click or drag & drop</strong><br>any supported file format</p>
      </div>
      <input type="file" id="fileInput">
    </div>

    <div class="file-info" id="fileInfo">
      <div class="fname" id="fileName">—</div>
      <div class="fsize" id="fileSize">—</div>
    </div>

    <button class="btn" id="convertBtn" disabled onclick="convertFile()">
      Convert → Markdown
    </button>

    <div style="border-top: 1px solid var(--border); padding-top: 1rem;">
      <div class="section-label">Or convert from URL</div>
      <div class="url-row">
        <input class="url-input" type="text" id="urlInput" placeholder="https://example.com/file.pdf">
        <button class="btn-outline" onclick="convertUrl()">Fetch & Convert</button>
      </div>
    </div>

    <div class="ai-section">
      <div class="ai-header" onclick="toggleAI()">
        <span>AI Enhancement</span>
        <span class="ai-badge">OpenAI</span>
        <span class="ai-toggle" id="aiToggleIcon">▶</span>
      </div>
      <div class="ai-body hidden" id="aiBody">
        <div class="ai-row">
          <span class="ai-label">OpenAI API Key</span>
          <input class="ai-input" type="password" id="openaiKey" placeholder="sk-…" autocomplete="off">
        </div>
        <div class="ai-row">
          <span class="ai-label">Model</span>
          <select class="ai-select" id="openaiModel">
            <option value="gpt-4o">gpt-4o (recommended)</option>
            <option value="gpt-4o-mini">gpt-4o-mini (faster)</option>
            <option value="gpt-4-turbo">gpt-4-turbo</option>
            <option value="gpt-4">gpt-4</option>
          </select>
        </div>
        <p class="ai-hint">When set, images are described and complex documents get richer extraction. Key is sent only to your own OpenAI account and never stored.</p>
      </div>
    </div>

    <div>
      <div class="section-label">Supported formats</div>
      <div class="formats">
        {% for fmt in formats %}
        <span class="fmt-tag">{{ fmt }}</span>
        {% endfor %}
      </div>
    </div>
  </div>

  <!-- RIGHT PANEL -->
  <div class="right">
    <div class="result-toolbar">
      <div class="tab active" id="tab-raw" onclick="switchTab('raw')">raw markdown</div>
      <div class="tab" id="tab-rendered" onclick="switchTab('rendered')">rendered preview</div>
      <button class="copy-btn" onclick="copyMarkdown()">copy</button>
      <button class="copy-btn" id="downloadBtn" onclick="downloadMarkdown()" style="display:none">download .md</button>
    </div>
    <div class="result-body">
      <div id="placeholder" class="placeholder">
        <div class="big">≡</div>
        Upload a file or paste a URL to convert it to Markdown
      </div>
      <div id="raw-view" style="display:none"></div>
      <div id="rendered-view" style="display:none"></div>
    </div>
    <div class="status-bar" id="statusBar">
      <span>ready</span>
    </div>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script>
  let currentTab = 'raw';
  let markdownContent = '';
  let selectedFile = null;

  function toggleAI() {
    const body = document.getElementById('aiBody');
    const icon = document.getElementById('aiToggleIcon');
    const hidden = body.classList.toggle('hidden');
    icon.textContent = hidden ? '▶' : '▼';
  }

  function getAIParams() {
    return {
      api_key: document.getElementById('openaiKey').value.trim(),
      model: document.getElementById('openaiModel').value,
    };
  }

  const dropZone = document.getElementById('dropZone');
  const fileInput = document.getElementById('fileInput');

  dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('over'); });
  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('over'));
  dropZone.addEventListener('drop', e => {
    e.preventDefault(); dropZone.classList.remove('over');
    const f = e.dataTransfer.files[0];
    if (f) selectFile(f);
  });
  fileInput.addEventListener('change', () => {
    if (fileInput.files[0]) selectFile(fileInput.files[0]);
  });

  function selectFile(f) {
    selectedFile = f;
    const info = document.getElementById('fileInfo');
    document.getElementById('fileName').textContent = f.name;
    document.getElementById('fileSize').textContent = formatSize(f.size);
    info.style.display = 'block';
    document.getElementById('convertBtn').disabled = false;
    setStatus('file selected: ' + f.name);
  }

  function formatSize(n) {
    if (n < 1024) return n + ' B';
    if (n < 1048576) return (n/1024).toFixed(1) + ' KB';
    return (n/1048576).toFixed(1) + ' MB';
  }

  async function convertFile() {
    if (!selectedFile) return;
    const btn = document.getElementById('convertBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span>Converting…';
    setStatus('<span class="spinner"></span>converting…');

    const { api_key, model } = getAIParams();
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('api_key', api_key);
    formData.append('model', model);

    try {
      const res = await fetch('/convert', { method: 'POST', body: formData });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      showResult(data.markdown, data.title, data.chars, data.lines, data.llm_used);
    } catch (err) {
      setStatus('<span class="err">error: ' + err.message + '</span>');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Convert → Markdown';
    }
  }

  async function convertUrl() {
    const url = document.getElementById('urlInput').value.trim();
    if (!url) return;
    setStatus('<span class="spinner"></span>fetching & converting…');
    const { api_key, model } = getAIParams();

    try {
      const res = await fetch('/convert-url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url, api_key, model })
      });
      const data = await res.json();
      if (data.error) throw new Error(data.error);
      showResult(data.markdown, data.title, data.chars, data.lines, data.llm_used);
    } catch (err) {
      setStatus('<span class="err">error: ' + err.message + '</span>');
    }
  }

  function showResult(md, title, chars, lines, llmUsed) {
    markdownContent = md;
    document.getElementById('placeholder').style.display = 'none';
    document.getElementById('raw-view').textContent = md;
    document.getElementById('rendered-view').innerHTML = marked.parse(md);
    document.getElementById('downloadBtn').style.display = '';
    switchTab(currentTab);
    setStatus(
      '<span class="ok">✓ converted</span>' +
      (llmUsed ? '<span class="llm-pill">AI enhanced</span>' : '') +
      (title ? ' &nbsp;|&nbsp; ' + escHtml(title) : '') +
      ' &nbsp;|&nbsp; ' + chars.toLocaleString() + ' chars' +
      ' &nbsp;|&nbsp; ' + lines.toLocaleString() + ' lines'
    );
  }

  function switchTab(tab) {
    currentTab = tab;
    document.getElementById('tab-raw').classList.toggle('active', tab === 'raw');
    document.getElementById('tab-rendered').classList.toggle('active', tab === 'rendered');
    document.getElementById('raw-view').style.display = tab === 'raw' ? 'block' : 'none';
    document.getElementById('rendered-view').style.display = tab === 'rendered' ? 'block' : 'none';
  }

  function copyMarkdown() {
    if (!markdownContent) return;
    navigator.clipboard.writeText(markdownContent).then(() => {
      const btn = document.querySelector('.copy-btn');
      btn.textContent = 'copied!';
      setTimeout(() => btn.textContent = 'copy', 1500);
    });
  }

  function downloadMarkdown() {
    if (!markdownContent) return;
    const filename = (selectedFile ? selectedFile.name.replace(/\.[^.]+$/, '') : 'converted') + '.md';
    const blob = new Blob([markdownContent], { type: 'text/markdown' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  function setStatus(html) {
    document.getElementById('statusBar').innerHTML = html;
  }

  function escHtml(s) {
    return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  }
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML, formats=SUPPORTED)

@app.route("/convert", methods=["POST"])
def convert():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f = request.files["file"]
    suffix = Path(f.filename).suffix.lower() or ".bin"
    api_key = request.form.get("api_key", "").strip()
    model = request.form.get("model", "gpt-4o").strip() or "gpt-4o"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        f.save(tmp.name)
        tmp_path = tmp.name

    try:
        result = _get_md(api_key, model).convert(tmp_path)
        markdown = getattr(result, "markdown", None) or result.text_content or ""
        return jsonify({
            "markdown": markdown,
            "title": result.title or "",
            "chars": len(markdown),
            "lines": markdown.count("\n") + 1,
            "llm_used": bool(api_key),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        os.unlink(tmp_path)

@app.route("/convert-url", methods=["POST"])
def convert_url():
    data = request.get_json()
    url = data.get("url", "").strip()
    api_key = data.get("api_key", "").strip()
    model = data.get("model", "gpt-4o").strip() or "gpt-4o"
    if not url:
        return jsonify({"error": "No URL provided"}), 400
    try:
        result = _get_md(api_key, model).convert_url(url)
        markdown = getattr(result, "markdown", None) or result.text_content or ""
        return jsonify({
            "markdown": markdown,
            "title": result.title or "",
            "chars": len(markdown),
            "lines": markdown.count("\n") + 1,
            "llm_used": bool(api_key),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("\n  MarkItDown Converter")
    print("  ─────────────────────")
    print("  Open: http://localhost:5000\n")
    app.run(debug=True, port=5000)
