from cyberrecon.network import parse_nmap_xml,run_nmap
XML="""<nmaprun><host><ports><port protocol='tcp' portid='5055'><state state='open'/><service name='http' product='Werkzeug'/></port></ports></host></nmaprun>"""
def test_parse_nmap_fixture(): assert parse_nmap_xml(XML)==[{"port":5055,"protocol":"tcp","state":"open","service":"http","product":"Werkzeug"}]
def test_nmap_absence_is_graceful(monkeypatch): monkeypatch.setattr("cyberrecon.network.shutil.which",lambda _:None);assert run_nmap("127.0.0.1",5055)["available"] is False
