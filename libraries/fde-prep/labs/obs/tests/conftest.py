import pytest
from opentelemetry.sdk._logs.export import InMemoryLogRecordExporter
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from shipwatch.agent import ShipmentAssistant
from shipwatch.clock import SimClock
from shipwatch.llms import FakeLLM
from shipwatch.telemetry import setup_telemetry, span_to_dict

T0 = 1_795_000_000 * 10**9   # a fixed simulated start time


class Rig:
    """Telemetry wired to in-memory exporters + a simulated clock, per test."""

    def __init__(self, fault=None, **kw):
        self.spans_exp = InMemorySpanExporter()
        self.metrics = InMemoryMetricReader()
        self.logs = InMemoryLogRecordExporter()
        self.clock = SimClock(T0)
        self.tel = setup_telemetry(span_exporters=[self.spans_exp], metric_readers=[self.metrics],
                                   log_exporters=[self.logs], clock=self.clock, **kw)
        self.llm = FakeLLM(clock=self.clock, fault=fault)
        self.agent = ShipmentAssistant(self.llm, self.tel)

    def spans(self) -> list[dict]:
        return [span_to_dict(s) for s in self.spans_exp.get_finished_spans()]

    def by_name(self, name: str) -> list[dict]:
        return [s for s in self.spans() if s["name"] == name]

    def metric_points(self, name: str):
        data = self.metrics.get_metrics_data()
        for rm in data.resource_metrics:
            for sm in rm.scope_metrics:
                for m in sm.metrics:
                    if m.name == name:
                        return m, list(m.data.data_points)
        return None, []


@pytest.fixture
def rig():
    return Rig()


@pytest.fixture
def rig_factory():
    return Rig
