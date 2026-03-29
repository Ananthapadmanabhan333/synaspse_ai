from typing import TypedDict, Annotated, List, Dict, Any, Sequence
from langgraph.graph import StateGraph, END
from agents.intelligence import IntelligenceAgent
from agents.anomaly import AnomalyAgent
from agents.decision import DecisionAgent
from agents.action import ActionAgent
from agents.self_healing import SelfHealingAgent
from agents.audit import AuditAgent
from data.models import WorkflowState, AuditLog
from data.database import fetch_all
import redis
import json
import uuid

# Define State for LangGraph
class EngineState(TypedDict):
    status: str
    run_id: str
    data: Dict[str, Any]
    anomalies: List[Dict[str, Any]]
    decisions: List[Dict[str, Any]]
    actions: List[Dict[str, Any]]
    financial_impact: float
    revenue_recovered: float
    audit_trail: List[Dict[str, Any]]
    healed: List[Dict[str, Any]]

class Orchestrator:
    def __init__(self, api_key: str):
        self.intelligence = IntelligenceAgent()
        self.anomaly = AnomalyAgent()
        self.decision = DecisionAgent(api_key)
        self.action = ActionAgent()
        self.healing = SelfHealingAgent()
        self.audit = AuditAgent()
        
        # Optionally, push state updates to redis for live dashboard
        try:
            self.redis = redis.Redis(host='localhost', port=6379, db=0)
        except Exception:
            self.redis = None

        self.graph = self._build_graph()

    def _publish_update(self, state: EngineState, step_name: str, details: str):
        if self.redis:
            try:
                msg = {"run_id": state.get("run_id"), "step": step_name, "details": details, "status": state.get("status")}
                self.redis.publish("synapse_live", json.dumps(msg))
            except Exception:
                pass

    def _ingestion_node(self, state: EngineState) -> EngineState:
        self.audit.log("INGESTION", "Starting data ingestion from enterprise systems.")
        state["data"] = self.intelligence.ingest_data()
        self.audit.log("INGESTION", f"Data normalized: {len(state['data'].get('vendors',[]))} vendors, {len(state['data'].get('expenses',[]))} expenses.")
        self._publish_update(state, "INGESTION", "Data ingestion complete.")
        return state

    def _anomaly_node(self, state: EngineState) -> EngineState:
        self.audit.log("ANOMALY_DETECTION", "Running ML models to detect cost leakage and inefficiencies.")
        state["anomalies"] = self.anomaly.detect_anomalies(state["data"])
        if state["anomalies"]:
            for a in state["anomalies"]:
                self.audit.log("ANOMALY_DETECTED", a['description'], impact=a['severity'])
            self._publish_update(state, "ANOMALY", f"Detected {len(state['anomalies'])} critical issues.")
        else:
            self.audit.log("ANOMALY_DETECTION", "No anomalies found. Operations normal.")
            self._publish_update(state, "ANOMALY", "No issues detected.")
        return state

    def _decision_node(self, state: EngineState) -> EngineState:
        if not state["anomalies"]:
            return state
        self.audit.log("DECISION_MODE", "Analyzing anomalies using GPT-4 Engine.")
        self._publish_update(state, "DECISION", "AI drafting response plans.")
        state["decisions"] = self.decision.decide_actions(state["anomalies"])
        for d in state["decisions"]:
             self._publish_update(state, "DECISION", f"Decision: {d.get('action_type')} on {d.get('target')}")
        return state

    def _action_node(self, state: EngineState) -> EngineState:
        if not state["decisions"]:
            return state
        self.audit.log("EXECUTION", "Initiating corrective actions automatically.")
        self._publish_update(state, "ACTION", "Executing corrective actions safely.")
        result = self.action.execute(state["decisions"], self.audit)
        state["actions"] = result.get("actions", [])
        state["financial_impact"] = result.get("total_impact", 0)
        
        # Calculate revenue recovered from specific decisions
        rec = sum(float(d.get('financial_impact', 0)) for d in state["decisions"] if "Recovery" in d.get('action_type', ''))
        state["revenue_recovered"] = rec
        self._publish_update(state, "ACTION", f"Impact: ₹{state['financial_impact']:,.2f} saved.")
        return state

    def _healing_node(self, state: EngineState) -> EngineState:
        self.audit.log("SELF_HEAL", "Running subsystem failure checks.")
        healed = self.healing.detect_and_heal(self.audit)
        state["healed"] = healed or []
        if healed:
             self._publish_update(state, "HEALING", f"Healed {len(healed)} failing systems.")
        return state

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(EngineState)
        
        # Add Nodes
        workflow.add_node("ingestion", self._ingestion_node)
        workflow.add_node("anomaly", self._anomaly_node)
        workflow.add_node("decision", self._decision_node)
        workflow.add_node("action", self._action_node)
        workflow.add_node("healing", self._healing_node)
        
        # Add Edges
        workflow.set_entry_point("ingestion")
        workflow.add_edge("ingestion", "anomaly")
        
        # Conditional Edge after Anomaly detection
        def route_anomaly(state: EngineState):
            if not state.get("anomalies"):
                return "healing"
            return "decision"
            
        workflow.add_conditional_edges("anomaly", route_anomaly, {"decision": "decision", "healing": "healing"})
        workflow.add_edge("decision", "action")
        workflow.add_edge("action", "healing")
        workflow.add_edge("healing", END)
        
        return workflow.compile()

    def run_full_cycle(self) -> WorkflowState:
        run_id = str(uuid.uuid4())
        initial_state: EngineState = {
            "status": "STARTED",
            "run_id": run_id,
            "data": {},
            "anomalies": [],
            "decisions": [],
            "actions": [],
            "financial_impact": 0.0,
            "revenue_recovered": 0.0,
            "audit_trail": [],
            "healed": []
        }
        
        final_state = self.graph.invoke(initial_state)
        
        result = WorkflowState(status="COMPLETED")
        result.issues_detected = final_state.get("anomalies", [])
        result.decisions_made = final_state.get("decisions", [])
        result.actions_taken = final_state.get("actions", [])
        result.financial_impact = final_state.get("financial_impact", 0.0)
        result.revenue_recovered = final_state.get("revenue_recovered", 0.0)
        
        healed_count = len(final_state.get("healed", []))
        if healed_count > 0:
            result.efficiency_improvement = f"Healed {healed_count} system components."
            result.actions_taken.extend(final_state.get("healed", []))
            
        logs = fetch_all("audit_logs")
        for idx, ts, step, details, impact, reason in logs:
            result.audit_trail.append(AuditLog(id=idx, timestamp=ts, step=step, details=details, impact=impact, reason=reason))
            
        self._publish_update(final_state, "COMPLETED", "Workflow complete.")
        return result

    def simulate_failure(self):
        from data.database import SessionLocal, VendorModel, ExpenseModel
        db = SessionLocal()
        
        # Corrupt DB purposefully
        vendor = db.query(VendorModel).filter(VendorModel.is_active == True).first()
        if vendor:
            vendor.delivery_time = 15
        
        expense = db.query(ExpenseModel).filter(ExpenseModel.category == 'Cloud Infrastructure').first()
        if expense:
            expense.amount = 250000.0 # Huge overflow
            
        db.commit()
        db.close()

        self.audit.log("SIMULATION", "Forced massive system failure triggers injected.", reason="Disaster recovery test.")
        
        try:
            if self.redis:
                msg = {"run_id": "sim", "step": "SIMULATION", "details": "Critical subsystem failure injected. Run engine to initiate Self-Healing.", "status": "WARN"}
                self.redis.publish("synapse_live", json.dumps(msg))
        except:
            pass
            
        return {"status": "Failure Simulated. Self-healing agent will detect and resolve this on next cycle."}
