"""The parts of Kubernetes objects the cluster-verify scripts read, as pydantic models.

Only the fields used are declared; everything else kubectl prints is ignored.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, populate_by_name=True)


class HttpGet(_Model):
    path: str = "/"
    port: int | str


class Probe(_Model):
    http_get: HttpGet | None = Field(None, alias="httpGet")


class ContainerPort(_Model):
    name: str | None = None
    container_port: int = Field(alias="containerPort")


class Resources(_Model):
    requests: dict[str, str] = Field(default_factory=dict)
    limits: dict[str, str] = Field(default_factory=dict)


class Container(_Model):
    name: str
    image: str = ""
    ports: tuple[ContainerPort, ...] = ()
    resources: Resources = Resources()
    liveness: Probe | None = Field(None, alias="livenessProbe")
    readiness: Probe | None = Field(None, alias="readinessProbe")
    startup: Probe | None = Field(None, alias="startupProbe")

    def http_probes(self) -> list[tuple[str, int]]:
        """``(path, port)`` of each httpGet probe, a named port resolved to its number."""
        found: list[tuple[str, int]] = []
        for probe in (self.startup, self.readiness, self.liveness):
            if probe is None or probe.http_get is None:
                continue
            port = probe.http_get.port
            if isinstance(port, str):
                named = next((p.container_port for p in self.ports if p.name == port), None)
                if named is None:
                    continue
                port = named
            found.append((probe.http_get.path, port))
        return found


class PodSpec(_Model):
    node_name: str | None = Field(None, alias="nodeName")
    containers: tuple[Container, ...] = ()
    init_containers: tuple[Container, ...] = Field((), alias="initContainers")


class Metadata(_Model):
    name: str
    namespace: str | None = None
    generation: int = 0
    deletion_timestamp: str | None = Field(None, alias="deletionTimestamp")


class Condition(_Model):
    type: str
    status: str
    reason: str | None = None


class Terminated(_Model):
    reason: str | None = None
    exit_code: int | None = Field(None, alias="exitCode")
    finished_at: str | None = Field(None, alias="finishedAt")


class LastState(_Model):
    terminated: Terminated | None = None


class ContainerStatus(_Model):
    name: str
    ready: bool = False
    restart_count: int = Field(0, alias="restartCount")
    image: str = ""
    image_id: str = Field("", alias="imageID")
    last_state: LastState = Field(LastState(), alias="lastState")


class PodStatus(_Model):
    phase: str = ""
    conditions: tuple[Condition, ...] = ()
    container_statuses: tuple[ContainerStatus, ...] = Field((), alias="containerStatuses")


class Pod(_Model):
    metadata: Metadata
    spec: PodSpec = PodSpec()
    status: PodStatus = PodStatus()

    @property
    def terminating(self) -> bool:
        return self.metadata.deletion_timestamp is not None

    @property
    def ready(self) -> bool:
        return any(c.type == "Ready" and c.status == "True" for c in self.status.conditions)

    def container(self, name: str) -> Container | None:
        return next((c for c in self.spec.containers if c.name == name), None)

    def container_status(self, name: str) -> ContainerStatus | None:
        return next((c for c in self.status.container_statuses if c.name == name), None)


class PodList(_Model):
    items: tuple[Pod, ...] = ()


class Selector(_Model):
    match_labels: dict[str, str] = Field(default_factory=dict, alias="matchLabels")

    def as_argument(self) -> str:
        return ",".join(f"{key}={value}" for key, value in sorted(self.match_labels.items()))


class PodTemplate(_Model):
    spec: PodSpec = PodSpec()


class WorkloadSpec(_Model):
    replicas: int | None = None
    selector: Selector = Selector()
    template: PodTemplate = PodTemplate()


class WorkloadStatus(_Model):
    observed_generation: int = Field(0, alias="observedGeneration")
    replicas: int = 0
    updated_replicas: int = Field(0, alias="updatedReplicas")
    ready_replicas: int = Field(0, alias="readyReplicas")
    available_replicas: int = Field(0, alias="availableReplicas")
    current_revision: str | None = Field(None, alias="currentRevision")
    update_revision: str | None = Field(None, alias="updateRevision")
    desired_number_scheduled: int = Field(0, alias="desiredNumberScheduled")
    updated_number_scheduled: int = Field(0, alias="updatedNumberScheduled")
    number_ready: int = Field(0, alias="numberReady")
    number_available: int = Field(0, alias="numberAvailable")


class KubeWorkload(_Model):
    """A Deployment, StatefulSet or DaemonSet."""

    kind: str = ""
    metadata: Metadata
    spec: WorkloadSpec = WorkloadSpec()
    status: WorkloadStatus = WorkloadStatus()

    def container(self, name: str) -> Container | None:
        return next((c for c in self.spec.template.spec.containers if c.name == name), None)

    def rollout(self) -> tuple[bool, str]:
        """Whether the rollout finished, with the numbers that say so."""
        status = self.status
        if status.observed_generation < self.metadata.generation:
            return False, "the controller has not observed the latest spec"
        if self.kind == "DaemonSet":
            want = status.desired_number_scheduled
            done = (
                status.updated_number_scheduled == want
                and status.number_available == want
                and status.number_ready == want
            )
            return (
                done,
                f"{status.updated_number_scheduled}/{want} updated, {status.number_ready} ready",
            )
        want = self.spec.replicas if self.spec.replicas is not None else 1
        done = (
            status.updated_replicas == want
            and status.ready_replicas == want
            and status.replicas == want
            and (self.kind == "StatefulSet" or status.available_replicas == want)
            and (self.kind != "StatefulSet" or status.current_revision == status.update_revision)
        )
        return done, (
            f"{status.updated_replicas}/{want} updated, {status.ready_replicas} ready, "
            f"{status.replicas} total"
        )


class HelmInfo(_Model):
    status: str = ""
    last_deployed: str | None = None
    description: str = ""


class HelmChartMetadata(_Model):
    name: str = ""
    version: str = ""
    app_version: str | None = Field(None, alias="appVersion")


class HelmChart(_Model):
    metadata: HelmChartMetadata = HelmChartMetadata()


class HelmRelease(_Model):
    name: str
    version: int
    info: HelmInfo = HelmInfo()
    chart: HelmChart = HelmChart()
