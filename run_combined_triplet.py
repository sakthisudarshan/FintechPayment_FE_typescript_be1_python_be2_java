from __future__ import print_function
import json,sys
try: from urllib.request import Request,urlopen
except ImportError: from urllib2 import Request,urlopen
payload=json.dumps({'payment_id':'probe-1','merchant_id':'merchant-100','amount':125.5,'currency':'USD','velocity':1}).encode('utf-8')
try:
 response=urlopen(Request('http://127.0.0.1:3000/api/payments',payload,{'Content-Type':'application/json'}),timeout=10);result=json.loads(response.read().decode('utf-8'))
 if result.get('status')!='AUTHORIZED' or result.get('fraud_assessment',{}).get('decision')!='APPROVE': raise RuntimeError(str(result))
 print('VERIFIED: frontend -> payment orchestration -> fraud-risk workflow')
except Exception as error: print('FAILED: integration workflow: %s'%error);sys.exit(1)
