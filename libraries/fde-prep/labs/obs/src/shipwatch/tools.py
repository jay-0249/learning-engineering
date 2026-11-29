"""The assistant's three tools. Each returns a dict; failures raise ToolError."""
import itertools

from .data import PORTS, SHIPMENTS


class ToolError(Exception):
    def __init__(self, error_type: str, message: str):
        super().__init__(message)
        self.error_type = error_type   # low-cardinality value for error.type


_ticket_ids = itertools.count(5001)


def track_shipment(tracking_id: str) -> dict:
    rec = SHIPMENTS.get(tracking_id.upper())
    if rec is None:
        raise ToolError("tracking_id_not_found", f"no shipment {tracking_id}")
    return {"tracking_id": tracking_id.upper(), **rec}


def port_status(port_code: str) -> dict:
    rec = PORTS.get(port_code.upper())
    if rec is None:
        raise ToolError("unknown_port", f"no port {port_code}")
    return {"port_code": port_code.upper(), **rec}


def open_ticket(tracking_id: str, reason: str) -> dict:
    if tracking_id.upper() not in SHIPMENTS:
        raise ToolError("tracking_id_not_found", f"no shipment {tracking_id}")
    return {"ticket_id": f"T-{next(_ticket_ids)}", "tracking_id": tracking_id.upper(),
            "reason": reason[:200], "sla_hours": 4}


TOOLS = {
    "track_shipment": (track_shipment, "Look up status, ETA and last scan for a tracking number."),
    "port_status": (port_status, "Congestion and average waiting time at a port (UN/LOCODE)."),
    "open_ticket": (open_ticket, "Open a support ticket for a shipment with a short reason."),
}
# simulated latency (seconds, median) used only by the load generator
TOOL_LATENCY_S = {"track_shipment": 0.045, "port_status": 0.12, "open_ticket": 0.21}
