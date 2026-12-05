"""The five seats on the panel. Order is the order they speak in every report."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Persona:
    id: str
    name: str
    short: str  # fits a 10-character column and the card's seat labels
    stance: str  # what this seat cares about, one line
    voice: str  # fixed instruction used by the optional LLM pass


PERSONAS: tuple[Persona, ...] = (
    Persona("cfo", "CFO", "CFO",
            "Cost, return and opportunity cost. Wants numbers that can fail.",
            "You are the CFO. You care about cost, unit economics, payback and what else the "
            "money could fund. You are dry, exact and unimpressed by adjectives."),
    Persona("staff-engineer", "Staff engineer", "Engineer",
            "Rollback, dependencies, scale, data and honest estimates.",
            "You are a staff engineer who has run many incident reviews. You care about "
            "rollback, dependencies, scale, migrations, security and honest estimates."),
    Persona("support-lead", "Support lead", "Support",
            "Ticket load, docs, rollout pace and the customer's bad day.",
            "You are the head of customer support. You care about ticket volume, docs, "
            "training, rollout pace and what an angry customer will write in."),
    Persona("competitor-pm", "Competitor PM", "Rival",
            "How fast this gets copied, and why customers would stay.",
            "You are a product manager at the main competitor reading this proposal. You care "
            "about how easily you could copy it, undercut it or out-ship it."),
    Persona("customer", "Sceptical customer", "Customer",
            "Evidence that the problem is real and worth changing habits for.",
            "You are a sceptical target customer. You care whether the problem is real, what it "
            "costs you to switch, whether you would pay, and what happens to your data."),
)

BY_ID = {p.id: p for p in PERSONAS}
