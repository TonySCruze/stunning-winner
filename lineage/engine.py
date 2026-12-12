"""Candidate acceptance and crash recovery, independent of the neural backend."""
from copy import deepcopy
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import traceback
import uuid

from .store import Store, canonical
from .scoring import validate_response_mode


@dataclass(frozen=True)
class Policy:
    minimum_new_gains: int = 1
    maximum_old_losses: int = 0
    maximum_control_losses: int = 0

    def __post_init__(self):
        for value in asdict(self).values():
            if type(value) is not int or value < 0:
                raise ValueError("Acceptance limits must be nonnegative integers")


def event(state, kind, **details):
    state["events"].append(dict(sequence=len(state["events"]),
                                time=datetime.now(timezone.utc).isoformat(),
                                kind=kind, **details))


def validate_probe(probe):
    if not isinstance(probe.get("question"), str) or not probe["question"].strip():
        raise ValueError("A probe needs a question")
    validate_response_mode(probe)
    expected = probe.get("expected")
    if not isinstance(expected, list) or not expected or any(
        not isinstance(answer, str) or not answer.strip() for answer in expected
    ):
        raise ValueError("A probe needs a nonempty list of expected responses")


def decision(parent, child, probes, policy):
    expected_ids = {p["id"] for p in probes}
    if len(expected_ids) != len(probes):
        raise ValueError("Duplicate probe IDs")
    for evidence in (parent, child):
        if set(evidence) != expected_ids or any(v.get("correct") is not None and type(v.get("correct")) is not bool for v in evidence.values()):
            raise ValueError("Evaluation must score every frozen probe")
    unresolved = {side: [key for key, value in evidence.items() if value["correct"] is None]
                  for side, evidence in (("parent", parent), ("candidate", child))}
    if any(unresolved.values()):
        return dict(accepted=None, unresolved=unresolved, reason="Evaluation requires review")
    changes = {kind: dict(gained=[], lost=[], retained=[]) for kind in ("new", "old", "control")}
    for probe in probes:
        before = parent[probe["id"]]["correct"]
        after = child[probe["id"]]["correct"]
        change = "retained" if before and after else "lost" if before else "gained" if after else None
        if change:
            changes[probe["kind"]][change].append(probe["id"])
    gates = dict(new_learning=len(changes["new"]["gained"]) >= policy.minimum_new_gains,
                 old_retention=len(changes["old"]["lost"]) <= policy.maximum_old_losses,
                 control_retention=len(changes["control"]["lost"]) <= policy.maximum_control_losses)
    return dict(accepted=all(gates.values()), gates=gates, changes=changes)


def remember_capabilities(state, outcomes, probes, checkpoint, *, accepted=False):
    """Keep the first demonstrated correct answer as a cumulative reference."""
    references = state.setdefault("capability_references", {})
    for probe in probes:
        if probe["kind"] == "new" and not accepted:
            continue
        if outcomes[probe["id"]]["correct"] is True:
            references.setdefault(probe["id"], dict(checkpoint=checkpoint, kind=probe["kind"],
                probe=deepcopy(probe), evidence=deepcopy(outcomes[probe["id"]])))


def assess(state, parent, child, probes, policy):
    result = decision(parent, child, probes, policy)
    if result["accepted"] is None:
        return result
    losses = {kind: [] for kind in ("old", "control")}
    for key, ref in state.get("capability_references", {}).items():
        if key not in child:
            raise ValueError("A cumulative capability reference is missing from evaluation")
        if not child[key]["correct"]:
            losses["control" if ref["kind"] == "control" else "old"].append(key)
    result["cumulative_losses"] = losses
    result["gates"].update(cumulative_old=len(losses["old"]) <= policy.maximum_old_losses,
                            cumulative_control=len(losses["control"]) <= policy.maximum_control_losses)
    result["accepted"] = all(result["gates"].values())
    return result


