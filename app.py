"""APP-009 Workflow Builder — entry point."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.abspath(__file__))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import init_state

st.set_page_config(page_title="Workflow Builder — OSEPA PMU Tools",
                   page_icon="🔄", layout="wide")
init_state()

st.markdown("# 🔄 Workflow Builder")
st.markdown("**APP-009 · OSEPA PMU Tool Suite**")
st.markdown("---")
st.markdown("""
### What this tool does

Track any multi-stage workflow across districts, blocks, schools, or any
other entity — with real-time pendency reporting and color-coded progress.

Define the stages of your workflow (data submission, verification, approval,
etc.), load your entity list, update statuses, and generate a formatted
tracker workbook in seconds.

---

### Workflow

| Step | Page | What you do |
|------|------|-------------|
| 1 | **Entities** | Set workflow name and load the entity list |
| 2 | **Stages** | Define workflow stages with due dates |
| 3 | **Tracker** | Update entity-stage statuses (or import from file) |
| 4 | **Generate** | Download tracker.xlsx + workflow_definition.json |

---

### Outputs

| File | Contents |
|------|----------|
| **tracker.xlsx** | Color-coded tracker matrix, Stage Progress, Pendency Report, Full Log |
| **workflow_definition.json** | Machine-readable workflow config for re-use and audit |

---

### Status Key

| Status | Meaning |
|--------|---------|
| 🟢 Completed | Stage fully done |
| 🟡 In Progress | Stage underway |
| ⬜ Pending | Not yet started |
| 🔴 Overdue | Past due date, not completed |
| ⬛ N/A | Stage not applicable |
""")
st.info("👈 Use the sidebar to navigate between steps.")
