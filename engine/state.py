"""Session state management for APP-009 Workflow Builder."""
import datetime
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import streamlit as st

from .workflow_model import WorkflowJob, StageDef, TrackingEntry, STATUSES

_KEY = "workflow_state"


@dataclass
class _State:
    job: WorkflowJob = field(default_factory=WorkflowJob)


def init_state():
    if _KEY not in st.session_state:
        st.session_state[_KEY] = _State()


def reset_state():
    st.session_state[_KEY] = _State()


def _s() -> _State:
    return st.session_state[_KEY]


def get_job() -> WorkflowJob:       return _s().job
def set_job(j: WorkflowJob):        _s().job = j

def has_entities() -> bool:         return bool(_s().job.entities)
def has_stages() -> bool:           return bool(_s().job.stages)
def has_tracking() -> bool:         return bool(_s().job.tracking)


# ── Entity management ─────────────────────────────────────────────────────────

def set_entities(entities: List[str]):
    _s().job.entities = [e.strip() for e in entities if e.strip()]


def add_entity(name: str):
    name = name.strip()
    if name and name not in _s().job.entities:
        _s().job.entities.append(name)


def remove_entity(name: str):
    job = _s().job
    job.entities = [e for e in job.entities if e != name]
    job.tracking = [t for t in job.tracking if t.entity != name]


# ── Stage management ──────────────────────────────────────────────────────────

def add_stage(s: StageDef):
    _s().job.stages.append(s)


def remove_stage(stage_id: str):
    job = _s().job
    job.stages = [s for s in job.stages if s.stage_id != stage_id]
    job.tracking = [t for t in job.tracking if t.stage_id != stage_id]


def move_stage(stage_id: str, direction: int):
    stages = _s().job.stages
    idx = next((i for i, s in enumerate(stages) if s.stage_id == stage_id), None)
    if idx is None:
        return
    new_idx = idx + direction
    if 0 <= new_idx < len(stages):
        stages[idx], stages[new_idx] = stages[new_idx], stages[idx]
    # Re-assign sequence numbers
    for i, s in enumerate(stages, start=1):
        s.sequence = i


# ── Tracking management ───────────────────────────────────────────────────────

def set_status(entity: str, stage_id: str, status: str, remarks: str = ""):
    today = datetime.date.today().isoformat()
    for entry in _s().job.tracking:
        if entry.entity == entity and entry.stage_id == stage_id:
            entry.status = status
            entry.updated_on = today
            entry.remarks = remarks
            return
    _s().job.tracking.append(
        TrackingEntry(entity=entity, stage_id=stage_id,
                      status=status, updated_on=today, remarks=remarks))


def bulk_set_status(stage_id: str, entities: List[str], status: str):
    for entity in entities:
        set_status(entity, stage_id, status)


def import_statuses_from_df(df, entity_col: str, stage_col: str,
                             status_col: str, remarks_col: str = "") -> Tuple[int, List[str]]:
    import pandas as pd
    job = _s().job
    stage_map = {s.name.strip().lower(): s.stage_id for s in job.stages}
    entity_set = set(job.entities)
    errors, count = [], 0

    for _, row in df.iterrows():
        entity     = str(row.get(entity_col, "")).strip()
        stage_name = str(row.get(stage_col, "")).strip().lower()
        status     = str(row.get(status_col, "")).strip()
        remarks    = str(row.get(remarks_col, "")).strip() if remarks_col else ""

        if entity not in entity_set:
            errors.append(f"Unknown entity: {entity}")
            continue
        if stage_name not in stage_map:
            errors.append(f"Unknown stage: {stage_name}")
            continue
        if status not in STATUSES:
            errors.append(f"Unknown status '{status}' — must be one of {STATUSES}")
            continue

        set_status(entity, stage_map[stage_name], status, remarks)
        count += 1

    return count, errors
