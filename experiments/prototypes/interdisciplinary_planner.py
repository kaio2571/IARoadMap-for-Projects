"""Evidence-traceable interdisciplinary task planning.

Experimental DISS Phase 4 reference implementation.

The planner builds a proposal TaskGraph from explicit, structured requirements and
work packages. It does not infer missing requirements, resolve human conflicts,
dispatch agents, execute tools, or authorize mutations.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, is_dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Mapping, Sequence

PLANNER_VERSION = "0.1.0"
RESOLVED_STATUSES = frozenset({"RESOLVED", "MULTI_DOMAIN"})
PROVISIONAL_STATUS = "PROVISIONAL"
BLOCKED_RESOLUTION_STATUSES = frozenset({
    "NEEDS_CLARIFICATION", "OUT_OF_TAXONOMY", "BLOCKED_POLICY",
})
USABLE_BUNDLE_STATUSES = frozenset({"READY", "NO_PROFILE", "NO_PROFILE_CONTENT"})


class PlanningError(ValueError):
    """Malformed or internally inconsistent interdisciplinary planning input."""


class GraphStatus(str, Enum):
    READY = "READY"
    READY_WITH_UNCERTAINTY = "READY_WITH_UNCERTAINTY"
    BLOCKED_DOMAIN_RESOLUTION = "BLOCKED_DOMAIN_RESOLUTION"
    BLOCKED_CONTEXT = "BLOCKED_CONTEXT"
    BLOCKED_CONFLICT = "BLOCKED_CONFLICT"
    BLOCKED_TRACEABILITY = "BLOCKED_TRACEABILITY"


class NodeKind(str, Enum):
    DOMAIN_WORK = "DOMAIN_WORK"
    DOMAIN_VERIFICATION = "DOMAIN_VERIFICATION"
    INTEGRATION_VERIFICATION = "INTEGRATION_VERIFICATION"


@dataclass(frozen=True)
class AcceptanceCriterion:
    criterion_id: str
    statement: str
    verification_method: str
    evidence_required: bool = True


@dataclass(frozen=True)
class RequirementSpec:
    requirement_id: str
    statement: str
    domain_id: str
    importance: str
    acceptance_criteria: tuple[AcceptanceCriterion, ...]


@dataclass(frozen=True)
class DelegationEvidence:
    independence_proven: bool
    context_isolatable: bool
    contract_defined: bool
    expected_benefit: float
    estimated_overhead: float
    measurement_unit: str
    evidence_refs: tuple[str, ...]


@dataclass(frozen=True)
class WorkPackage:
    package_id: str
    title: str
    description: str
    domain_ids: tuple[str, ...]
    requirement_ids: tuple[str, ...]
    depends_on_package_ids: tuple[str, ...] = ()
    deliverables: tuple[str, ...] = ()
    delegation_evidence: DelegationEvidence | None = None


@dataclass(frozen=True)
class InterfaceContract:
    interface_id: str
    producer_package_id: str
    consumer_package_id: str
    source_domain_id: str
    target_domain_id: str
    contract: str
    version: str
    acceptance_criterion_id: str


@dataclass(frozen=True)
class RequirementConflict:
    conflict_id: str
    requirement_ids: tuple[str, ...]
    description: str
    resolution_status: str = "OPEN"
    resolution: str = ""
    decision_ref: str = ""
    evidence_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class IntegrationCriterion:
    criterion_id: str
    statement: str
    verification_method: str
    requirement_ids: tuple[str, ...]
    evidence_required: bool = True


@dataclass(frozen=True)
class PlanRequest:
    task_id: str
    task: str
    resolution: Any
    context_bundle: Any
    requirements: tuple[RequirementSpec, ...]
    work_packages: tuple[WorkPackage, ...]
    interfaces: tuple[InterfaceContract, ...] = ()
    conflicts: tuple[RequirementConflict, ...] = ()
    integration_criteria: tuple[IntegrationCriterion, ...] = ()
    workspace_id: str | None = None
    snapshot_id: str | None = None
    allow_provisional: bool = False
    now: datetime | None = None


@dataclass(frozen=True)
class TaskGraphNode:
    node_id: str
    kind: str
    title: str
    domain_ids: tuple[str, ...]
    package_id: str | None
    requirement_ids: tuple[str, ...]
    acceptance_criterion_ids: tuple[str, ...]
    depends_on: tuple[str, ...]
    deliverables: tuple[str, ...]
    executor_mode: str
    delegation_candidate: bool = False


@dataclass(frozen=True)
class TaskGraphEdge:
    source_node_id: str
    target_node_id: str
    reason: str
    interface_id: str | None = None


@dataclass(frozen=True)
class RequirementTrace:
    requirement_id: str
    domain_id: str
    package_ids: tuple[str, ...]
    work_node_ids: tuple[str, ...]
    verification_node_ids: tuple[str, ...]
    integration_criterion_ids: tuple[str, ...]


@dataclass(frozen=True)
class DelegationAssessment:
    package_id: str
    eligible_as_candidate: bool
    status: str
    measurement_unit: str
    expected_benefit: float
    estimated_overhead: float
    evidence_refs: tuple[str, ...]
    rationale: str


@dataclass(frozen=True)
class TaskGraph:
    graph_id: str
    task_id: str
    status: str
    nodes: tuple[TaskGraphNode, ...]
    edges: tuple[TaskGraphEdge, ...]
    topological_order: tuple[str, ...]
    requirement_traceability: tuple[RequirementTrace, ...]
    delegation_assessments: tuple[DelegationAssessment, ...]
    resolved_conflicts: tuple[str, ...]
    unresolved_conflicts: tuple[str, ...]
    domain_resolution_id: str
    taxonomy_version: str
    context_bundle_id: str
    context_manifest_hash: str
    workspace_id: str
    snapshot_id: str
    planner_version: str
    limitations: tuple[str, ...]
    blockers: tuple[str, ...]
    may_execute: bool = False
    delegation_authorized: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _value(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _enum_value(value: Any) -> str:
    return str(getattr(value, "value", value))


def _canonical(value: Any) -> Any:
    if is_dataclass(value):
        return _canonical(asdict(value))
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Mapping):
        return {str(k): _canonical(v) for k, v in sorted(value.items(), key=lambda item: str(item[0]))}
    if isinstance(value, (tuple, list)):
        return [_canonical(v) for v in value]
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).isoformat()
    return value


def _digest(value: Any) -> str:
    encoded = json.dumps(_canonical(value), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _stable_id(prefix: str, value: Any) -> str:
    return f"{prefix}-{_digest(value)[:16]}"


def _timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise PlanningError(f"{field} must be a timezone-aware ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PlanningError(f"{field} is not a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise PlanningError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc)


def _unique_nonempty(values: Sequence[str], field: str) -> tuple[str, ...]:
    result = tuple(values)
    if any(not isinstance(item, str) or not item.strip() for item in result):
        raise PlanningError(f"{field} must contain only non-empty strings")
    if len(set(result)) != len(result):
        raise PlanningError(f"{field} contains duplicate identifiers")
    return result


def _empty_graph(request: PlanRequest, status: GraphStatus, blockers: Sequence[str]) -> TaskGraph:
    resolution_id = str(_value(request.resolution, "domain_resolution_id", ""))
    taxonomy = str(_value(request.resolution, "taxonomy_version", ""))
    bundle_id = str(_value(request.context_bundle, "bundle_id", ""))
    manifest_hash = str(_value(request.context_bundle, "manifest_hash", ""))
    workspace = str(_value(request.context_bundle, "workspace_id", request.workspace_id or ""))
    snapshot = str(_value(request.context_bundle, "snapshot_id", request.snapshot_id or ""))
    graph_id = _stable_id("taskgraph", {
        "task_id": request.task_id,
        "task": request.task,
        "status": status.value,
        "blockers": tuple(blockers),
        "resolution_id": resolution_id,
        "bundle_id": bundle_id,
    })
    resolved_conflicts = tuple(
        item.conflict_id for item in request.conflicts
        if item.resolution_status.upper() == "RESOLVED"
    )
    unresolved_conflicts = tuple(
        item.conflict_id for item in request.conflicts
        if item.resolution_status.upper() != "RESOLVED"
    )
    return TaskGraph(
        graph_id, request.task_id, status.value, (), (), (), (), (), resolved_conflicts, unresolved_conflicts,
        resolution_id, taxonomy, bundle_id, manifest_hash, workspace, snapshot,
        PLANNER_VERSION, (), tuple(blockers), False, False,
    )


class InterdisciplinaryPlanner:
    """Build a bounded, traceable TaskGraph proposal without executing it."""

    def plan(self, request: PlanRequest) -> TaskGraph:
        self._validate_request_shape(request)
        resolution = request.resolution
        bundle = request.context_bundle
        resolution_status = _enum_value(_value(resolution, "status", ""))
        if resolution_status in BLOCKED_RESOLUTION_STATUSES:
            return _empty_graph(
                request, GraphStatus.BLOCKED_DOMAIN_RESOLUTION,
                (f"Domain resolution status {resolution_status} is not plan-eligible.",),
            )
        if resolution_status == PROVISIONAL_STATUS and not request.allow_provisional:
            return _empty_graph(
                request, GraphStatus.BLOCKED_DOMAIN_RESOLUTION,
                ("Provisional domain resolution requires explicit caller approval for planning.",),
            )
        if resolution_status not in RESOLVED_STATUSES | {PROVISIONAL_STATUS}:
            return _empty_graph(
                request, GraphStatus.BLOCKED_DOMAIN_RESOLUTION,
                (f"Unsupported domain resolution status: {resolution_status or 'EMPTY'}.",),
            )

        context_blockers = self._context_blockers(request)
        if context_blockers:
            return _empty_graph(request, GraphStatus.BLOCKED_CONTEXT, context_blockers)

        domains = self._resolved_domains(resolution)
        requirements_by_id = {item.requirement_id: item for item in request.requirements}
        traceability_blockers = self._traceability_blockers(
            request, domains, requirements_by_id
        )
        if traceability_blockers:
            return _empty_graph(
                request, GraphStatus.BLOCKED_TRACEABILITY, traceability_blockers
            )

        unresolved = tuple(
            item.conflict_id for item in request.conflicts
            if item.resolution_status.upper() != "RESOLVED"
        )
        if unresolved:
            return _empty_graph(
                request, GraphStatus.BLOCKED_CONFLICT,
                tuple(f"Conflict {item_id} requires an explicit decision before planning." for item_id in unresolved),
            )

        self._validate_packages_and_interfaces(request, requirements_by_id)
        package_order = self._package_topological_order(request.work_packages, request.interfaces)
        nodes, edges, traces, delegation = self._build_graph(
            request, domains, requirements_by_id, package_order
        )
        graph_status = (
            GraphStatus.READY_WITH_UNCERTAINTY
            if resolution_status == PROVISIONAL_STATUS
            or _value(bundle, "status") in {"NO_PROFILE", "NO_PROFILE_CONTENT"}
            or bool(_value(bundle, "uncertainties", ()))
            or bool(_value(bundle, "limitations", ()))
            else GraphStatus.READY
        )
        conflicts_resolved = tuple(item.conflict_id for item in request.conflicts)
        limitations = list(_value(bundle, "limitations", ()) or ())
        limitations.extend(_value(bundle, "uncertainties", ()) or ())
        if resolution_status == PROVISIONAL_STATUS:
            limitations.append("Planning uses a provisional domain resolution; downstream execution must retain this uncertainty.")
        limitations.append("This TaskGraph is a proposal only; execution and delegation require independent runtime authorization.")
        graph_payload = {
            "task_id": request.task_id,
            "task": request.task,
            "resolution_id": _value(resolution, "domain_resolution_id", ""),
            "taxonomy_version": _value(resolution, "taxonomy_version", ""),
            "bundle_id": _value(bundle, "bundle_id", ""),
            "manifest_hash": _value(bundle, "manifest_hash", ""),
            "nodes": nodes,
            "edges": edges,
            "traceability": traces,
            "status": graph_status.value,
        }
        graph_id = _stable_id("taskgraph", graph_payload)
        return TaskGraph(
            graph_id=graph_id,
            task_id=request.task_id,
            status=graph_status.value,
            nodes=tuple(nodes),
            edges=tuple(edges),
            topological_order=self._node_topological_order(nodes, edges),
            requirement_traceability=tuple(traces),
            delegation_assessments=tuple(delegation),
            resolved_conflicts=conflicts_resolved,
            unresolved_conflicts=(),
            domain_resolution_id=str(_value(resolution, "domain_resolution_id", "")),
            taxonomy_version=str(_value(resolution, "taxonomy_version", "")),
            context_bundle_id=str(_value(bundle, "bundle_id", "")),
            context_manifest_hash=str(_value(bundle, "manifest_hash", "")),
            workspace_id=str(_value(bundle, "workspace_id", "")),
            snapshot_id=str(_value(bundle, "snapshot_id", "")),
            planner_version=PLANNER_VERSION,
            limitations=tuple(dict.fromkeys(str(item) for item in limitations if item)),
            blockers=(),
            may_execute=False,
            delegation_authorized=False,
        )

    @staticmethod
    def _validate_request_shape(request: PlanRequest) -> None:
        if not isinstance(request, PlanRequest):
            raise TypeError("request must be a PlanRequest")
        for field in ("task_id", "task"):
            value = getattr(request, field)
            if not isinstance(value, str) or not value.strip():
                raise PlanningError(f"{field} is required")
        if not isinstance(request.allow_provisional, bool):
            raise PlanningError("allow_provisional must be boolean")
        if request.now is not None and request.now.tzinfo is None:
            raise PlanningError("now must be timezone-aware")
        if not isinstance(request.requirements, tuple) or not isinstance(request.work_packages, tuple):
            raise PlanningError("requirements and work_packages must be tuples")
        for name in ("interfaces", "conflicts", "integration_criteria"):
            if not isinstance(getattr(request, name), tuple):
                raise PlanningError(f"{name} must be a tuple")
        if not request.requirements or not request.work_packages:
            raise PlanningError("at least one requirement and one work package are required")

    @staticmethod
    def _resolved_domains(resolution: Any) -> tuple[str, ...]:
        primary = _value(resolution, "primary_domain_id")
        secondary = tuple(_value(resolution, "secondary_domain_ids", ()) or ())
        if not isinstance(primary, str) or not primary.strip():
            return ()
        domains = _unique_nonempty((primary,) + secondary, "resolved domain IDs")
        return domains

    @staticmethod
    def _context_blockers(request: PlanRequest) -> tuple[str, ...]:
        bundle = request.context_bundle
        if bundle is None:
            return ("A DomainContextBundle is required.",)
        blockers: list[str] = []
        status = str(_value(bundle, "status", ""))
        if status not in USABLE_BUNDLE_STATUSES:
            blockers.append(f"Context bundle status {status or 'EMPTY'} is not usable.")
        if not str(_value(bundle, "bundle_id", "")).strip():
            blockers.append("Context bundle ID is missing.")
        if not str(_value(bundle, "manifest_hash", "")).strip():
            blockers.append("Context bundle manifest hash is missing.")
        workspace = str(_value(bundle, "workspace_id", "")).strip()
        snapshot = str(_value(bundle, "snapshot_id", "")).strip()
        if not workspace or not snapshot:
            blockers.append("Context bundle workspace and snapshot identities are required.")
        if request.workspace_id and request.workspace_id != workspace:
            blockers.append("Context bundle workspace does not match the requested workspace.")
        if request.snapshot_id and request.snapshot_id != snapshot:
            blockers.append("Context bundle snapshot does not match the requested snapshot.")
        bundle_task = _value(bundle, "task_id")
        if bundle_task and bundle_task != request.task_id:
            blockers.append("Context bundle belongs to a different task.")
        taxonomy = str(_value(request.resolution, "taxonomy_version", ""))
        if taxonomy != str(_value(bundle, "taxonomy_version", "")):
            blockers.append("Context bundle taxonomy version does not match DomainResolution.")
        primary = _value(request.resolution, "primary_domain_id")
        secondary = tuple(_value(request.resolution, "secondary_domain_ids", ()) or ())
        if primary != _value(bundle, "primary_domain_id"):
            blockers.append("Context bundle primary domain does not match DomainResolution.")
        if secondary != tuple(_value(bundle, "secondary_domain_ids", ()) or ()):
            blockers.append("Context bundle secondary domains do not match DomainResolution.")
        try:
            now = (request.now or datetime.now(timezone.utc)).astimezone(timezone.utc)
            expires_at = _timestamp(_value(bundle, "expires_at"), "context bundle expires_at")
            if expires_at <= now:
                blockers.append("Context bundle has expired.")
        except PlanningError as exc:
            blockers.append(str(exc))
        estimated = _value(bundle, "estimated_input_tokens")
        available = _value(bundle, "available_context_tokens")
        if not isinstance(estimated, int) or not isinstance(available, int) or estimated < 0 or available < 0:
            blockers.append("Context bundle token-budget fields must be non-negative integers.")
        elif estimated > available:
            blockers.append("Context bundle exceeds its available token budget.")
        return tuple(blockers)

    @staticmethod
    def _traceability_blockers(
        request: PlanRequest,
        domains: tuple[str, ...],
        requirements_by_id: Mapping[str, RequirementSpec],
    ) -> tuple[str, ...]:
        blockers: list[str] = []
        if not domains:
            blockers.append("No resolved primary domain is available.")
        requirement_ids = [item.requirement_id for item in request.requirements]
        if any(not item or not item.strip() for item in requirement_ids):
            raise PlanningError("requirement IDs must be non-empty")
        if len(set(requirement_ids)) != len(requirement_ids):
            raise PlanningError("requirement IDs must be unique")
        for requirement in request.requirements:
            if not requirement.statement.strip() or not requirement.domain_id.strip():
                raise PlanningError(f"Requirement {requirement.requirement_id} is incomplete.")
            if requirement.domain_id not in domains:
                blockers.append(
                    f"Requirement {requirement.requirement_id} references domain {requirement.domain_id} outside the resolution."
                )
            if not requirement.acceptance_criteria:
                blockers.append(f"Requirement {requirement.requirement_id} has no acceptance criteria.")
            criterion_ids = [item.criterion_id for item in requirement.acceptance_criteria]
            if len(criterion_ids) != len(set(criterion_ids)):
                raise PlanningError(f"Requirement {requirement.requirement_id} has duplicate criterion IDs.")
            for criterion in requirement.acceptance_criteria:
                if not criterion.criterion_id.strip() or not criterion.statement.strip() or not criterion.verification_method.strip():
                    blockers.append(f"Acceptance criterion in {requirement.requirement_id} is incomplete.")
        represented = {item.domain_id for item in request.requirements}
        for domain_id in domains:
            if domain_id not in represented:
                blockers.append(f"Resolved domain {domain_id} has no explicit requirement; secondary obligations must remain traceable.")
        package_ids = {item.package_id for item in request.work_packages}
        if len(package_ids) != len(request.work_packages):
            raise PlanningError("work package IDs must be unique")
        covered = {requirement_id for package in request.work_packages for requirement_id in package.requirement_ids}
        for requirement_id in requirements_by_id:
            if requirement_id not in covered:
                blockers.append(f"Requirement {requirement_id} is not assigned to any work package.")
        for package in request.work_packages:
            unknown = set(package.requirement_ids) - set(requirements_by_id)
            if unknown:
                raise PlanningError(f"Work package {package.package_id} references unknown requirements: {sorted(unknown)}")
            expected_domains = {requirements_by_id[item].domain_id for item in package.requirement_ids}
            if set(package.domain_ids) != expected_domains:
                blockers.append(
                    f"Work package {package.package_id} domain labels must exactly match its requirement domains."
                )
        if len(domains) > 1:
            if not request.integration_criteria:
                blockers.append("Cross-domain plans require explicit integration acceptance criteria.")
            else:
                integration_covered = {
                    requirement_id
                    for criterion in request.integration_criteria
                    for requirement_id in criterion.requirement_ids
                }
                missing = set(requirements_by_id) - integration_covered
                if missing:
                    blockers.append(
                        f"Integration criteria do not trace all requirements to delivery: {sorted(missing)}."
                    )
        return tuple(blockers)

    @staticmethod
    def _validate_packages_and_interfaces(
        request: PlanRequest,
        requirements_by_id: Mapping[str, RequirementSpec],
    ) -> None:
        package_by_id = {item.package_id: item for item in request.work_packages}
        criterion_domain: dict[str, str] = {}
        for requirement in request.requirements:
            for criterion in requirement.acceptance_criteria:
                if criterion.criterion_id in criterion_domain:
                    raise PlanningError(f"Acceptance criterion ID {criterion.criterion_id} is not globally unique.")
                criterion_domain[criterion.criterion_id] = requirement.domain_id
        for item in request.integration_criteria:
            if item.criterion_id in criterion_domain or not item.criterion_id.strip():
                raise PlanningError(f"Integration criterion ID {item.criterion_id!r} is empty or duplicated.")
            if not item.statement.strip() or not item.verification_method.strip():
                raise PlanningError(f"Integration criterion {item.criterion_id} is incomplete.")
            if not item.requirement_ids or set(item.requirement_ids) - set(requirements_by_id):
                raise PlanningError(f"Integration criterion {item.criterion_id} references invalid requirements.")
            criterion_domain[item.criterion_id] = "INTEGRATION"
        for package in request.work_packages:
            if not package.package_id.strip() or not package.title.strip() or not package.description.strip():
                raise PlanningError("work packages require ID, title and description")
            if not package.domain_ids or not package.requirement_ids:
                raise PlanningError(f"Work package {package.package_id} requires domains and requirement IDs.")
            _unique_nonempty(package.domain_ids, f"{package.package_id}.domain_ids")
            _unique_nonempty(package.requirement_ids, f"{package.package_id}.requirement_ids")
            _unique_nonempty(package.depends_on_package_ids, f"{package.package_id}.depends_on_package_ids")
            if package.package_id in package.depends_on_package_ids:
                raise PlanningError(f"Work package {package.package_id} cannot depend on itself.")
            for dependency in package.depends_on_package_ids:
                if dependency not in package_by_id:
                    raise PlanningError(f"Work package {package.package_id} depends on unknown package {dependency}.")
        seen_interfaces: set[str] = set()
        for interface in request.interfaces:
            if not interface.interface_id.strip() or interface.interface_id in seen_interfaces:
                raise PlanningError("interface IDs must be non-empty and unique")
            seen_interfaces.add(interface.interface_id)
            if interface.producer_package_id == interface.consumer_package_id:
                raise PlanningError(f"Interface {interface.interface_id} cannot connect a package to itself.")
            if interface.producer_package_id not in package_by_id or interface.consumer_package_id not in package_by_id:
                raise PlanningError(f"Interface {interface.interface_id} references an unknown work package.")
            producer = package_by_id[interface.producer_package_id]
            consumer = package_by_id[interface.consumer_package_id]
            if interface.source_domain_id not in producer.domain_ids or interface.target_domain_id not in consumer.domain_ids:
                raise PlanningError(f"Interface {interface.interface_id} domain endpoints do not match their packages.")
            if not interface.contract.strip() or not interface.version.strip():
                raise PlanningError(f"Interface {interface.interface_id} requires a versioned, explicit contract.")
            if criterion_domain.get(interface.acceptance_criterion_id) != interface.target_domain_id:
                raise PlanningError(
                    f"Interface {interface.interface_id} must reference an acceptance criterion for its target domain."
                )
        seen_conflicts: set[str] = set()
        for conflict in request.conflicts:
            if not conflict.conflict_id.strip() or conflict.conflict_id in seen_conflicts:
                raise PlanningError("conflict IDs must be non-empty and unique")
            seen_conflicts.add(conflict.conflict_id)
            if not conflict.requirement_ids or set(conflict.requirement_ids) - set(requirements_by_id):
                raise PlanningError(f"Conflict {conflict.conflict_id} references invalid requirements.")
            if conflict.resolution_status.upper() == "RESOLVED":
                if not conflict.resolution.strip() or not conflict.decision_ref.strip():
                    raise PlanningError(
                        f"Resolved conflict {conflict.conflict_id} requires a decision reference and rationale."
                    )
        seen_integration: set[str] = set()
        for criterion in request.integration_criteria:
            if criterion.criterion_id in seen_integration:
                raise PlanningError("integration criterion IDs must be unique")
            seen_integration.add(criterion.criterion_id)

    @staticmethod
    def _package_topological_order(
        packages: Sequence[WorkPackage],
        interfaces: Sequence[InterfaceContract],
    ) -> tuple[str, ...]:
        package_ids = {item.package_id for item in packages}
        incoming = {item: set() for item in package_ids}
        outgoing = {item: set() for item in package_ids}
        for package in packages:
            for dependency in package.depends_on_package_ids:
                incoming[package.package_id].add(dependency)
                outgoing[dependency].add(package.package_id)
        for interface in interfaces:
            incoming[interface.consumer_package_id].add(interface.producer_package_id)
            outgoing[interface.producer_package_id].add(interface.consumer_package_id)
        ready = sorted(item for item, deps in incoming.items() if not deps)
        order: list[str] = []
        while ready:
            current = ready.pop(0)
            order.append(current)
            for target in sorted(outgoing[current]):
                incoming[target].discard(current)
                if not incoming[target] and target not in order and target not in ready:
                    ready.append(target)
                    ready.sort()
        if len(order) != len(package_ids):
            cyclic = sorted(item for item, deps in incoming.items() if deps)
            raise PlanningError(f"TaskGraph contains a dependency cycle involving: {cyclic}")
        return tuple(order)

    @staticmethod
    def _build_graph(
        request: PlanRequest,
        domains: tuple[str, ...],
        requirements_by_id: Mapping[str, RequirementSpec],
        package_order: tuple[str, ...],
    ) -> tuple[list[TaskGraphNode], list[TaskGraphEdge], list[RequirementTrace], list[DelegationAssessment]]:
        packages = {item.package_id: item for item in request.work_packages}
        package_work_ids: dict[str, str] = {}
        nodes: list[TaskGraphNode] = []
        edges: list[TaskGraphEdge] = []
        delegation: list[DelegationAssessment] = []
        node_ids_by_requirement: dict[str, list[str]] = {item: [] for item in requirements_by_id}
        verify_ids_by_requirement: dict[str, list[str]] = {item: [] for item in requirements_by_id}
        package_domain_verify: dict[tuple[str, str], str] = {}

        for package_id in package_order:
            package = packages[package_id]
            work_node_id = _stable_id("work", (request.task_id, package_id))
            package_work_ids[package_id] = work_node_id
            assessment = InterdisciplinaryPlanner._delegation_assessment(package)
            delegation.append(assessment)
            nodes.append(TaskGraphNode(
                node_id=work_node_id,
                kind=NodeKind.DOMAIN_WORK.value,
                title=package.title,
                domain_ids=package.domain_ids,
                package_id=package.package_id,
                requirement_ids=package.requirement_ids,
                acceptance_criterion_ids=tuple(
                    criterion.criterion_id
                    for req_id in package.requirement_ids
                    for criterion in requirements_by_id[req_id].acceptance_criteria
                ),
                depends_on=(),
                deliverables=package.deliverables,
                executor_mode="SINGLE_EXECUTOR",
                delegation_candidate=assessment.eligible_as_candidate,
            ))
            for requirement_id in package.requirement_ids:
                node_ids_by_requirement[requirement_id].append(work_node_id)

        edge_index: set[tuple[str, str, str, str | None]] = set()

        def add_edge(source: str, target: str, reason: str, interface_id: str | None = None) -> None:
            key = (source, target, reason, interface_id)
            if key not in edge_index:
                edge_index.add(key)
                edges.append(TaskGraphEdge(source, target, reason, interface_id))

        for package_id in package_order:
            package = packages[package_id]
            target_id = package_work_ids[package_id]
            for dependency in package.depends_on_package_ids:
                add_edge(package_work_ids[dependency], target_id, "PACKAGE_DEPENDENCY")
        for interface in request.interfaces:
            add_edge(
                package_work_ids[interface.producer_package_id],
                package_work_ids[interface.consumer_package_id],
                "VERSIONED_CROSS_DOMAIN_INTERFACE",
                interface.interface_id,
            )

        for package_id in package_order:
            package = packages[package_id]
            for domain_id in package.domain_ids:
                req_ids = tuple(
                    req_id for req_id in package.requirement_ids
                    if requirements_by_id[req_id].domain_id == domain_id
                )
                criteria_ids = tuple(
                    criterion.criterion_id
                    for req_id in req_ids
                    for criterion in requirements_by_id[req_id].acceptance_criteria
                )
                verification_id = _stable_id("verify", (request.task_id, package_id, domain_id))
                package_domain_verify[(package_id, domain_id)] = verification_id
                work_node_id = package_work_ids[package_id]
                nodes.append(TaskGraphNode(
                    node_id=verification_id,
                    kind=NodeKind.DOMAIN_VERIFICATION.value,
                    title=f"Verify {domain_id}: {package.title}",
                    domain_ids=(domain_id,),
                    package_id=package_id,
                    requirement_ids=req_ids,
                    acceptance_criterion_ids=criteria_ids,
                    depends_on=(),
                    deliverables=(),
                    executor_mode="VERIFIER_REQUIRED",
                    delegation_candidate=False,
                ))
                add_edge(work_node_id, verification_id, "VERIFY_AFTER_DOMAIN_WORK")
                for req_id in req_ids:
                    verify_ids_by_requirement[req_id].append(verification_id)

        integration_ids: dict[str, list[str]] = {item: [] for item in requirements_by_id}
        if request.integration_criteria:
            integration_node_id = _stable_id("integration", request.task_id)
            integration_requirement_ids = tuple(sorted({
                requirement_id
                for criterion in request.integration_criteria
                for requirement_id in criterion.requirement_ids
            }))
            verification_dependencies = tuple(sorted(
                node.node_id for node in nodes
                if node.kind == NodeKind.DOMAIN_VERIFICATION.value
            ))
            nodes.append(TaskGraphNode(
                node_id=integration_node_id,
                kind=NodeKind.INTEGRATION_VERIFICATION.value,
                title="Verify integrated delivery",
                domain_ids=domains,
                package_id=None,
                requirement_ids=integration_requirement_ids,
                acceptance_criterion_ids=tuple(item.criterion_id for item in request.integration_criteria),
                depends_on=verification_dependencies,
                deliverables=("integrated_delivery_verification_report",),
                executor_mode="INTEGRATION_VERIFIER_REQUIRED",
                delegation_candidate=False,
            ))
            for verification_id in verification_dependencies:
                add_edge(verification_id, integration_node_id, "INTEGRATION_AFTER_DOMAIN_VERIFICATION")
            for criterion in request.integration_criteria:
                for requirement_id in criterion.requirement_ids:
                    integration_ids[requirement_id].append(criterion.criterion_id)

        traces = []
        for requirement in request.requirements:
            package_ids = tuple(
                package.package_id for package in request.work_packages
                if requirement.requirement_id in package.requirement_ids
            )
            traces.append(RequirementTrace(
                requirement_id=requirement.requirement_id,
                domain_id=requirement.domain_id,
                package_ids=package_ids,
                work_node_ids=tuple(node_ids_by_requirement[requirement.requirement_id]),
                verification_node_ids=tuple(verify_ids_by_requirement[requirement.requirement_id]),
                integration_criterion_ids=tuple(integration_ids[requirement.requirement_id]),
            ))
        # Dependencies are also reflected on each node for easy downstream consumption.
        incoming_by_node: dict[str, list[str]] = {node.node_id: [] for node in nodes}
        for edge in edges:
            incoming_by_node[edge.target_node_id].append(edge.source_node_id)
        nodes = [
            TaskGraphNode(
                node.node_id, node.kind, node.title, node.domain_ids, node.package_id,
                node.requirement_ids, node.acceptance_criterion_ids,
                tuple(sorted(set(incoming_by_node[node.node_id]))), node.deliverables,
                node.executor_mode, node.delegation_candidate,
            )
            for node in nodes
        ]
        return nodes, edges, traces, delegation

    @staticmethod
    def _delegation_assessment(package: WorkPackage) -> DelegationAssessment:
        evidence = package.delegation_evidence
        if evidence is None:
            return DelegationAssessment(
                package.package_id, False, "SINGLE_EXECUTOR_DEFAULT", "", 0.0, 0.0, (),
                "No delegation evidence was supplied; one executor remains the default.",
            )
        valid = (
            evidence.independence_proven
            and evidence.context_isolatable
            and evidence.contract_defined
            and bool(evidence.measurement_unit.strip())
            and bool(evidence.evidence_refs)
            and evidence.expected_benefit > evidence.estimated_overhead
            and evidence.expected_benefit > 0
            and evidence.estimated_overhead >= 0
        )
        if valid:
            return DelegationAssessment(
                package.package_id, True, "DELEGATION_CANDIDATE_NOT_AUTHORIZED",
                evidence.measurement_unit, evidence.expected_benefit,
                evidence.estimated_overhead, evidence.evidence_refs,
                "Independence, isolatable context, explicit contract and positive measured benefit are documented; runtime authorization is still required.",
            )
        return DelegationAssessment(
            package.package_id, False, "SINGLE_EXECUTOR_REQUIRED",
            evidence.measurement_unit, evidence.expected_benefit,
            evidence.estimated_overhead, evidence.evidence_refs,
            "Delegation gates are incomplete or measured benefit does not exceed overhead.",
        )

    @staticmethod
    def _node_topological_order(
        nodes: Sequence[TaskGraphNode],
        edges: Sequence[TaskGraphEdge],
    ) -> tuple[str, ...]:
        incoming: dict[str, set[str]] = {item.node_id: set() for item in nodes}
        outgoing: dict[str, set[str]] = {item.node_id: set() for item in nodes}
        for edge in edges:
            if edge.source_node_id not in incoming or edge.target_node_id not in incoming:
                raise PlanningError("TaskGraph edge references a missing node.")
            if edge.source_node_id == edge.target_node_id:
                raise PlanningError("TaskGraph cannot contain a self edge.")
            # Multiple reasons may describe the same predecessor relation
            # (e.g. explicit dependency and interface contract). Count it once.
            incoming[edge.target_node_id].add(edge.source_node_id)
            outgoing[edge.source_node_id].add(edge.target_node_id)
        ready = sorted(node_id for node_id, predecessors in incoming.items() if not predecessors)
        order: list[str] = []
        while ready:
            current = ready.pop(0)
            order.append(current)
            for target in sorted(outgoing[current]):
                incoming[target].discard(current)
                if not incoming[target] and target not in order and target not in ready:
                    ready.append(target)
                    ready.sort()
        if len(order) != len(nodes):
            raise PlanningError("Generated TaskGraph is not acyclic.")
        return tuple(order)
