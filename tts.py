import json
import re
import streamlit.components.v1 as components


def _clean(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"[#*_`>|]", "", text)
    return re.sub(r"\s+", " ", text).strip()[:6000]


def listen_button(text: str, key: str, lang: str = "en-IN"):
    """Shows Listen / Stop buttons that read `text` aloud in the browser."""
    uid = re.sub(r"\W", "", key)
    payload = json.dumps(_clean(text))
    components.html(
        f"""
        <button id="play{uid}" style="padding:6px 14px;border-radius:8px;border:1px solid #888;
          background:#262730;color:#fff;cursor:pointer;">🔊 Listen</button>
        <button id="stop{uid}" style="padding:6px 14px;border-radius:8px;border:1px solid #888;
          background:#262730;color:#fff;cursor:pointer;">⏹ Stop</button>
        <script>
          const text = {payload};
          const synth = window.speechSynthesis;
          document.getElementById("play{uid}").onclick = () => {{
            synth.cancel();
            const parts = text.match(/[^.!?]+[.!?]*/g) || [text];
            parts.forEach(p => {{
              const u = new SpeechSynthesisUtterance(p.trim());
              u.lang = "{lang}";
              u.rate = 1;
              synth.speak(u);
            }});
          }};
          document.getElementById("stop{uid}").onclick = () => synth.cancel();
        </script>
        """,
        height=50,
    )