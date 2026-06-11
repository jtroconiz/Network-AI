import streamlit as st

from components.branding import render_sidebar_branding
from components.styles import apply_professional_styles

apply_professional_styles()

st.markdown(
    """
<div class="jtd-hero-block">
  <div class="jtd-eyebrow">JTD Network AI</div>
  <div class="jtd-hero-title">Next-Generation Network Engineering Support</div>
  <div class="jtd-hero-subtitle">
    AI-assisted operations for design, troubleshooting, and automation — built for real network teams.
  </div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="jtd-section" style="margin-top:1rem;">What you can do here</div>', unsafe_allow_html=True)
st.markdown(
    """
<div class="jtd-card">
  <ul class="jtd-page-list">
    <li><strong>Network Status</strong> — Quick health view: how many devices you have and whether routing (BGP, OSPF, MPLS) looks OK.</li>
    <li><strong>Network Tools</strong> — Everyday helpers: show commands, build configs, compare changes, review security, and ask AI about your data.</li>
    <li><strong>Chat</strong> — Ask networking questions in plain language, or use the agent to query the lab devices.</li>
    <li><strong>Topology D2</strong> — Draw a clear network map from your inventory (enterprise demo or cEOS lab).</li>
    <li><strong>Solution Diagram</strong> — See how this app fits together: services, data flow, and ports.</li>
  </ul>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="jtd-notice">
  <span class="jtd-badge">First version · In progress</span>
  <p>
    This is an early first version — think of it as the skateboard, not the bus yet.
    The idea is to ship something minimal and genuinely useful, then grow it step by
    step toward the full vision. Some pieces are still missing and it's actively under
    construction. Any feedback, ideas, or improvement proposals are very welcome and
    much appreciated — reach out via
    <a href="https://jtd.com.ar" target="_blank">jtd.com.ar</a> or
    <a href="https://www.linkedin.com/in/jtroconiz/" target="_blank">LinkedIn</a>.
  </p>
</div>
""",
    unsafe_allow_html=True,
)

render_sidebar_branding()
