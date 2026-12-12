"""Persistent bounded practice, with rehearsal and crash-safe session receipts."""
from copy import deepcopy
import hashlib
from .engine import Policy, event, remember_capabilities
from .store import Store,canonical


class Practice:
    def __init__(self, root):
        self.store=Store(root)

    @staticmethod
    def sync(state):
        p=state.setdefault("practice",dict(tick=0,lessons={},sessions={},feedback=[]))
        for key,row in state["experiences"].items():
            if row.get("verified") is True and row.get("split","development")=="development":
                p["lessons"].setdefault(key,dict(status="queued",failures=0,successes=0,
                    due=p["tick"],interval=1,exposures=0,last_correct=None,last_reason=None))
        return p

    def status(self):
        with self.store.writer():
            s=self.store.read();p=self.sync(s);self.store.write(s)
            return deepcopy(p)

    def observe(self, lesson, correct, note, source="operator"):
        if correct is not None and type(correct) is not bool or not note.strip() or not source.strip():
            raise ValueError("Feedback needs a correctness judgment or null, source and note")
        with self.store.writer():
            s=self.store.read();p=self.sync(s);row=p["lessons"][lesson]
            p["feedback"].append(dict(lesson=lesson,correct=correct,note=note,source=source,tick=p["tick"]))
            row["last_correct"]=correct
            if correct is not True:
                row.update(due=p["tick"],status="deferred" if row["failures"]>=3 else "needs_review" if correct is None else "queued",successes=0)
            event(s,"practice_feedback",lesson=lesson,correct=correct);self.store.write(s)
            return deepcopy(row)

    def revise(self, lesson, note):
        if not note.strip():raise ValueError("Describe the revised approach before retrying")
        with self.store.writer():
            s=self.store.read();p=self.sync(s);p["lessons"][lesson].update(failures=0,status="queued",due=p["tick"],last_reason=None)
            p["feedback"].append(dict(lesson=lesson,revision=note,tick=p["tick"]))
            event(s,"practice_revised",lesson=lesson);self.store.write(s)

    @staticmethod
    def select(s,p,steps,learning_rate,replay_limit):
        if type(steps) is not int or not 1<=steps<=128 or not 0<learning_rate<=.001 or not 0<=replay_limit<=32:
            raise ValueError("Session requires 1..128 steps, learning rate (0,.001] and 0..32 replay lessons")
        pending=[k for k,r in p["sessions"].items() if r["status"] in ("running","needs_review")]
        if pending:return dict(waiting=True,pending_sessions=pending)
        eligible=[k for k,r in p["lessons"].items() if r["status"] not in ("deferred","needs_review") and r["due"]<=p["tick"]]
        eligible.sort(key=lambda k:(p["lessons"][k]["last_correct"] is not False,k in s["accepted_experiences"],p["lessons"][k]["due"],k))
        if not eligible:return dict(waiting=True,next_due=min((r["due"] for r in p["lessons"].values() if r["status"] not in ("deferred","needs_review")),default=None))
        target=eligible[0];row=p["lessons"][target]
        if row["last_reason"]=="retention":learning_rate/=2
        elif row["failures"]:steps=min(128,steps+8*row["failures"])
        old=[k for k in s["accepted_experiences"] if k!=target and k in p["lessons"]]
        old.sort(key=lambda k:(p["lessons"][k]["last_correct"] is not False,p["lessons"][k]["due"],k))
        replay=old[:replay_limit]
        # Reserve at least one exposure per selected example even for tiny budgets.
        replay=replay[:max(0,steps-1)]
        accepted=target in s["accepted_experiences"]
        return dict(parent=s["active"],targets=[target],rehearsal=replay,
                    training=dict(steps=steps,learning_rate=learning_rate),
                    policy=dict(minimum_new_gains=0 if accepted else 1,maximum_old_losses=0,maximum_control_losses=0),
                    reason="Refresh accepted knowledge" if accepted else "Practice verified unfinished experience")

    def plan(self,steps=16,learning_rate=.00012,replay_limit=6):
        with self.store.writer():
            s=self.store.read();p=self.sync(s);result=self.select(s,p,steps,learning_rate,replay_limit);self.store.write(s)
            return result

    def run(self,lineage,session_id,steps=16,learning_rate=.00012,replay_limit=6):
        if not session_id.strip():raise ValueError("A session needs a stable ID")
        config=dict(steps=steps,learning_rate=learning_rate,replay_limit=replay_limit)
        with self.store.writer():
            s=self.store.read();p=self.sync(s)
            record=p["sessions"].get(session_id)
            if record:
                if record["config"]!=config:raise ValueError("Session ID was reused with different limits")
                if record["status"]=="completed":return deepcopy(record)
            else:
                plan=self.select(s,p,**config)
                if plan.get("waiting"):return plan
                request_id="practice-"+hashlib.sha256(session_id.encode()).hexdigest()[:24]
                record=dict(config=config,plan=plan,request_id=request_id,status="running")
                p["sessions"][session_id]=record;event(s,"practice_started",session=session_id);self.store.write(s)
        plan=record["plan"]
        candidate=lineage.cycle(record["request_id"],plan["targets"],Policy(**plan["policy"]),plan["training"],
                                rehearsal_ids=plan["rehearsal"],practice=True,expected_parent=plan["parent"])
        with self.store.writer():
            s=self.store.read();p=self.sync(s);record=p["sessions"][session_id]
            if record["status"]=="completed":return deepcopy(record)
            if candidate["status"]=="needs_review":
                record.update(status="needs_review",candidate_status="needs_review");self.store.write(s);return deepcopy(record)
            p["tick"]+=1
            accepted=candidate["status"]=="accepted"
            # A verified lesson may already be answered correctly by the parent.
            # That is existing competence, not failed acquisition or a new gain.
            known=[]
            if candidate["status"]=="rejected":
                known=[k for k in plan["targets"] if k not in s["accepted_experiences"]
                       and candidate.get("parent_evaluation",{}).get("experience-"+k,{}).get("correct") is True]
                for key in known:
                    if key not in s["accepted_experiences"]:
                        s["accepted_experiences"].append(key)
                        s.setdefault("known_without_update",{})[key]=dict(checkpoint=plan["parent"],session=session_id)
                if known:
                    probes=[r for r in candidate["probes"] if r["id"] in {"experience-"+k for k in known}]
                    remember_capabilities(s,candidate["parent_evaluation"],probes,plan["parent"],accepted=True)
                    event(s,"practice_existing_competence",lessons=known,checkpoint=plan["parent"])
            roster=plan["targets"]+plan["rehearsal"]
            history=candidate.get("costs",{}).get("history",[])
            for key in roster:
                row=p["lessons"][key]
                row["exposures"]+=sum(h["experience"]==key for h in history)
                evidence=candidate.get("evaluation" if accepted else "parent_evaluation",{}).get("experience-"+key,{})
                if "correct" in evidence:row["last_correct"]=evidence["correct"]
                if (accepted or key in known) and row["last_correct"] is True:
                    row["successes"]+=1;row["failures"]=0;row["interval"]=min(16,2**min(row["successes"],4))
                    row["status"]="rehearsal";row["due"]=p["tick"]+row["interval"]
                elif key in plan["targets"]:
                    row["failures"]+=1;row["successes"]=0;row["due"]=p["tick"]
                    gates=candidate.get("decision",{}).get("gates",{})
                    row["last_reason"]="retention" if any(not v for k,v in gates.items() if k!="new_learning") else "acquisition"
                    row["status"]="deferred" if row["failures"]>=3 else "queued"
            record.update(status="completed",candidate_status=candidate["status"],already_known=known,checkpoint=s["active"],tick=p["tick"])
            event(s,"practice_completed",session=session_id,status=candidate["status"]);self.store.write(s)
            return deepcopy(record)

    def advance(self):
        """Start another logical session when all active lessons are scheduled later."""
        with self.store.writer():
            s=self.store.read();p=self.sync(s)
            if any(r["status"] in ("running","needs_review") for r in p["sessions"].values()):
                raise ValueError("Resolve the pending session before advancing")
            p["tick"]+=1;event(s,"practice_tick",tick=p["tick"]);self.store.write(s)
            return p["tick"]

    def cancel(self, session_id, note):
        if not note.strip():raise ValueError("Cancellation needs a reason")
        with self.store.writer():
            s=self.store.read();p=self.sync(s);record=p["sessions"][session_id]
            candidate=s["candidates"].get(record["request_id"])
            if record["status"]=="completed" or candidate and candidate["status"] in ("running","accepted"):
                raise ValueError("Recover or reconcile the existing candidate before cancelling")
            record.update(status="completed",candidate_status="cancelled",reason=note)
            event(s,"practice_cancelled",session=session_id,reason=note);self.store.write(s)
            return deepcopy(record)
