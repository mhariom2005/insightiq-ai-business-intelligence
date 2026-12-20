from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from insightiq.analytics.quality import profile_dataframe

@dataclass
class WorkflowTrace:
    run_id: str
    started_at: str
    steps: list[dict] = field(default_factory=list)
    status: str = "running"

class InsightWorkflow:
    """Small deterministic workflow foundation; LangGraph can be introduced when
    branching, persistence, and human-in-the-loop checkpoints are required.
    """
    def run_profile(self, run_id: str, dataframe):
        trace = WorkflowTrace(run_id=run_id, started_at=datetime.now(timezone.utc).isoformat())
        try:
            trace.steps.append({"name": "profile_dataset", "status": "started"})
            profile = profile_dataframe(dataframe)
            trace.steps[-1]["status"] = "completed"
            trace.status = "completed"
            return {"run_id": run_id, "status": trace.status, "profile": profile,
                    "trace": trace.steps, "started_at": trace.started_at}
        except Exception as exc:
            trace.steps.append({"name": "workflow", "status": "failed", "error": str(exc)})
            trace.status = "failed"
            raise
