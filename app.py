from flask import Flask, request, render_template_string
from pipeline import run_pipeline
import html

app = Flask(__name__)

TEMPLATE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AIA — Article Insight Assistant</title>
  <style>
    :root { --bg:#0b1020; --panel:#0f1530; --muted:#9fb3ff; --text:#e7ecff; --accent:#5b7cff; --line:#1c2548; }
    * { box-sizing: border-box; }
    body { background: var(--bg); color: var(--text); font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin:0; }
    header { padding: 20px; text-align:center; background: var(--panel); border-bottom: 1px solid var(--line); position: sticky; top:0; z-index:10; }
    h1 { margin:0; font-size: 22px; letter-spacing: .3px; }
    main { max-width: 1100px; margin: 24px auto; padding: 0 16px; display: grid; gap: 16px; }
    .card { background: var(--panel); border: 1px solid var(--line); border-radius: 16px; padding: 16px; }
    textarea { width: 100%; min-height: 220px; padding: 12px; border-radius: 12px; border: 1px solid var(--line); background: #0b1533; color: var(--text); }
    button { padding: 10px 14px; border-radius: 10px; border: 1px solid #3450a1; background: #1a2a63; color: var(--text); cursor: pointer; }
    .grid-2 { display:grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .grid-3 { display:grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    .chip { display:inline-block; padding:4px 8px; border-radius: 999px; background:#14204a; border:1px solid #243774; margin: 3px 4px 0 0; font-size: 12px; color: var(--muted); }
    dl { display: grid; grid-template-columns: max-content 1fr; gap: 6px 12px; }
    dt { color: var(--muted); }
    table { width: 100%; border-collapse: collapse; font-size: 14px; }
    th, td { padding: 6px 8px; border-bottom: 1px solid var(--line); text-align: left; }
    details { border: 1px solid var(--line); border-radius: 12px; padding: 10px 12px; background: #0b1533; }
    summary { cursor: pointer; font-weight: 600; }
    .muted { color: var(--muted); }
    .number { font-feature-settings: 'tnum' 1, 'lnum' 1; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    @media (max-width: 900px){ .grid-2, .row, .grid-3 { grid-template-columns: 1fr; } }
    .meter { height: 12px; background: #0b1533; border: 1px solid var(--line); border-radius: 999px; overflow: hidden; }
    .meter>div { height: 100%; background: linear-gradient(90deg, #5575ff, #7aa6ff); width: 0%; }
    .section-block { padding: 10px 0; border-bottom: 1px dashed var(--line); }
    .section-block:last-child { border-bottom: 0; }
    .badge { padding: 2px 6px; border: 1px solid var(--line); border-radius: 6px; color: var(--muted); font-size: 12px; }
    .small { font-size: 12px; }
  </style>
</head>
<body>
  <header><h1>📰 AIA — Article Insight Assistant</h1></header>
  <main>
    <div class="card">
      <form method="POST">
        <label class="small"><input type="checkbox" name="topics" value="1" {% if topics %}checked{% endif %}> Topic modeling (LDA)</label>
        <textarea name="text" placeholder="Paste an article here…">{{ text|default("") }}</textarea>
        <div style="display:flex; gap:8px; margin-top: 10px;">
          <button type="submit">Analyze</button>
          {% if analyzed %}<span class="badge">Analyzed ✅</span>{% endif %}
        </div>
      </form>
    </div>

    {% if analyzed %}
    <div class="grid-2">
      <div class="card">
        <h3>Metadata</h3>
        {% if out.preprocess.metadata %}
          <dl>
            {% for k,v in out.preprocess.metadata.items() %}
              <dt>{{ k|capitalize }}</dt><dd>{{ v }}</dd>
            {% endfor %}
          </dl>
        {% else %}
          <p class="muted">No explicit metadata detected.</p>
        {% endif %}
        <h3 style="margin-top:16px;">Artifacts</h3>
        <div class="grid-2">
          <div>
            <div class="small muted">URLs</div>
            {% if out.preprocess.artifacts.urls %}
              {% for u in out.preprocess.artifacts.urls[:15] %}<div class="chip">{{ u }}</div>{% endfor %}
            {% else %}<div class="muted small">—</div>{% endif %}
          </div>
          <div>
            <div class="small muted">Emails</div>
            {% if out.preprocess.artifacts.emails %}
              {% for e in out.preprocess.artifacts.emails[:15] %}<div class="chip">{{ e }}</div>{% endfor %}
            {% else %}<div class="muted small">—</div>{% endif %}
          </div>
          <div>
            <div class="small muted">Citations</div>
            {% if out.preprocess.artifacts.citations_square_or_year %}
              {% for c in out.preprocess.artifacts.citations_square_or_year[:15] %}<div class="chip">{{ c }}</div>{% endfor %}
            {% else %}<div class="muted small">—</div>{% endif %}
          </div>
          <div>
            <div class="small muted">Headings</div>
            {% if out.preprocess.artifacts.headings %}
              {% for h in out.preprocess.artifacts.headings[:15] %}<div class="chip">{{ h }}</div>{% endfor %}
            {% else %}<div class="muted small">—</div>{% endif %}
          </div>
        </div>
      </div>

      <div class="card">
        <h3>Sentiment & Labels</h3>
        {% set v = out.sentiment.vader %}
        <div style="display:grid; grid-template-columns: 1fr 1fr; gap: 8px;">
          <div>
            <div class="small muted">VADER compound</div>
            <div class="number">{{ "%.3f"|format(v.compound) }}</div>
            <div class="meter"><div style="width: {{ ((v.compound+1)/2)*100 }}%;"></div></div>
            <div class="small muted">neg: {{ "%.2f"|format(v.neg) }} &nbsp; neu: {{ "%.2f"|format(v.neu) }} &nbsp; pos: {{ "%.2f"|format(v.pos) }}</div>
          </div>
          <div>
            <div class="small muted">TextBlob</div>
            <div class="number">polarity {{ "%.3f"|format(out.sentiment.textblob.polarity) }} · subjectivity {{ "%.3f"|format(out.sentiment.textblob.subjectivity) }}</div>
          </div>
        </div>
        <div style="margin-top:10px;">
          <div class="small muted">Heuristic Labels</div>
          {% for lbl,score in out.labels.items() %}<div class="chip">{{ lbl }}: {{ "%.2f"|format(score) }}</div>{% endfor %}
        </div>
      </div>
    </div>

    <div class="card">
      <h3>Sections</h3>
      {% if out.preprocess.sections %}
        {% for title, content in out.preprocess.sections %}
          <div class="section-block">
            <details {% if loop.first %}open{% endif %}>
              <summary>{{ title }}</summary>
              <div style="margin-top:8px; white-space: pre-wrap;">{{ content }}</div>
            </details>
          </div>
        {% endfor %}
      {% else %}
        <p class="muted">No sections detected.</p>
      {% endif %}
    </div>

    <div class="grid-2">
      <div class="card">
        <h3>Named Entities</h3>
        {% if out.pos_ner.entities %}
          {% set grouped = {} %}
          {% for text,label in out.pos_ner.entities %}
            {% set _ = grouped.setdefault(label, []).append(text) %}
          {% endfor %}
          {% for label, items in grouped.items() %}
            <div style="margin-bottom:8px;">
              <div class="small muted">{{ label }} ({{ items|length }})</div>
              {% for it in (items|unique|list)[:40] %}<div class="chip">{{ it }}</div>{% endfor %}
            </div>
          {% endfor %}
        {% else %}
          <p class="muted">No entities detected.</p>
        {% endif %}
      </div>
      <div class="card">
        <h3>POS (sample)</h3>
        {% if out.pos_ner.pos %}
        <table>
          <thead><tr><th>Token</th><th>Lemma</th><th>POS</th><th>Tag</th></tr></thead>
          <tbody>
            {% for tok, lemma, pos, tag in out.pos_ner.pos[:120] %}
              <tr><td>{{ tok }}</td><td>{{ lemma }}</td><td>{{ pos }}</td><td>{{ tag }}</td></tr>
            {% endfor %}
          </tbody>
        </table>
        <div class="small muted">Showing first {{ [out.pos_ner.pos|length, 120]|min }} tokens.</div>
        {% else %}<p class="muted">No tokens.</p>{% endif %}
      </div>
    </div>

    <div class="grid-3">
      <div class="card">
        <h3>Vectorization</h3>
        <div class="small muted">Vocabulary sizes</div>
        <div class="number">BoW: {{ out.vectorization.bow_vocab_size }} · TF‑IDF: {{ out.vectorization.tfidf_vocab_size }}</div>
      </div>
      {% if out.topics %}
      <div class="card">
        <h3>Topics</h3>
        {% for idx, topic in enumerate(out.topics.topics) %}
          <div class="small muted">Topic {{ idx+1 }}</div>
          {% for w in topic %}<div class="chip">{{ w }}</div>{% endfor %}
        {% endfor %}
      </div>
      {% elif out.topics_error %}
      <div class="card">
        <h3>Topics</h3>
        <p class="muted small">Disabled or error: {{ out.topics_error }}</p>
      </div>
      {% endif %}
      <div class="card">
        <h3>Debug</h3>
        <div class="small muted">Normalized text preview</div>
        <div class="small" style="max-height:120px; overflow:auto; white-space: pre-wrap;">{{ out.preprocess.text_normalized[:1500] }}</div>
      </div>
    </div>
    {% endif %}
  </main>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    text = ""
    topics = False
    analyzed = False
    out = {}
    if request.method == "POST":
        text = request.form.get("text", "") or ""
        topics = bool(request.form.get("topics"))
        out = run_pipeline(text, do_topics=topics)
        analyzed = True
    return render_template_string(TEMPLATE, text=text, topics=topics, analyzed=analyzed, out=out, enumerate=enumerate)

if __name__ == "__main__":
    app.run(debug=True)
