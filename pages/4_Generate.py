"""Page 4 — Generate and download outputs."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import (
    init_state, reset_state, get_job, set_job,
    has_entities, has_stages,
    get_tracking_matrix, compute_progress, get_pendency_list,
    save_tracker, save_workflow_definition, register_outputs,
)
from shared import generate_id

st.set_page_config(page_title="Generate — Workflow Builder", page_icon="📥", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🔄 Workflow Builder")
    st.caption("APP-009 · OSEPA PMU Tool Suite")
    st.markdown("---")
    job = get_job()
    total = len(job.entities) * len(job.stages)
    done  = sum(1 for e in job.tracking if e.status == "Completed")
    pct   = round(done / total * 100, 1) if total > 0 else 0
    st.metric("Overall Progress", f"{pct}%", f"{done}/{total} completed")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📥 Generate Outputs")
st.caption("Step 4 of 4 — Review progress and download deliverables")
st.markdown("---")

if not has_entities():
    st.warning("Please add entities first.")
    st.stop()
if not has_stages():
    st.warning("Please define stages first.")
    st.stop()

job = get_job()
project_code = job.project_code or "PMU"
artifact_id  = job.artifact_id or generate_id(project_code, "WFL")
job.artifact_id = artifact_id
set_job(job)

# ── Progress summary ──────────────────────────────────────────────────────────
st.markdown("### Stage Progress")
progress_df = compute_progress(job)
if not progress_df.empty:
    st.dataframe(progress_df, use_container_width=True, hide_index=True)

# ── Pendency report ───────────────────────────────────────────────────────────
st.markdown("### Pendency Report")
pendency_df = get_pendency_list(job)
if pendency_df.empty:
    st.success("All entities are on track — no pending items.")
else:
    st.warning(f"**{len(pendency_df)}** pending/overdue items across all stages.")
    st.dataframe(pendency_df, use_container_width=True, hide_index=True)

st.markdown("---")

# ── Metrics ───────────────────────────────────────────────────────────────────
total_cells = len(job.entities) * len(job.stages)
completed   = sum(1 for e in job.tracking if e.status == "Completed")
overdue     = sum(1 for e in job.tracking if e.status == "Overdue")
n_pending   = len(pendency_df) if not pendency_df.empty else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Entities",    len(job.entities))
m2.metric("Stages",      len(job.stages))
m3.metric("Completed",   completed)
m4.metric("Pending / Overdue", n_pending)

st.markdown("---")

# ── Download ──────────────────────────────────────────────────────────────────
b1, b2 = st.columns(2)

with b1:
    if st.button("📊 Generate tracker.xlsx", use_container_width=True, type="primary"):
        with st.spinner("Building workbook…"):
            path, buf = save_tracker(job, artifact_id)
        st.download_button("⬇ Download tracker.xlsx", buf,
            file_name=os.path.basename(str(path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)

with b2:
    if st.button("📄 Generate workflow_definition.json", use_container_width=True, type="primary"):
        with st.spinner("Saving workflow definition…"):
            path, buf = save_workflow_definition(job, artifact_id)
        st.download_button("⬇ Download workflow_definition.json", buf,
            file_name=os.path.basename(str(path)),
            mime="application/json",
            use_container_width=True)

st.markdown("---")
if st.button("📦 Generate All Outputs", use_container_width=True):
    with st.spinner("Generating outputs…"):
        trk_path, trk_buf = save_tracker(job, artifact_id)
        jso_path, jso_buf = save_workflow_definition(job, artifact_id)
        register_outputs(artifact_id, project_code, trk_path, jso_path)
    st.success(f"All outputs generated! Artifact ID: **{artifact_id}**")
    st.info(f"Saved to `PMU_Tools/outputs/APP-009_Workflow_Builder/`  |  Registry updated.")
    d1, d2 = st.columns(2)
    with d1:
        st.download_button("⬇ tracker.xlsx", trk_buf,
            file_name=os.path.basename(str(trk_path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True, type="primary")
    with d2:
        st.download_button("⬇ workflow_definition.json", jso_buf,
            file_name=os.path.basename(str(jso_path)),
            mime="application/json",
            use_container_width=True, type="primary")
