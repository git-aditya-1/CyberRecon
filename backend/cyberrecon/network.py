import shutil
import subprocess
import xml.etree.ElementTree as ET


def parse_nmap_xml(xml_text):
    root = ET.fromstring(xml_text)
    services = []
    for port in root.findall(".//port"):
        state = port.find("state")
        service = port.find("service")
        services.append({
            "port": int(port.attrib["portid"]),
            "protocol": port.attrib.get("protocol", "tcp"),
            "state": state.attrib.get("state", "unknown") if state is not None else "unknown",
            "service": service.attrib.get("name", "unknown") if service is not None else "unknown",
            "product": service.attrib.get("product", "") if service is not None else "",
        })
    return services


def run_nmap(hostname, port, timeout=20):
    executable = shutil.which("nmap")
    if not executable:
        return {"available": False, "services": [], "message": "Nmap is not installed; synthetic fixtures remain available."}
    completed = subprocess.run(
        [executable, "-sT", "-sV", "-Pn", "--max-retries", "1", "-p", str(port), "-oX", "-", hostname],
        capture_output=True, text=True, timeout=timeout, check=False, shell=False,
    )
    if completed.returncode != 0:
        return {"available": True, "services": [], "message": "Nmap did not complete successfully."}
    return {"available": True, "services": parse_nmap_xml(completed.stdout), "message": "Loopback port assessment complete."}


def synthetic_recon(hostname):
    return {
        "mode": "synthetic demonstration",
        "subdomains": [f"api.{hostname}", f"admin.{hostname}"],
        "historical_urls": [f"http://{hostname}/legacy/login", f"http://{hostname}/api/v1"],
        "notice": "Concept demonstration only; no DNS or archive service was queried.",
    }
