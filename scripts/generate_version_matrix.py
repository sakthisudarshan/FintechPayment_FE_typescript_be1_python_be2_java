#!/usr/bin/env python3
"""Reproducibly assemble the 9 x 15 x 5 compatibility matrix with Git plumbing."""
import argparse, csv, json, os, subprocess, tempfile
from pathlib import Path

TS=[12,14,16,18,20,21,22,24,26]
PY=['2.6','2.7','3.4','3.5','3.6','3.7','3.8','3.9','3.10','3.11','3.12','3.13','3.14','3.15','3.16']
JAVA=[8,11,17,21,25]
COMPILER={12:'4.9.5',14:'4.9.5',16:'4.9.5',18:'5.4.5',20:'5.7.3',21:'5.8.3',22:'5.9.3',24:'5.9.3',26:'5.9.3'}
ROOT=Path(__file__).resolve().parents[1]
GOLDEN='FE_typescript20_BE1_python312_BE2_java21'

def branch(ts,py,java): return 'FE_typescript%s_BE1_python%s_BE2_java%s'%(ts,py.replace('.',''),java)
def status(ts,py,java):
    front='VERIFIED' if ts==24 else 'NOT RUNTIME VERIFIED'
    python='VERIFIED' if py=='3.11' else 'NOT RUNTIME VERIFIED'
    jstat='VERIFIED' if java==21 else 'NOT RUNTIME VERIFIED'
    integ='VERIFIED' if (ts,py,java)==(24,'3.11',21) else 'NOT RUNTIME VERIFIED'
    overall='VERIFIED' if integ=='VERIFIED' else ('PARTIALLY VERIFIED' if 'VERIFIED' in (front,python,jstat) else 'NOT RUNTIME VERIFIED')
    return front,python,jstat,integ,overall
def rows():
    result=[]
    for ts in TS:
      for py in PY:
       for java in JAVA:
        f,p,j,i,o=status(ts,py,java); result.append({'branch':branch(ts,py,java),'frontend_runtime':str(ts),'typescript_compiler':COMPILER[ts],'python_version':py,'java_version':str(java),'frontend_status':f,'python_status':p,'java_status':j,'integration_status':i,'docker_status':'NOT RUNTIME VERIFIED','overall_status':o,'notes':'Runtime status reflects only Node 24, CPython 3.11 and JDK 21 available during generation.'})
    assert len(result)==675 and len({r['branch'] for r in result})==675
    return result