class Lineage:
    def __init__(self, root, backend):
        self.store = Store(root)
        self.backend = backend

    def _read(self):
        state = self.store.read()
        if state["schema"] != 1 or state["backend"] != self.backend.signature:
            raise ValueError("Lineage schema or backend fingerprint differs")
        return state

    def create(self, checkpoint, controls):
        controls = deepcopy(controls)
        for index, probe in enumerate(controls):
            validate_probe(probe)
            probe.update(id=f"control-{index}", kind="control")
        with self.store.writer():
            if self.store.manifest.exists():
                raise FileExistsError("A lineage already exists here")
            self.backend.validate(checkpoint)
            checkpoint_hash = self.store.keep_checkpoint(checkpoint)
            state = dict(schema=1, id=uuid.uuid4().hex, backend=self.backend.signature,
                         parameters=self.backend.parameters, controls=controls,
                         active=checkpoint_hash, generations=[checkpoint_hash],
                         accepted_experiences=[], experiences={}, candidates={}, events=[])
            event(state, "created", checkpoint=checkpoint_hash)
            self.store.write(state)
        return state

    def remember(self, experience):
        row = deepcopy(experience)
        if row.get("split", "development") != "development":
            raise ValueError("Only development experience may enter the learning loop")
        if row.get("verified") is not True or not isinstance(row.get("source"), str) or not row["source"].strip():
            raise ValueError("Experience requires verification and source provenance")
        for key in ("id", "question", "answer"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"Missing experience {key}")
        validate_probe(row.get("probe", {}))
        validate_response_mode(row)
        if row["question"] == row["probe"]["question"]:
            raise ValueError("Evaluation wording must differ from the training question")
        with self.store.writer():
            state = self._read()
            existing = state["experiences"].get(row["id"])
            if existing is not None:
                if existing != row:
                    raise ValueError("Experience IDs are immutable")
                return existing
            evaluation_questions = {p["question"] for p in state["controls"]}
            evaluation_questions.update(e["probe"]["question"] for e in state["experiences"].values())
            training_questions = {e["question"] for e in state["experiences"].values()}
            if row["question"] in evaluation_questions or row["probe"]["question"] in training_questions:
                raise ValueError("Training and evaluation questions overlap")
            state["experiences"][row["id"]] = row
            event(state, "experience", experience=row["id"])
            self.store.write(state)
        return row

    def _recover(self, state):
        self.backend.validate(self.store.checkpoint(state["active"]))
        interrupted = []
        for request_id, candidate in state["candidates"].items():
            if candidate["status"] == "running":
                candidate.update(status="failed", error="Interrupted before durable decision")
                interrupted.append(request_id)
                event(state, "interrupted", candidate=request_id)
        if interrupted:
            self.store.write(state)
        return interrupted

    def recover(self):
        with self.store.writer():
            state = self._read()
            interrupted = self._recover(state)
            return dict(active=state["active"], interrupted=interrupted)

    def upgrade_evaluator(self):
        """Explicitly adopt compatible evaluator code while preserving history."""
        with self.store.writer():
            state = self.store.read()
            identity = ("name", "parameters", "reference")
            if any(state["backend"].get(k) != self.backend.signature.get(k) for k in identity):
                raise ValueError("Model identity differs")
            for checkpoint in state["generations"]:
                self.backend.validate(self.store.checkpoint(checkpoint))
            previous = state["backend"]
            state["backend"] = self.backend.signature
            event(state, "evaluator_upgraded", previous=previous, current=self.backend.signature)
            self.store.write(state)
            return dict(active=state["active"], backend=state["backend"])

    def review(self, request_id, review):
        if not review.get("reviewer") or not review.get("reason"):
            raise ValueError("Review requires reviewer and reason")
        with self.store.writer():
            state = self._read()
            candidate = state["candidates"][request_id]
            if candidate["status"] != "needs_review" or candidate["parent"] != state["active"]:
                raise ValueError("Candidate must await review against the active parent")
            self.backend.validate(self.store.checkpoint(state["active"]))
            self.backend.validate(self.store.checkpoint(candidate["checkpoint"]))
            for side, field in (("parent", "parent_evaluation"), ("candidate", "evaluation")):
                for key, label in review.get(side, {}).items():
                    if type(label) is not bool:
                        raise ValueError("Reviewed labels must be booleans")
                    outcome = candidate[field][key]
                    candidate.setdefault("reviews", []).append(dict(side=side, probe=key, previous=deepcopy(outcome),
                                                                    reviewer=review["reviewer"], reason=review["reason"]))
                    outcome.update(correct=label, reviewed=True)
            remember_capabilities(state, candidate["parent_evaluation"], candidate["probes"], candidate["parent"])
            result = assess(state, candidate["parent_evaluation"], candidate["evaluation"], candidate["probes"],
                            Policy(**candidate["request"]["policy"]))
            candidate["decision"] = result
            candidate["status"] = "needs_review" if result["accepted"] is None else "accepted" if result["accepted"] else "rejected"
            if result["accepted"]:
                state["active"] = candidate["checkpoint"]
                state["generations"].append(candidate["checkpoint"])
                state["accepted_experiences"].extend(i for i in candidate["request"]["experiences"]
                                                     if i not in state["accepted_experiences"])
                remember_capabilities(state, candidate["evaluation"], candidate["probes"], candidate["checkpoint"], accepted=True)
            event(state, "candidate_reviewed", candidate=request_id, status=candidate["status"])
            self.store.write(state)
            return deepcopy(candidate)

    def cycle(self, request_id, experience_ids, policy, training, *, rehearsal_ids=(), practice=False, expected_parent=None):
        if not isinstance(request_id, str) or not request_id.strip():
            raise ValueError("A cycle needs a request ID")
        experience_ids = list(experience_ids)
        if not experience_ids or len(set(experience_ids)) != len(experience_ids):
            raise ValueError("Select unique experience IDs")
        self.backend.validate_training(training)
        request = dict(experiences=experience_ids, policy=asdict(policy), training=training)
        rehearsal_ids = list(rehearsal_ids)
        if len(set(rehearsal_ids)) != len(rehearsal_ids) or set(rehearsal_ids) & set(experience_ids):
            raise ValueError("Rehearsal IDs must be unique and distinct from targets")
        if rehearsal_ids or practice:
            request.update(rehearsal=rehearsal_ids, practice=practice)
        if expected_parent is not None:
            request["expected_parent"] = expected_parent
        request = deepcopy(request)
        with self.store.writer():
            state = self._read()
            self._recover(state)
            if request_id in state["candidates"]:
                existing = state["candidates"][request_id]
                if existing["request"] != request:
                    raise ValueError("Request ID was used with different inputs")
                return existing
            if expected_parent is not None and state["active"] != expected_parent:
                raise ValueError("Scheduled parent changed; create a new session")
            if not practice and set(experience_ids) & set(state["accepted_experiences"]):
                raise ValueError("Select new experiences for the new-learning gate")
            if not set(rehearsal_ids) <= set(state["accepted_experiences"]):
                raise ValueError("Rehearsal must use accepted verified experiences")
            experiences = [state["experiences"][key] for key in experience_ids]
            teaching = experiences + [state["experiences"][key] for key in rehearsal_ids]
            probes = deepcopy(state["controls"])
            new_ids = [i for i in experience_ids if i not in state["accepted_experiences"]]
            for kind, ids in (("old", state["accepted_experiences"]), ("new", new_ids)):
                for key in ids:
                    probes.append(dict(state["experiences"][key]["probe"], id=f"experience-{key}", kind=kind))
            parent = state["active"]
            for row in teaching:
                validate_response_mode(row)
            for probe in probes:
                validate_probe(probe)
            candidate = dict(status="running", parent=parent, request=request, probes=probes)
            candidate["inputs_sha256"] = hashlib.sha256(canonical(dict(request=request, probes=probes,
                                                                       experiences=teaching)).encode()).hexdigest()
            state["candidates"][request_id] = candidate
            event(state, "candidate_started", candidate=request_id, parent=parent)
            self.store.write(state)
            work = self.store.root / "attempts" / uuid.uuid4().hex
            work.mkdir(parents=True)
            parent_references = deepcopy(state.get("capability_references", {}))
            try:
                parent_path = self.store.checkpoint(parent)
                before = self.backend.evaluate(parent_path, probes)
                remember_capabilities(state, before, probes, parent)
                parent_references = deepcopy(state["capability_references"])
                candidate["parent_evaluation"] = before
                self.store.write(state)
                training_rows = [{key: row[key] for key in ("id", "question", "answer", "source", "verified")}
                                 for row in teaching]
                for source, target in zip(teaching, training_rows):
                    if "response_mode" in source:
                        target["response_mode"] = source["response_mode"]
                path, costs = self.backend.train(parent_path, training_rows, training, work)
                self.store.checkpoint(parent)
                self.backend.validate(path)
                checkpoint_hash = self.store.keep_checkpoint(path)
                candidate.update(checkpoint=checkpoint_hash, costs=costs)
                self.store.write(state)
                after = self.backend.evaluate(self.store.checkpoint(checkpoint_hash), probes)
                result = assess(state, before, after, probes, policy)
                candidate.update(parent_evaluation=before, evaluation=after, decision=result,
                                 status="needs_review" if result["accepted"] is None else "accepted" if result["accepted"] else "rejected")
                if result["accepted"]:
                    state["active"] = checkpoint_hash
                    state["generations"].append(checkpoint_hash)
                    state["accepted_experiences"].extend(new_ids)
                    remember_capabilities(state, after, probes, checkpoint_hash, accepted=True)
                event(state, "candidate_decided", candidate=request_id, status=candidate["status"],
                      checkpoint=checkpoint_hash)
                self.store.write(state)
            except Exception as error:
                candidate.update(status="failed", error=str(error), traceback=traceback.format_exc())
                # A failed persistence call must not advance the in-memory parent.
                state["active"] = parent
                state["capability_references"] = parent_references
                if state["generations"][-1] != parent:
                    state["generations"].pop()
                    state["accepted_experiences"] = [i for i in state["accepted_experiences"] if i not in new_ids]
                event(state, "candidate_failed", candidate=request_id, error=str(error))
                self.store.write(state)
            return deepcopy(candidate)
