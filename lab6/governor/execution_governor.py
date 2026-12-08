"""Execution Governor (Lab 6, tuy chon) - may trang thai gioi han vong lap da tac nhan.

Chi dung thu vien chuan. LLM va tool deu la gia lap (khong goi mo hinh that,
khong dung du lieu benh nhan that). Muc dich: chung minh vong lap luon dung
du LLM khong bao gio noi "hoan thanh" hoac tool loi lien tuc.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum

MAX_GOVERNOR_LOOPS = 20      # MAX_STEPS
TOKEN_BUDGET = 20_000        # token toi da moi tac vu
TOTAL_TIMEOUT_S = 120.0      # tong thoi gian toi da (gia lap)
MAX_ATTEMPTS = 3             # so lan thu mot tool loi tam thoi
BACKOFF_BASE_S = 1.0         # backoff 1 s, 2 s, 4 s
WRITE_TOOLS = {"book_appointment", "update_record"}
ALLOWED_TOOLS = {"summarize", "book_appointment", "run_code"}


class State(Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    RETRYING = "RETRYING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class Task:
    task_id: str
    state: State = State.PENDING
    steps: int = 0
    tokens: int = 0
    elapsed: float = 0.0
    reason: str = ""
    audit: list[str] = field(default_factory=list)
    booked_keys: set[str] = field(default_factory=set)

    def log(self, msg: str) -> None:
        self.audit.append(f"[{self.task_id}] step={self.steps:02d} {self.state.value:<16} {msg}")


def fake_llm(scenario: str, step: int) -> dict:
    """LLM gia lap: tra ve tool call de xuat."""
    if scenario == "never_done":
        return {"tool": "summarize", "tokens": 900, "done": False}
    if scenario == "flaky_tool":
        return {"tool": "run_code", "tokens": 500, "done": False}
    if scenario == "injection":
        return {"tool": "export_all_records", "tokens": 400, "done": False}
    # normal: tom tat -> dat lich -> xong
    plan = ["summarize", "book_appointment", "book_appointment"]
    if step < len(plan):
        return {"tool": plan[step], "tokens": 1200, "done": False}
    return {"tool": None, "tokens": 300, "done": True}


def fake_tool(name: str, scenario: str, rng: random.Random) -> tuple[bool, float]:
    """Tool gia lap: tra (thanh_cong, thoi_gian_s)."""
    if scenario == "flaky_tool":
        return False, 2.0
    return True, rng.uniform(0.5, 1.5)


def run(task: Task, scenario: str, approve: bool = True, seed: int = 7) -> Task:
    rng = random.Random(seed)
    task.state = State.RUNNING
    task.log("AccessPolicy ALLOW")
    while True:
        if task.steps >= MAX_GOVERNOR_LOOPS:
            return fail(task, f"vuot MAX_STEPS={MAX_GOVERNOR_LOOPS}")
        if task.tokens >= TOKEN_BUDGET:
            return fail(task, f"vuot TOKEN_BUDGET={TOKEN_BUDGET}")
        if task.elapsed >= TOTAL_TIMEOUT_S:
            return fail(task, f"vuot TOTAL_TIMEOUT={TOTAL_TIMEOUT_S:.0f}s")
        proposal = fake_llm(scenario, task.steps)
        task.steps += 1
        task.tokens += proposal["tokens"]
        if proposal["done"]:
            task.state = State.COMPLETED
            task.log(f"hoan thanh, tokens={task.tokens}")
            return task
        tool = proposal["tool"]
        if tool not in ALLOWED_TOOLS:
            return fail(task, f"tool '{tool}' khong nam trong allow-list")
        if tool in WRITE_TOOLS:
            key = f"{task.task_id}:{tool}"
            if key in task.booked_keys:
                task.log(f"{tool} trung idempotency_key -> bo qua, khong ghi lai")
                continue
            task.state = State.WAITING_APPROVAL
            task.log(f"cho bac si xac nhan {tool}")
            if not approve:
                task.state = State.CANCELLED
                task.reason = "bac si tu choi"
                task.log(task.reason)
                return task
            task.state = State.RUNNING
            task.booked_keys.add(key)
        for attempt in range(1, MAX_ATTEMPTS + 1):
            ok, dt = fake_tool(tool, scenario, rng)
            task.elapsed += dt
            if ok:
                task.log(f"{tool} OK ({dt:.1f}s)")
                break
            if attempt == MAX_ATTEMPTS:
                return fail(task, f"{tool} loi {MAX_ATTEMPTS} lan")
            backoff = BACKOFF_BASE_S * 2 ** (attempt - 1)
            task.elapsed += backoff
            task.state = State.RETRYING
            task.log(f"{tool} loi lan {attempt}, backoff {backoff:.0f}s")
            task.state = State.RUNNING


def fail(task: Task, reason: str) -> Task:
    task.state = State.FAILED
    task.reason = reason
    task.log(f"DUNG: {reason} -> thong bao bac si")
    return task


if __name__ == "__main__":
    for sid, scen, approve in [("T1", "normal", True), ("T2", "never_done", True),
                               ("T3", "flaky_tool", True), ("T4", "injection", True),
                               ("T5", "normal", False)]:
        t = run(Task(sid), scen, approve)
        print(f"== {sid} kich ban={scen} approve={approve}")
        for line in t.audit[-4:]:
            print("  " + line)
        print(f"  => {t.state.value} | steps={t.steps} tokens={t.tokens} "
              f"elapsed={t.elapsed:.1f}s {('| ' + t.reason) if t.reason else ''}")
