import importlib
import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest


MODULE_NAME = "JsonToXml_demo"


def _load_module_with_input_json(input_json=None):
    """Import or reload the target module with a controlled INPUT_JSON environment value."""
    if input_json is None:
        os.environ.pop("INPUT_JSON", None)
    else:
        os.environ["INPUT_JSON"] = input_json

    if MODULE_NAME in sys.modules:
        return importlib.reload(sys.modules[MODULE_NAME])
    return importlib.import_module(MODULE_NAME)


@pytest.fixture
def module_default_env():
    """Load the module using its default embedded JSON payload."""
    return _load_module_with_input_json(None)


@pytest.fixture
def sample_invoice_json():
    """Provide a representative invoice JSON payload for tests."""
    return json.dumps(
        {
            "invoiceId": "INV-1001",
            "customerName": "Test Customer",
            "invoiceTotal": 99.95,
            "currency": "EUR",
            "lineItems": [
                {"sku": "SKU-1", "qty": 2, "unitPrice": 10.5},
                {"sku": "SKU-2", "qty": 3, "unitPrice": 26.15},
            ],
        }
    )


@pytest.fixture
def module_with_sample_json(sample_invoice_json):
    """Load the module with a custom sample invoice payload."""
    return _load_module_with_input_json(sample_invoice_json)


def test_json_to_xml_demo_writes_expected_xml_for_valid_input(module_with_sample_json):
    """It should convert a valid JSON invoice into the expected XML and write it to stdout."""
    expected_xml = (
        '<Invoice>'
        '<InvoiceId>INV-1001</InvoiceId>'
        '<Customer>Test Customer</Customer>'
        '<Total currency="EUR">99.95</Total>'
        '<Lines>'
        '<Line sku="SKU-1" qty="2" unitPrice="10.5" />'
        '<Line sku="SKU-2" qty="3" unitPrice="26.15" />'
        '</Lines>'
        '</Invoice>\n'
    )

    with patch.object(module_with_sample_json.sys.stdout, "write") as mock_write:
        module_with_sample_json.json_to_xml_demo()

    mock_write.assert_called_once_with(expected_xml)


def test_json_to_xml_demo_uses_default_embedded_json_when_env_not_set(module_default_env):
    """It should use the module's embedded default JSON when INPUT_JSON is not provided."""
    with patch.object(module_default_env.sys.stdout, "write") as mock_write:
        module_default_env.json_to_xml_demo()

    written_xml = mock_write.call_args[0][0]
    assert "<InvoiceId>INV-2024-0042</InvoiceId>" in written_xml
    assert "<Customer>Acme Corp</Customer>" in written_xml
    assert '<Total currency="USD">1250.0</Total>' in written_xml
    assert 'sku="WIDGET-A"' in written_xml
    assert 'sku="GADGET-B"' in written_xml
    assert written_xml.endswith("\n")


def test_json_to_xml_demo_handles_missing_optional_fields_with_empty_values():
    """It should emit empty XML text and attributes when optional JSON fields are missing."""
    module = _load_module_with_input_json(json.dumps({}))

    with patch.object(module.sys.stdout, "write") as mock_write:
        module.json_to_xml_demo()

    written_xml = mock_write.call_args[0][0]
    assert "<InvoiceId />" in written_xml or "<InvoiceId></InvoiceId>" in written_xml
    assert "<Customer />" in written_xml or "<Customer></Customer>" in written_xml
    assert '<Total currency="" />' in written_xml or '<Total currency=""></Total>' in written_xml
    assert "<Lines />" in written_xml or "<Lines></Lines>" in written_xml


def test_json_to_xml_demo_handles_empty_line_items_list():
    """It should create an empty Lines element when lineItems is an empty list."""
    payload = json.dumps(
        {
            "invoiceId": "INV-EMPTY",
            "customerName": "No Lines Inc",
            "invoiceTotal": 0,
            "currency": "USD",
            "lineItems": [],
        }
    )
    module = _load_module_with_input_json(payload)

    with patch.object(module.sys.stdout, "write") as mock_write:
        module.json_to_xml_demo()

    written_xml = mock_write.call_args[0][0]
    assert "<InvoiceId>INV-EMPTY</InvoiceId>" in written_xml
    assert "<Lines />" in written_xml or "<Lines></Lines>" in written_xml
    assert "<Line " not in written_xml


def test_json_to_xml_demo_converts_non_string_values_to_strings():
    """It should stringify numeric and null-like values when mapping JSON fields to XML."""
    payload = json.dumps(
        {
            "invoiceId": 12345,
            "customerName": None,
            "invoiceTotal": 10,
            "currency": None,
            "lineItems": [{"sku": None, "qty": 7, "unitPrice": 3}],
        }
    )
    module = _load_module_with_input_json(payload)

    with patch.object(module.sys.stdout, "write") as mock_write:
        module.json_to_xml_demo()

    written_xml = mock_write.call_args[0][0]
    assert "<InvoiceId>12345</InvoiceId>" in written_xml
    assert "<Customer>None</Customer>" in written_xml
    assert '<Total currency="None">10</Total>' in written_xml
    assert 'sku="None"' in written_xml
    assert 'qty="7"' in written_xml
    assert 'unitPrice="3"' in written_xml


def test_json_to_xml_demo_logs_progress_messages_on_success(module_with_sample_json):
    """It should log start, parsing, mapping, printing, and completion messages during successful execution."""
    with patch.object(module_with_sample_json, "logger") as mock_logger, patch.object(
        module_with_sample_json.sys.stdout, "write"
    ):
        module_with_sample_json.json_to_xml_demo()

    info_messages = [call.args[0] for call in mock_logger.info.call_args_list]
    assert "Starting process JsonToXml_demo" in info_messages
    assert "Parsing JSON input" in info_messages
    assert "Mapping parsed JSON to XML structure" in info_messages
    assert "Printing XML output to stdout" in info_messages
    assert "Completed process JsonToXml_demo" in info_messages
    mock_logger.error.assert_not_called()


def test_json_to_xml_demo_raises_and_logs_error_for_invalid_json():
    """It should log an error and re-raise when the input JSON is malformed."""
    module = _load_module_with_input_json("{invalid json")

    with patch.object(module, "logger") as mock_logger, patch.object(module.sys.stdout, "write") as mock_write:
        with pytest.raises(json.JSONDecodeError):
            module.json_to_xml_demo()

    mock_write.assert_not_called()
    mock_logger.error.assert_called_once()
    assert mock_logger.error.call_args[0][0] == "Error in process JsonToXml_demo"
    assert isinstance(mock_logger.error.call_args.kwargs.get("exc_info"), Exception)


def test_json_to_xml_demo_raises_and_logs_error_when_stdout_write_fails(module_with_sample_json):
    """It should log an error and re-raise when writing XML to stdout fails."""
    with patch.object(module_with_sample_json, "logger") as mock_logger, patch.object(
        module_with_sample_json.sys.stdout,
        "write",
        side_effect=OSError("stdout unavailable"),
    ):
        with pytest.raises(OSError, match="stdout unavailable"):
            module_with_sample_json.json_to_xml_demo()

    mock_logger.error.assert_called_once()
    assert mock_logger.error.call_args[0][0] == "Error in process JsonToXml_demo"


def test_jsontoxml_demo_wrapper_calls_json_to_xml_demo(module_with_sample_json):
    """The public wrapper function should delegate execution to json_to_xml_demo."""
    with patch.object(module_with_sample_json, "json_to_xml_demo") as mock_inner:
        module_with_sample_json.JsonToXml_demo()

    mock_inner.assert_called_once_with()
