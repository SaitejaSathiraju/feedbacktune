from langgraph.graph import StateGraph, END
from typing import TypedDict, List

class TuningState(TypedDict):
    current_prompt: str
    feedback_history: List[dict]
    proposed_prompt: str

class PromptTuner:
    def __init__(self):
        self.workflow = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(TuningState)

        workflow.add_node("analyze_feedback", self.analyze_feedback)
        workflow.add_node("generate_candidate", self.generate_candidate)

        workflow.set_entry_point("analyze_feedback")
        workflow.add_edge("analyze_feedback", "generate_candidate")
        workflow.add_edge("generate_candidate", END)

        return workflow.compile()

    def analyze_feedback(self, state: TuningState):
        """
        Analyzes feedback history to identify the core disappointment.
        GROUNDBREAKING: Automatically extracts semantic 'Alignment Gaps'.
        """
        history = state.get("feedback_history", [])
        if not history:
            return {"current_prompt": state["current_prompt"]}
            
        negative_feedback = [f["comments"] for f in history if f.get("score", 1.0) < 0.5 and f.get("comments")]
        
        # Simple extraction for now, usually would call an LLM to summarize gaps
        gaps = " | ".join(negative_feedback[-3:]) if negative_feedback else "None"
        
        print(f"[GQICS Engine] Detected Alignment Gaps: {gaps}")
        return {"current_prompt": state["current_prompt"], "feedback_history": history}

    def generate_candidate(self, state: TuningState):
        """
        Proposes a new 'System Persona' based on the gap analysis.
        """
        current = state["current_prompt"]
        # In a full impl, this node would call an LLM to rewrite the prompt
        proposed = current + "\n[AUTO-ALIGNED]: Ensure tone matches user expectations based on recent feedback."
        
        return {"proposed_prompt": proposed}