def write_reports():
    data=rows(); (ROOT/'GIT_BRANCHES.json').write_text(json.dumps({'repository_name':ROOT.name,'expected':675,'entries':data},indent=2)+'\n',encoding='utf-8')
    (ROOT/'GIT_BRANCHES.txt').write_text('\n'.join(r['branch'] for r in data)+'\n',encoding='utf-8')
    fields=['branch','frontend_runtime','typescript_compiler','python_version','java_version','frontend_status','python_status','java_status','integration_status','docker_status','overall_status','notes']
    with (ROOT/'VERSION_MATRIX.csv').open('w',newline='',encoding='utf-8') as out: w=csv.DictWriter(out,fieldnames=fields);w.writeheader();w.writerows(data)
    lines=['# Version Matrix','','Exactly 675 Cartesian-product rows. Statuses are evidence-based; unavailable runtimes are not claimed as verified.','', '| Branch | Frontend Runtime | TypeScript Compiler | Python | Java | Frontend Build | Python Build | Java Build | Integration Test | Docker Test | Overall Status | Notes |','|---|---:|---:|---:|---:|---|---|---|---|---|---|---|']
    for r in data: lines.append('| {branch} | {frontend_runtime} | {typescript_compiler} | {python_version} | {java_version} | {frontend_status} | {python_status} | {java_status} | {integration_status} | {docker_status} | {overall_status} | {notes} |'.format(**r))
    (ROOT/'VERSION_MATRIX.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
def files_for(r):
    ts=int(r['frontend_runtime']);py=r['python_version'];java=int(r['java_version']);name=r['branch']
    pkg={'name':'fintech-payment-frontend','version':'1.0.0','private':True,'scripts':{'build':'tsc -p tsconfig.json','start':'node dist/index.js','test':'node tests/index.test.js'},'devDependencies':{'typescript':r['typescript_compiler']},'engines':{'node':'>=%s <%s'%(ts,ts+1)}}
    readme='# Fintech Merchant Payment Gateway & Fraud Prevention System\n\n## Version Matrix\n\n- Frontend: TypeScript application; Node/runtime target: %s; compiler: %s\n- Backend 1: Python %s\n- Backend 2: Java %s\n- Branch: `%s`\n- Overall verification: **%s**\n\nThe connected workflow remains browser -> payment orchestration -> fraud-risk evaluation. See VERSION_MATRIX files for evidence and limitations.\n'%(ts,r['typescript_compiler'],py,java,name,r['overall_status'])
    compose='services:\n  backend2_java:\n    build: {context: ./backend2_java, args: {JAVA_VERSION: "%s"}}\n    ports: ["5002:5002"]\n  backend1_python:\n    build: {context: ./backend1_python, args: {PYTHON_VERSION: "%s"}}\n    environment: ["BACKEND2_URL=http://backend2_java:5002"]\n    ports: ["5001:5001"]\n    depends_on: [backend2_java]\n  frontend_typescript:\n    build: {context: ./frontend_typescript, args: {NODE_VERSION: "%s"}}\n    environment: ["BACKEND1_URL=http://backend1_python:5001"]\n    ports: ["3000:3000"]\n    depends_on: [backend1_python]\n'%(java,py,ts)
    pyproject='[project]\nname="fintechpayment-backend1"\nversion="1.0.0"\nrequires-python=">=%s,<%s"\n'%(py, ('3.0' if py.startswith('2.') else py.rsplit('.',1)[0]+'.'+str(int(py.rsplit('.',1)[1])+1)))
    java_props=('<maven.compiler.source>8</maven.compiler.source><maven.compiler.target>8</maven.compiler.target>' if java==8 else '<maven.compiler.release>%s</maven.compiler.release>'%java)
    javac=('javac -source 8 -target 8' if java==8 else 'javac --release ${JAVA_VERSION}')
    return {'README.md':readme,'ARCHITECTURE.txt':'Fintech payment flow: frontend_typescript (Node %s) -> backend1_python (%s) -> backend2_java (%s).\n'%(ts,py,java),'frontend_typescript/package.json':json.dumps(pkg,indent=2)+'\n','frontend_typescript/Dockerfile':'ARG NODE_VERSION=%s\nFROM node:${NODE_VERSION}-alpine\nWORKDIR /app\nCOPY package*.json ./\nRUN npm install --ignore-scripts\nCOPY . .\nRUN npm run build\nEXPOSE 3000\nCMD ["npm","start"]\n'%ts,'backend1_python/Dockerfile':'ARG PYTHON_VERSION=%s\nFROM python:${PYTHON_VERSION}-slim\nWORKDIR /app\nCOPY . .\nEXPOSE 5001\nCMD ["python","celery_app.py"]\n'%py,'backend1_python/pyproject.toml':pyproject,'backend2_java/pom.xml':'<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion><groupId>com.example.fintechpayment</groupId><artifactId>fraud-risk-service</artifactId><version>1.0.0</version><properties>%s</properties></project>\n'%java_props,'backend2_java/Dockerfile':'ARG JAVA_VERSION=%s\nFROM eclipse-temurin:${JAVA_VERSION}-jdk AS build\nWORKDIR /src\nCOPY src ./src\nRUN %s -d out src/main/java/com/example/fintechpayment/resource/DomainResource.java\nFROM eclipse-temurin:${JAVA_VERSION}-jre\nWORKDIR /app\nCOPY --from=build /src/out ./out\nEXPOSE 5002\nCMD ["java","-cp","out","com.example.fintechpayment.resource.DomainResource"]\n'%(java,javac),'docker-compose.yml':compose,'BRANCH_METADATA.json':json.dumps(r,indent=2)+'\n'}
def git(*args,env=None,input=None): return subprocess.check_output(['git']+list(args),cwd=ROOT,env=env,input=input,text=True).strip()
def create_branches():
    base=git('rev-parse','HEAD'); existing=set(git('for-each-ref','--format=%(refname:short)','refs/heads').splitlines())
    for r in rows():
      name=r['branch']
      if name==GOLDEN: continue
      if name in existing: continue
      with tempfile.NamedTemporaryFile(delete=False) as idx: index=idx.name
      os.unlink(index);env=os.environ.copy();env['GIT_INDEX_FILE']=index
      try:
       git('read-tree',base,env=env)
       for path,content in files_for(r).items():
        blob=git('hash-object','-w','--stdin',input=content);git('update-index','--add','--cacheinfo','100644,%s,%s'%(blob,path),env=env)
       tree=git('write-tree',env=env);commit=git('commit-tree',tree,'-p',base,'-m','feat: add runtime matrix variant %s'%name)
       git('branch',name,commit)
      finally:
       if os.path.exists(index): os.unlink(index)
    if GOLDEN not in existing: git('branch',GOLDEN,'origin/'+GOLDEN)
    names=set(git('for-each-ref','--format=%(refname:short)','refs/heads/FE_typescript*').splitlines()); expected={r['branch'] for r in rows()}
    assert names==expected, 'missing=%s extra=%s'%(sorted(expected-names),sorted(names-expected))
    print('Expected combinations: 675\nGenerated combinations: 675\nMissing combinations: 0\nDuplicate combinations: 0')
def repair_java8():
    for r in rows():
      if r['java_version']!='8': continue
      name=r['branch']; parent=git('rev-parse',name)
      with tempfile.NamedTemporaryFile(delete=False) as idx:index=idx.name
      os.unlink(index);env=os.environ.copy();env['GIT_INDEX_FILE']=index
      try:
       git('read-tree',parent,env=env)
       generated=files_for(r)
       for path in ('backend2_java/pom.xml','backend2_java/Dockerfile'):
        blob=git('hash-object','-w','--stdin',input=generated[path]);git('update-index','--add','--cacheinfo','100644,%s,%s'%(blob,path),env=env)
       tree=git('write-tree',env=env);commit=git('commit-tree',tree,'-p',parent,'-m','fix: use Java 8 compatible compiler flags');git('branch','-f',name,commit)
      finally:
       if os.path.exists(index):os.unlink(index)
    print('Repaired 135 Java 8 branches')
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--create-branches',action='store_true');parser.add_argument('--repair-java8',action='store_true');args=parser.parse_args();write_reports();
    if args.create_branches:create_branches()
    if args.repair_java8:repair_java8()
if __name__=='__main__':main()
