"""Process: XmlToJson_demo
Source: Boomi
Converts embedded shipment XML into a JSON array.
Inputs: XML string from start shape
Outputs: JSON printed to stdout

This module demonstrates a simple ETL-style flow that reads shipment
notification XML from an environment variable, parses ``Shipment`` elements,
maps each element into a JSON-compatible dictionary, and prints the resulting
JSON array to standard output.

Environment Variables:
    SHIPMENT_NOTIFICATIONS_XML: Optional XML payload to parse. If not provided,
        a built-in sample shipment notification document is used.
"""

import json
import logging
import os
from typing import Any, Dict, List
from lxml import etree

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

shipment_notifications_xml: str = os.environ.get(
    "SHIPMENT_NOTIFICATIONS_XML",
    """<ShipmentNotifications>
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
</ShipmentNotifications>""",
)


def xml_to_json_demo() -> None:
    """Run the XmlToJson_demo process.

    This function executes a small integration-style pipeline:

    1. Loads shipment notification XML from the module-level input string.
    2. Parses the XML document into an element tree.
    3. Finds all ``Shipment`` elements.
    4. Maps each shipment element into a JSON-serializable dictionary.
    5. Prints the resulting JSON array to standard output.

    The function logs progress at each logical processing stage and logs any
    exception before re-raising it.

    Raises:
        Exception: Re-raises any exception encountered during XML parsing,
            transformation, or output.
    """
    try:
        logger.info("Starting process XmlToJson_demo")

        logger.info("Start shape: loading XML input")
        input_xml = shipment_notifications_xml

        logger.info("DataProcess shape: parsing XML and splitting Shipment elements")
        root = etree.fromstring(input_xml.encode("utf-8"))
        shipment_elements = root.findall(".//Shipment")

        logger.info("Map shape: converting Shipment elements to JSON objects")
        shipments_json: List[Dict[str, Any]] = []

        for shipment_element in shipment_elements:
            # Map transformation from XML element names to target JSON field names.
            shipment_record: Dict[str, Any] = {
                "shipmentId": shipment_element.findtext("ShipmentId"),
                "orderId": shipment_element.findtext("OrderId"),
                "carrierCode": shipment_element.findtext("CarrierCode"),
                "trackingNumber": shipment_element.findtext("TrackingNumber"),
                "status": shipment_element.findtext("Status"),
                "estimatedDelivery": shipment_element.findtext("EstimatedDelivery"),
            }
            shipments_json.append(shipment_record)

        logger.info("Stop shape: printing JSON array to stdout")
        print(json.dumps(shipments_json, indent=2))
        logger.info("Completed process XmlToJson_demo")

    except Exception as exc:
        logger.error("Error in process XmlToJson_demo", exc_info=exc)
        raise


if __name__ == "__main__":
    xml_to_json_demo()