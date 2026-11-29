from fieldservice_ocr.models import WorkOrder
from fieldservice_ocr.service import index_work_order


class FakeClient:
    def __init__(self) -> None:
        self.calls = []

    def post(self, path, body):
        self.calls.append((path, body))
        if path == "/v1/pdf/ocr":
            return {"text": "Replace compressor belt. Return Friday."}
        return {"matches": []}


def test_dispatched_order_is_indexed_with_follow_up_metadata():
    client = FakeClient()
    order = WorkOrder("WO-7", "dispatched", "tech-4", "Return Friday.")
    result = index_work_order(client, b"scan", order, lambda text: [0.25, 0.75])

    assert result.text.startswith("Replace compressor")
    path, body = client.calls[1]
    assert path == "/v1/vector/upsert"
    assert body["vectors"][0]["id"] == "WO-7"
    assert body["vectors"][0]["metadata"]["dispatch_status"] == "dispatched"
    assert body["vectors"][0]["metadata"]["follow_up"] == "Return Friday."
