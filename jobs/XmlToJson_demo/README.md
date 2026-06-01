# XmlToJson_demo Module Reference

## Purpose

`XmlToJson_demo` is a small Talend-style integration demo that converts shipment notification XML into a JSON array. It is designed to model a simple ETL flow:

- read XML input from an environment variable,
- parse shipment records,
- map XML fields to JSON keys,
- print the transformed output to stdout.

The module is intentionally compact and suitable for demonstration and test scenarios.

## Data Flow

The process follows these stages:

1. **Start shape**
   - Reads the XML payload from the module-level `shipment_notifications_xml` value.
   - That value is sourced from the `SHIPMENT_NOTIFICATIONS_XML` environment variable, or from a built-in sample XML document if the variable is not set.

2. **DataProcess shape**
   - Parses the XML string with `lxml.etree.fromstring()`.
   - Selects all `Shipment` elements using `.findall(".//Shipment")`.

3. **Map shape**
   - Converts each `Shipment` element into a Python dictionary with camelCase JSON keys.
   - Extracted fields:
     - `ShipmentId` → `shipmentId`
     - `OrderId` → `orderId`
     - `CarrierCode` → `carrierCode`
     - `TrackingNumber` → `trackingNumber`
     - `Status` → `status`
     - `EstimatedDelivery` → `estimatedDelivery`

4. **Stop shape**
   - Serializes the list of shipment dictionaries with `json.dumps(..., indent=2)`.
   - Prints the JSON array to standard output.

5. **Error handling**
   - Any exception is logged with stack trace information and then re-raised.

## Function Reference

| Name | Signature | Description |
|---|---|---|
| `xml_to_json_demo` | `() -> None` | Executes the end-to-end XML-to-JSON transformation and prints the result to stdout. |

## Module-Level Configuration

### Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `SHIPMENT_NOTIFICATIONS_XML` | No | Built-in sample XML | XML payload containing one or more `Shipment` elements. |

## Logging

The module configures logging at import time using:

- `logging.basicConfig(level=logging.INFO)`

It emits informational messages for each processing stage and logs errors with exception context.

## Input and Output

### Input

A string containing XML in this general structure:

```xml
<ShipmentNotifications>
  <Shipment>
    <ShipmentId>...</ShipmentId>
    <OrderId>...</OrderId>
    <CarrierCode>...</CarrierCode>
    <TrackingNumber>...</TrackingNumber>
    <Status>...</Status>
    <EstimatedDelivery>...</EstimatedDelivery>
  </Shipment>
</ShipmentNotifications>
```

### Output

A JSON array printed to stdout, for example:

```json
[
  {
    "shipmentId": "SHP-88901",
    "orderId": "ORD-2024-0042",
    "carrierCode": "FEDEX",
    "trackingNumber": "7489203847561",
    "status": "IN_TRANSIT",
    "estimatedDelivery": "2024-12-20"
  }
]
```

## Usage Example

### Run with built-in sample data

```python
from xml_to_json_demo import xml_to_json_demo

xml_to_json_demo()
```

### Run with environment-supplied XML

```bash
export SHIPMENT_NOTIFICATIONS_XML='<ShipmentNotifications><Shipment><ShipmentId>SHP-1</ShipmentId><OrderId>ORD-1</OrderId><CarrierCode>UPS</CarrierCode><TrackingNumber>123</TrackingNumber><Status>DELIVERED</Status><EstimatedDelivery>2024-12-18</EstimatedDelivery></Shipment></ShipmentNotifications>'
python xml_to_json_demo.py
```

## Notes

- The module is demo-oriented and prints directly to stdout rather than returning structured data.
- XML parsing is performed directly on environment-supplied input using `lxml.etree.fromstring()`. For production use, consider a hardened parser configuration and stronger input validation.
- Missing XML child elements are mapped as `None` because `findtext()` returns `None` when an element is absent.
