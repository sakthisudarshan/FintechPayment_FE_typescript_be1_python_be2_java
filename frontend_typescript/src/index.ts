declare function require(name: string): any;
declare var process: any;
declare var Buffer: any;
var http = require('http');
var backend = process.env.BACKEND1_URL || 'http://127.0.0.1:5001';
function send(res:any, code:number, type:string, body:string):void { res.writeHead(code, {'Content-Type':type}); res.end(body); }
var page='<!doctype html><h1>Fintech Merchant Payment Gateway & Fraud Prevention</h1><form id="p"><input id="m" value="merchant-100"><input id="a" value="125.50"><button>Authorize</button></form><pre id="r"></pre><script>p.onsubmit=function(e){e.preventDefault();fetch("/api/payments",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({merchant_id:m.value,amount:Number(a.value),currency:"USD",velocity:1})}).then(function(x){return x.text()}).then(function(x){r.textContent=x})}</script>';
http.createServer(function(req:any,res:any):void {
 if(req.url==='/health') return send(res,200,'application/json','{"status":"ok","service":"frontend"}');
 if(req.url==='/'&&req.method==='GET') return send(res,200,'text/html',page);
 if(req.url==='/api/payments'&&req.method==='POST'){var chunks:any[]=[];req.on('data',function(c:any){chunks.push(c)});req.on('end',function(){var u=require('url').parse(backend);var up=http.request({hostname:u.hostname,port:u.port,path:'/api/payments',method:'POST',headers:{'content-type':'application/json'}},function(x:any){var out:any[]=[];x.on('data',function(c:any){out.push(c)});x.on('end',function(){send(res,x.statusCode||502,'application/json',Buffer.concat(out).toString())})});up.on('error',function(e:any){send(res,502,'application/json',JSON.stringify({error:String(e)}))});up.end(Buffer.concat(chunks))});return;}
 send(res,404,'application/json','{"error":"not found"}');
}).listen(3000,'0.0.0.0');
