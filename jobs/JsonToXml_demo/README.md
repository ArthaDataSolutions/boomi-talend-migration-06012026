# JsonToXml_demo Module Reference

## Purpose

`JsonToXml_demo` is a small runtime-oriented transformation module that converts an invoice represented as JSON into an XML document and writes the XML to standard output. It is designed to mirror a simple integration flow migrated from Boomi, with environment-driven input and straightforward field mapping.

## Data Flow

1. **Read input**
   - The module reads the `INPUT_JSON` environment variable at import time.
   - If the variable is not set, it falls back to an embedded sample invoice payload.

2. **Parse JSON**
   - The `json_to_xml_demo()` function parses the JSON string into a Python dictionary using `json.loads()`.

3. **Map to XML**
   - A root `<Invoice>` element is created.
   - Scalar invoice fields are mapped to child elements.
   - Currency is stored as an attribute on the `<Total>` element.
   - Each item in `lineItems` becomes a `<Line>` element under `<Lines>`.

4. **Serialize XML**
   - The XML tree is serialized to a Unicode string using `xml.etree.ElementTree.tostring()`.

5. **Write output**
   - The XML string is written to `stdout`, followed by a newline.

6. **Log lifecycle events**
   - Informational log messages are emitted at start, parse, map, output, and completion stages.
   - Errors are logged with exception details and then re-raised.

## Function Reference

| Name | Signature | Description |
|---|---|---|
| `json_to_xml_demo` | `() -> None` | Main process function that parses invoice JSON, builds XML, and prints it to stdout. |
| `JsonToXml_demo` | `() -> None` | Wrapper function preserving the original process-style naming convention and delegating to `json_to_xml_demo()`. |

## XML Mapping

The module applies the following field mappings:

| JSON Field | XML Output |
|---|---|
| `invoiceId` | `<Invoice><InvoiceId>...</InvoiceId></Invoice>` |
| `customerName` | `<Invoice><Customer>...</Customer></Invoice>` |
| `invoiceTotal` | `<Invoice><Total>...</Total></Invoice>` |
| `currency` | `<Total currency="...">` |
| `lineItems[].sku` | `<Line sku="..." />` |
| `lineItems[].qty` | `<Line qty="..." />` |
| `lineItems[].unitPrice` | `<Line unitPrice="..." />` |

Example output shape:

```xml
<Invoice>
  <InvoiceId>INV-2024-0042</InvoiceId>
  <Customer>Acme Corp</Customer>
  <Total currency="USD">1250.0</Total>
  <Lines>
    <Line sku="WIDGET-A" qty="10" unitPrice="50.0" />
    <Line sku="GADGET-B" qty="5" unitPrice="150.0" />
  </Lines>
</Invoice>
```

Note that the actual serialized output is emitted as a compact single-line XML string by `ElementTree`.

## Configuration and Environment Variables

### `INPUT_JSON`

- **Required:** No
- **Default:** Embedded sample invoice JSON
- **Purpose:** Supplies the invoice payload to transform

Example:

```bash
export INPUT_JSON='{
  "invoiceId": "INV-1001",
  "customerName": "Example Co",
  "invoiceTotal": 99.95,
  "currency": "USD",
  "lineItems": [
    {"sku": "ABC-1", "qty": 1, "unitPrice": 99.95}
  ]
}'
```

## Logging

The module uses the standard library `logging` package with a module-level logger:

- `Starting process JsonToXml_demo`
- `Parsing JSON input`
- `Mapping parsed JSON to XML structure`
- `Printing XML output to stdout`
- `Completed process JsonToXml_demo`
- `Error in process JsonToXml_demo` on failure

Logging configuration is not defined in the module and should be provided by the host application or runtime.

## Error Handling

The main function wraps execution in a `try/except` block:

- Any exception during parsing, mapping, serialization, or output is logged.
- The original exception is re-raised after logging.

Common failure scenarios include:

- Invalid JSON in `INPUT_JSON`
- Unexpected data types in `lineItems`
- Output stream write failures

## Usage Example

### Run as a script

```bash
python json_to_xml_demo.py
```

### Run with custom input

```bash
export INPUT_JSON='{
  "invoiceId": "INV-2002",
  "customerName": "Northwind",
  "invoiceTotal": 450.5,
  "currency": "EUR",
  "lineItems": [
    {"sku": "PART-1", "qty": 2, "unitPrice": 100.25},
    {"sku": "PART-2", "qty": 1, "unitPrice": 250.0}
  ]
}'
python json_to_xml_demo.py
```

### Import and call programmatically

```python
import os
import importlib

os.environ["INPUT_JSON"] = '{"invoiceId": "INV-1", "customerName": "Acme", "invoiceTotal": 10, "currency": "USD", "lineItems": []}'

import json_to_xml_demo
importlib.reload(json_to_xml_demo)  # Ensures INPUT_JSON is re-read at import time
json_to_xml_demo.json_to_xml_demo()
```

## Notes for Maintainers

- `INPUT_JSON` is read at module import time, not at function call time.
- The wrapper `JsonToXml_demo()` exists for compatibility with the original process naming.
- The implementation intentionally performs minimal validation and converts missing values to empty strings during XML generation.
- The module writes directly to `sys.stdout` rather than returning the XML string.
