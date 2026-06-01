import importlib.util
import pathlib
import sys
from unittest.mock import patch

import pytest
from lxml import etree


MODULE_NAME = "xml_to_json_demo_module_under_test"


def _load_module():
    """Load the target module from the provided source file path or fallback locations."""
    candidate_paths = []

    if len(sys.argv) > 1:
        arg_path = pathlib.Path(sys.argv[1])
        if arg_path.suffix == ".py" and arg_path.exists():
            candidate_paths.append(arg_path)

    candidate_paths.extend(
        [
            pathlib.Path("main.py"),
            pathlib.Path("app.py"),
            pathlib.Path("xml_to_json_demo.py"),
            pathlib.Path("XmlToJson_demo.py"),
            pathlib.Path("solution.py"),
        ]
    )

    for path in candidate_paths:
        if path.exists():
            spec = importlib.util.spec_from_file_location(MODULE_NAME, path)
            module = importlib.util.module_from_spec(spec)
            assert spec.loader is not None
            spec.loader.exec_module(module)
            return module

    pytest.fail(
        "Could not locate the code under test. Expected one of: main.py, app.py, "
        "xml_to_json_demo.py, XmlToJson_demo.py, or solution.py."
    )


@pytest.fixture(scope="module")
def module_under_test():
    """Provide the imported module under test."""
    return _load_module()


def test_xml_to_json_demo_happy_path_prints_expected_json(module_under_test, capsys):
    """It should convert the default shipment XML into the expected JSON array and print it."""
    module_under_test.shipment_notifications_xml = """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-88901</ShipmentId>
    <OrderId>ORD-2024-0042</OrderId>
    <CarrierCode>FEDEX</CarrierCode>
    <TrackingNumber>7489203847561</TrackingNumber>
    <Status>IN_TRANSIT</Status>
    <EstimatedDelivery>2024-12-20</EstimatedDelivery>
  </Shipment>
  <Shipment>
    <ShipmentId>SHP-88902</ShipmentId>
    <OrderId>ORD-2024-0043</OrderId>
    <CarrierCode>UPS</CarrierCode>
    <TrackingNumber>1Z999AA10123456784</TrackingNumber>
    <Status>DELIVERED</Status>
    <EstimatedDelivery>2024-12-18</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>"""

    module_under_test.xml_to_json_demo()

    captured = capsys.readouterr()
    expected = [
        {
            "shipmentId": "SHP-88901",
            "orderId": "ORD-2024-0042",
            "carrierCode": "FEDEX",
            "trackingNumber": "7489203847561",
            "status": "IN_TRANSIT",
            "estimatedDelivery": "2024-12-20",
        },
        {
            "shipmentId": "SHP-88902",
            "orderId": "ORD-2024-0043",
            "carrierCode": "UPS",
            "trackingNumber": "1Z999AA10123456784",
            "status": "DELIVERED",
            "estimatedDelivery": "2024-12-18",
        },
    ]
    import json
    assert json.loads(captured.out) == expected


def test_xml_to_json_demo_with_empty_root_prints_empty_json_array(module_under_test, capsys):
    """It should print an empty JSON array when no Shipment elements are present."""
    module_under_test.shipment_notifications_xml = "<ShipmentNotifications></ShipmentNotifications>"

    module_under_test.xml_to_json_demo()

    captured = capsys.readouterr()
    import json
    assert json.loads(captured.out) == []


def test_xml_to_json_demo_with_missing_fields_outputs_null_values(module_under_test, capsys):
    """It should map missing XML child elements to JSON null values."""
    module_under_test.shipment_notifications_xml = """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-10001</ShipmentId>
    <OrderId>ORD-10001</OrderId>
  </Shipment>
</ShipmentNotifications>"""

    module_under_test.xml_to_json_demo()

    captured = capsys.readouterr()
    import json
    assert json.loads(captured.out) == [
        {
            "shipmentId": "SHP-10001",
            "orderId": "ORD-10001",
            "carrierCode": None,
            "trackingNumber": None,
            "status": None,
            "estimatedDelivery": None,
        }
    ]


def test_xml_to_json_demo_with_invalid_xml_logs_and_raises(module_under_test):
    """It should log an error and re-raise when the XML input is malformed."""
    module_under_test.shipment_notifications_xml = "<ShipmentNotifications><Shipment></ShipmentNotifications>"

    with patch.object(module_under_test.logger, "error") as mock_error:
        with pytest.raises(etree.XMLSyntaxError):
            module_under_test.xml_to_json_demo()

    mock_error.assert_called_once()
    assert "Error in process XmlToJson_demo" in mock_error.call_args.args[0]


def test_xml_to_json_demo_when_json_dumps_fails_logs_and_raises(module_under_test):
    """It should log an error and re-raise when JSON serialization fails."""
    module_under_test.shipment_notifications_xml = """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-20001</ShipmentId>
    <OrderId>ORD-20001</OrderId>
    <CarrierCode>DHL</CarrierCode>
    <TrackingNumber>TRACK-1</TrackingNumber>
    <Status>PENDING</Status>
    <EstimatedDelivery>2025-01-01</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>"""

    with patch.object(module_under_test.json, "dumps", side_effect=TypeError("serialization failed")):
        with patch.object(module_under_test.logger, "error") as mock_error:
            with pytest.raises(TypeError, match="serialization failed"):
                module_under_test.xml_to_json_demo()

    mock_error.assert_called_once()
    assert "Error in process XmlToJson_demo" in mock_error.call_args.args[0]


def test_xml_to_json_demo_logs_start_and_completion_messages(module_under_test, caplog, capsys):
    """It should emit informative log messages during successful execution."""
    module_under_test.shipment_notifications_xml = """<ShipmentNotifications>
  <Shipment>
    <ShipmentId>SHP-30001</ShipmentId>
    <OrderId>ORD-30001</OrderId>
    <CarrierCode>USPS</CarrierCode>
    <TrackingNumber>9400</TrackingNumber>
    <Status>SHIPPED</Status>
    <EstimatedDelivery>2025-02-02</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>"""

    with caplog.at_level("INFO"):
        module_under_test.xml_to_json_demo()

    _ = capsys.readouterr()
    messages = [record.getMessage() for record in caplog.records]
    assert "Starting process XmlToJson_demo" in messages
    assert "Start shape: loading XML input" in messages
    assert "DataProcess shape: parsing XML and splitting Shipment elements" in messages
    assert "Map shape: converting Shipment elements to JSON objects" in messages
    assert "Stop shape: printing JSON array to stdout" in messages
    assert "Completed process XmlToJson_demo" in messages
