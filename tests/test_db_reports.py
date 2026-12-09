from cyberrecon.db import Database
from cyberrecon.reports import generate_reports
def test_database_round_trip(tmp_path):
    db=Database(str(tmp_path/'x.db'));db.initialize();ident=db.create_assessment('http://localhost',{'mode':'fixture'});db.complete_assessment(ident,[],{'total':0});assert db.get_assessment(ident)['summary']['total']==0
def test_report_escapes_untrusted_content(tmp_path):
    paths=generate_reports({'id':1,'target':'http://localhost/<script>','status':'completed','summary':{},'findings':[]},tmp_path);text=open(paths['html'],encoding='utf-8').read();assert '<script>' not in text and '&lt;script&gt;' in text
