"""Payment API, deliberately valid Python 2.6+ syntax."""
from __future__ import print_function
import json, os
try:
 from BaseHTTPServer import BaseHTTPRequestHandler, HTTPServer
 from urllib2 import Request, urlopen
except ImportError:
 from http.server import BaseHTTPRequestHandler, HTTPServer
 from urllib.request import Request, urlopen
FRAUD_URL=os.environ.get('BACKEND2_URL','http://127.0.0.1:5002')+'/api/fraud/evaluate'
def assess_payment(payment):
 request=Request(FRAUD_URL,json.dumps(payment).encode('utf-8'),{'Content-Type':'application/json'});response=urlopen(request,timeout=5)
 try: risk=json.loads(response.read().decode('utf-8'))
 finally: response.close()
 return {'payment_id':payment.get('payment_id','generated-payment'),'merchant_id':payment.get('merchant_id'),'amount':payment.get('amount'),'currency':payment.get('currency','USD'),'status':risk.get('decision')=='APPROVE' and 'AUTHORIZED' or 'DECLINED','fraud_assessment':risk}
class Handler(BaseHTTPRequestHandler):
 def send_json(self,status,value):
  body=json.dumps(value).encode('utf-8');self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self): self.send_json(200,{'status':'ok','service':'backend1'}) if self.path=='/health' else self.send_json(404,{'error':'not found'})
 def do_POST(self):
  if self.path!='/api/payments': return self.send_json(404,{'error':'not found'})
  try:
   payment=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))).decode('utf-8'))
   if not payment.get('merchant_id') or float(payment.get('amount',0))<=0: return self.send_json(400,{'error':'merchant_id and positive amount required'})
   self.send_json(200,assess_payment(payment))
  except Exception as error: self.send_json(502,{'error':str(error)})
if __name__=='__main__': HTTPServer(('0.0.0.0',5001),Handler).serve_forever()
