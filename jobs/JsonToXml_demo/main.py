"""Process: JsonToXml_demo
Source: Boomi
Converts a JSON invoice payload into XML and prints it to stdout.
Inputs: embedded JSON invoice payload
Outputs: XML invoice document to stdout

This module reads an invoice payload from the ``INPUT_JSON`` environment
variable, parses it as JSON, maps selected fields into an XML invoice
structure, and writes the resulting XML document to standard output.
"""

import json
import logging
import os
import sys
from xml.etree.ElementTree import Element, SubElement, tostring


logger = logging.getLogger(__name__)

# Environment reads grouped at top per runtime contract
INPUT_JSON: str = os.environ.get(
    "INPUT_JSON",
    '{\n'
    '  "invoiceId": "INV-2024-0042",\n'
    '  "customerName": "Acme Corp",\n'
    '  "invoiceTotal": 1250.00,\n'
    '  "currency": "USD",\n'
    '  "lineItems": [\n'
    '    {"sku": "WIDGET-A", "qty": 10, "unitPrice": 50.00},\n'
    '    {"sku": "GADGET-B", "qty": 5, "unitPrice": 150.00}\n'
    '  ]\n'
    '}'
)


def json_to_xml_demo() -> None:
    """Convert an invoice JSON payload into XML and print it to stdout.

    The function reads the JSON payload from the module-level ``INPUT_JSON``
    value, parses it into a Python dictionary, maps invoice fields into an XML
    tree, serializes the XML as a Unicode string, and writes the result to
    standard output.

    Mapping behavior:

    - ``invoiceId`` -> ``Invoice/InvoiceId`` element text
    - ``customerName`` -> ``Invoice/Customer`` element text
    - ``invoiceTotal`` -> ``Invoice/Total`` element text
    - ``currency`` -> ``Invoice/Total`` ``currency`` attribute
    - ``lineItems`` -> repeated ``Invoice/Lines/Line`` elements with
      ``sku``, ``qty``, and ``unitPrice`` attributes

    Missing values are converted to empty strings during XML generation.

    Raises:
        Exception: Propagates any exception encountered during JSON parsing,
            XML construction, or output writing after logging the error.
    """
    try:
        logger.info("Starting process JsonToXml_demo")

        # Boomi shape: Start [start]
        input_json = INPUT_JSON

        # Boomi shape: Parse JSON string to dict [dataProcess]
        logger.info("Parsing JSON input")
        invoice_data = json.loads(input_json)

        # Boomi shape: Convert dict to XML [map]
        logger.info("Mapping parsed JSON to XML structure")
        invoice_element = Element("Invoice")

        invoice_id_element = SubElement(invoice_element, "InvoiceId")
        invoice_id_element.text = str(invoice_data.get("invoiceId", ""))

        customer_element = SubElement(invoice_element, "Customer")
        customer_element.text = str(invoice_data.get("customerName", ""))

        total_element = SubElement(invoice_element, "Total")
        total_element.text = str(invoice_data.get("invoiceTotal", ""))
        # Map currency to XML attribute on Total element
        total_element.set("currency", str(invoice_data.get("currency", "")))

        lines_element = SubElement(invoice_element, "Lines")
        for line_item in invoice_data.get("lineItems", []):
            # Each line item becomes a Line element with mapped attributes
            line_element = SubElement(lines_element, "Line")
            line_element.set("sku", str(line_item.get("sku", "")))
            line_element.set("qty", str(line_item.get("qty", "")))
            line_element.set("unitPrice", str(line_item.get("unitPrice", "")))

        xml_output = tostring(invoice_element, encoding="unicode")

        # Boomi shape: Print XML to stdout [stop]
        logger.info("Printing XML output to stdout")
        sys.stdout.write(xml_output + "\n")

        logger.info("Completed process JsonToXml_demo")
    except Exception as exc:
        logger.error("Error in process JsonToXml_demo", exc_info=exc)
        raise


def JsonToXml_demo() -> None:
    """Invoke the main JSON-to-XML demo process.

    This wrapper preserves the process-style naming convention used by the
    source integration flow while delegating execution to
    :func:`json_to_xml_demo`.

    Raises:
        Exception: Propagates any exception raised by :func:`json_to_xml_demo`.
    """
    json_to_xml_demo()


if __name__ == "__main__":
    json_to_xml_demo()