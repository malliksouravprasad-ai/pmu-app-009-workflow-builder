"""Page 2 — Define workflow stages."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import (
    init_state, reset_state, get_job, has_entities,
    StageDef, add_stage, remove_stage, move_stage,
)

st.set_page_config(page_title="Stages — Workflow Builder", page_icon="📋", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🔄 Workflow Builder")
    st.caption("APP-009 · OSEPA PMU Tool Suite")
    st.markdown("---")
    job = get_job()
    st.info(f"**{len(job.stages)}** stage(s) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📋 Workflow Stages")
st.caption("Step 2 of 4 — Define the stages of your workflow in sequence")
st.markdown("---")

job = get_job()

# ── Existing stages ───────────────────────────────────────────────────────────
if job.stages:
    st.markdown("### Defined Stages (in sequence)")
    for idx, stage in enumerate(sorted(job.stages, key=lambda s: s.sequence)):
        with st.expander(f"**{idx + 1}. {stage.name}**"
                         + (f"  ·  Due: {stage.due_date}" if stage.due_date else ""),
                         expanded=False):
            c1, c2, c3, c4 = st.columns([4, 1, 1, 1])
            with c1:
                st.write(stage.description or "(no description)")
            with c2:
                if idx > 0 and st.button("↑ Up", key=f"up_{stage.stage_id}"):
                    move_stage(stage.stage_id, -1); st.rerun()
            with c3:
                if idx < len(job.stages) - 1 and \
                        st.button("↓ Down", key=f"dn_{stage.stage_id}"):
                    move_stage(stage.stage_id, 1); st.rerun()
            with c4:
                if st.button("Remove", key=f"rm_{stage.stage_id}"):
                    remove_stage(stage.stage_id); st.rerun()
    st.markdown("---")

# ── Add new stage ─────────────────────────────────────────────────────────────
st.markdown("### Add New Stage")

with st.form("add_stage_form", clear_on_submit=True):
    c1, c2, c3 = st.columns([3, 2, 2])
    with c1:
        name = st.text_input("Stage Name *",
                              placeholder="e.g., Data Submission, Verification, Approval")
    with c2:
        due_date = st.date_input("Due Date (optional)", value=None)
    with c3:
        st.write("")

    description = st.text_input("Description (optional)",
                                 placeholder="Brief description of what this stage requires")

    submitted = st.form_submit_button("Add Stage", type="primary")
    if submitted:
        if not name.strip():
            st.error("Stage name is required.")
        else:
            next_seq = max((s.sequence for s in job.stages), default=0) + 1
            sdef = StageDef(
                name=name.strip(),
                sequence=next_seq,
                description=description.strip(),
                due_date=str(due_date) if due_date else "",
            )
            add_stage(sdef)
            st.success(f"Stage **{name.strip()}** added (sequence {next_seq}).")
            st.rerun()

st.markdown("---")

# ── Quick templates ───────────────────────────────────────────────────────────
st.markdown("### Quick Templates")
st.caption("Add a pre-built set of stages for common workflows")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📋 Data Collection Workflow", use_container_width=True):
        templates = ["Data Submission", "Data Verification", "Data Approval", "Upload to System"]
        base = max((s.sequence for s in job.stages), default=0)
        for i, name in enumerate(templates, start=base + 1):
            add_stage(StageDef(name=name, sequence=i))
        st.success(f"Added {len(templates)} stages."); st.rerun()

with col2:
    if st.button("✅ ATR / Compliance Workflow", use_container_width=True):
        templates = ["Awareness", "Action Taken", "Evidence Submitted", "Verified", "Closed"]
        base = max((s.sequence for s in job.stages), default=0)
        for i, name in enumerate(templates, start=base + 1):
            add_stage(StageDef(name=name, sequence=i))
        st.success(f"Added {len(templates)} stages."); st.rerun()

with col3:
    if st.button("📝 Report Submission Workflow", use_container_width=True):
        templates = ["Draft Prepared", "Review", "Approved", "Submitted", "Acknowledged"]
        base = max((s.sequence for s in job.stages), default=0)
        for i, name in enumerate(templates, start=base + 1):
            add_stage(StageDef(name=name, sequence=i))
        st.success(f"Added {len(templates)} stages."); st.rerun()
