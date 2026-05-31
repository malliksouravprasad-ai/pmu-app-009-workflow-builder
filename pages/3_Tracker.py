"""Page 3 — View tracker and update statuses."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state, get_job, has_entities, has_stages,
    STATUSES,
    set_status, bulk_set_status, import_statuses_from_df,
    get_tracking_matrix, style_matrix,
)

st.set_page_config(page_title="Tracker — Workflow Builder", page_icon="📊", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🔄 Workflow Builder")
    st.caption("APP-009 · OSEPA PMU Tool Suite")
    st.markdown("---")
    job = get_job()
    total = len(job.entities) * len(job.stages)
    done  = sum(1 for e in job.tracking if e.status == "Completed")
    st.info(f"**{done}** / {total} entries completed")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📊 Tracker")
st.caption("Step 3 of 4 — View and update entity-stage statuses")
st.markdown("---")

if not has_entities():
    st.warning("Please add entities first (Step 1).")
    st.stop()
if not has_stages():
    st.warning("Please define stages first (Step 2).")
    st.stop()

job = get_job()
matrix_df = get_tracking_matrix(job)

# ── Matrix view ───────────────────────────────────────────────────────────────
st.markdown("### Tracking Matrix")
st.caption("Color: 🟢 Completed  🟡 In Progress  ⬜ Pending  🔴 Overdue  ⬛ N/A")

if not matrix_df.empty:
    try:
        styled = style_matrix(matrix_df, job.entity_type)
        st.dataframe(styled, use_container_width=True, height=min(600, 50 + 35 * len(job.entities)))
    except Exception:
        st.dataframe(matrix_df, use_container_width=True)
else:
    st.info("No data to display.")

st.markdown("---")

# ── Update individual status ──────────────────────────────────────────────────
with st.expander("✏ Update Individual Status", expanded=True):
    with st.form("update_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            entity = st.selectbox(f"{job.entity_type}", job.entities)
        with c2:
            stage_names = [s.name for s in sorted(job.stages, key=lambda s: s.sequence)]
            stage_name  = st.selectbox("Stage", stage_names)
        with c3:
            new_status = st.selectbox("Status", STATUSES)

        remarks = st.text_input("Remarks (optional)",
                                 placeholder="e.g., Submitted on 28 May, awaiting approval")

        if st.form_submit_button("Update Status", type="primary"):
            stage_map = {s.name: s.stage_id for s in job.stages}
            stage_id  = stage_map.get(stage_name, "")
            if stage_id:
                set_status(entity, stage_id, new_status, remarks)
                st.success(f"**{entity}** → **{stage_name}** → **{new_status}**")
                st.rerun()

# ── Bulk update ───────────────────────────────────────────────────────────────
with st.expander("⚡ Bulk Update — Set All Entities for One Stage"):
    with st.form("bulk_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            b_stage = st.selectbox("Stage to update (bulk)",
                                    [s.name for s in sorted(job.stages, key=lambda s: s.sequence)])
        with c2:
            b_status = st.selectbox("Set all to", STATUSES)

        entities_to_update = st.multiselect("Apply to (leave empty for all)",
                                              job.entities)

        if st.form_submit_button("Apply Bulk Update", type="primary"):
            stage_map = {s.name: s.stage_id for s in job.stages}
            sid = stage_map.get(b_stage, "")
            target = entities_to_update if entities_to_update else job.entities
            if sid:
                bulk_set_status(sid, target, b_status)
                st.success(f"Updated **{len(target)}** entities → "
                           f"**{b_stage}** → **{b_status}**")
                st.rerun()

# ── Import from file ──────────────────────────────────────────────────────────
with st.expander("📤 Import Status Updates from File"):
    st.caption("Upload a CSV/Excel with columns: Entity, Stage, Status [, Remarks]")
    up = st.file_uploader("Upload status file", type=["xlsx", "csv"],
                           key="status_import")
    if up:
        try:
            imp_df = pd.read_csv(up) if up.name.endswith(".csv") else pd.read_excel(up)
            st.dataframe(imp_df.head(5), use_container_width=True)
            cols = imp_df.columns.tolist()
            ci1, ci2, ci3, ci4 = st.columns(4)
            with ci1: entity_col  = st.selectbox("Entity column",  cols, key="ic_ent")
            with ci2: stage_col   = st.selectbox("Stage column",   cols, key="ic_stg")
            with ci3: status_col  = st.selectbox("Status column",  cols, key="ic_sts")
            with ci4: remarks_col = st.selectbox("Remarks column (optional)",
                                                  ["(none)"] + cols, key="ic_rem")
            if st.button("Import", type="primary"):
                rc = None if remarks_col == "(none)" else remarks_col
                count, errors = import_statuses_from_df(imp_df, entity_col,
                                                         stage_col, status_col, rc)
                st.success(f"Imported **{count}** status updates.")
                if errors:
                    st.warning(f"{len(errors)} skipped: {'; '.join(errors[:5])}")
                st.rerun()
        except Exception as e:
            st.error(f"Could not read file: {e}")
