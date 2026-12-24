from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from vika.datasheet.datasheet import Datasheet


@pytest.mark.parametrize("mode,key", [("id", "fldFiles"), ("name", "Files")])
@pytest.mark.parametrize("lookup", ["get", "filter", "all"])
@pytest.mark.parametrize("count", [0, 1, 2])
def test_append_attachment(mode, key, lookup, count):
    api = Mock(api_base="https://example.invalid")
    sheet = Datasheet(api, "dst1", field_key=mode)
    sheet.get_fields = Mock()
    sheet.get_fields.return_value.data.items = [
        SimpleNamespace(id="fldFiles", name="Files")
    ]
    existing = [{"token": str(i)} for i in range(count)]
    stored = list(existing)

    def response(fields):
        data = {"total": 1, "pageNum": 1, "pageSize": 1,
                "records": [{"recordId": "rec1", "fields": fields}]}
        result = Mock(status_code=200)
        result.json.return_value = {
            "code": 200, "success": True, "message": "ok", "data": data
        }
        return result

    def read(url, params):
        # The API defaults to field names when fieldKey is omitted.
        field = "fldFiles" if params.get("fieldKey") == "id" else "Files"
        return response({field: list(stored)} if stored else {})

    def write(url, json):
        assert json["fieldKey"] == mode
        record, = json["records"]
        assert record["recordId"] == "rec1"
        stored[:] = record["fields"][key]
        return response(record["fields"])

    api.request.get.side_effect = read
    api.request.patch.side_effect = write
    if lookup == "get":
        record = sheet.records.get("rec1")
    elif lookup == "filter":
        record = sheet.records.filter(sku="abc").first()
    else:
        record = sheet.records.all().first()

    new_file = {"token": "new"}
    setattr(record, key, (getattr(record, key) or []) + [new_file])
    assert stored == existing + [new_file]
    assert getattr(sheet.records.get("rec1"), key) == stored


def test_explicit_field_key_overrides_datasheet_default():
    api = Mock(api_base="https://example.invalid")
    sheet = Datasheet(api, "dst1", field_key="id")
    response = api.request.get.return_value
    response.status_code = 200
    response.json.return_value = {
        "code": 200, "success": True, "message": "ok",
        "data": {"total": 1, "pageNum": 1, "pageSize": 1, "records": [
            {"recordId": "rec1", "fields": {"Title": "Item", "Count": 2}}
        ]}
    }

    result = sheet.get_records(fieldKey="name")
    assert api.request.get.call_args.kwargs["params"]["fieldKey"] == "name"
    assert result.data.records[0].data == {"Title": "Item", "Count": 2}
