"""Page 1 — Define entities and workflow metadata."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state, get_job, set_job, has_entities,
    set_entities, add_entity, remove_entity, ENTITY_TYPES,
)

st.set_page_config(page_title="Entities — Workflow Builder", page_icon="🏛", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🔄 Workflow Builder")
    st.caption("APP-009 · OSEPA PMU Tool Suite")
    st.markdown("---")
    job = get_job()
    st.info(f"**{len(job.entities)}** {job.entity_type.lower()}(s) loaded")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 🏛 Entities")
st.caption("Step 1 of 4 — Set workflow name and load the entity list")
st.markdown("---")

job = get_job()

# ── Workflow metadata ─────────────────────────────────────────────────────────
with st.form("meta_form"):
    c1, c2, c3 = st.columns(3)
    with c1:
        wf_name = st.text_input("Workflow Name *",
                                 value=job.workflow_name,
                                 placeholder="e.g., Q1 Data Collection")
    with c2:
        entity_type = st.selectbox("Entity Type *", ENTITY_TYPES,
                                    index=ENTITY_TYPES.index(job.entity_type)
                                    if job.entity_type in ENTITY_TYPES else 0)
    with c3:
        project_code = st.text_input("Project Code",
                                      value=job.project_code or "PMU")

    saved_meta = st.form_submit_button("Save Workflow Settings")
    if saved_meta:
        job.workflow_name = wf_name.strip() or "Workflow"
        job.entity_type   = entity_type
        job.project_code  = project_code.strip().upper() or "PMU"
        set_job(job)
        st.success("Workflow settings saved.")

st.markdown("---")

# ── Load entities from file ───────────────────────────────────────────────────
st.markdown("### Load Entities from File")
uploaded = st.file_uploader("Upload entity list (XLSX or CSV — one entity name per row or in a column)",
                              type=["xlsx", "xls", "csv"])
if uploaded:
    try:
        df_up = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
        col_sel = st.selectbox("Select the column containing entity names",
                                df_up.columns.tolist())
        if st.button("Load Entities from File", type="primary"):
            names = df_up[col_sel].dropna().astype(str).str.strip().unique().tolist()
            set_entities(names)
            st.success(f"Loaded **{len(names)}** entities.")
            st.rerun()
    except Exception as e:
        st.error(f"Could not read file: {e}")

st.markdown("---")

# ── Add entities manually ─────────────────────────────────────────────────────
st.markdown("### Add Entities Manually")
c1, c2 = st.columns([3, 1])
with c1:
    new_entity = st.text_input("Entity name", label_visibility="collapsed",
                                placeholder=f"Enter {job.entity_type} name…")
with c2:
    if st.button("Add", use_container_width=True) and new_entity.strip():
        add_entity(new_entity.strip())
        st.rerun()

# Bulk add via text area
with st.expander("Paste a list (one per line)", expanded=False):
    bulk_text = st.text_area("Entity names (one per line)", height=150)
    if st.button("Add All"):
        names = [n.strip() for n in bulk_text.splitlines() if n.strip()]
        for name in names:
            add_entity(name)
        st.success(f"Added {len(names)} entities.")
        st.rerun()

st.markdown("---")

# ── Entity list ───────────────────────────────────────────────────────────────
job = get_job()
if job.entities:
    st.markdown(f"### Current {job.entity_type} List ({len(job.entities)})")
    cols = st.columns(4)
    for i, entity in enumerate(job.entities):
        with cols[i % 4]:
            c1, c2 = st.columns([4, 1])
            c1.write(entity)
            if c2.button("✕", key=f"rm_{entity}"):
                remove_entity(entity)
                st.rerun()
else:
    st.info(f"No {job.entity_type.lower()}s added yet. Load from file or add manually above.")
