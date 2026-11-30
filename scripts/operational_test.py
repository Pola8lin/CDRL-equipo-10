"""Ensayo de carga de lectura en PostgreSQL con datos sintéticos y limpieza."""
import json, math, os, platform, sys, time, uuid
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT)); load_dotenv(ROOT/".env")
from src.database import get_connection
ROWS=int(os.getenv("OP_ROWS","1000")); SAMPLES=int(os.getenv("OP_SAMPLES","100")); PAGE=int(os.getenv("OP_PAGE_SIZE","50"))
def pct(vals,p):
 s=sorted(vals); return round(s[max(0,math.ceil(p/100*len(s))-1)],4)
def summary(vals): return {"p50_ms":pct(vals,50),"p95_ms":pct(vals,95),"min_ms":round(min(vals),4),"max_ms":round(max(vals),4),"samples":len(vals)}
def main():
 tag="operational-"+uuid.uuid4().hex; timings=[]; successes=failures=0; start=time.perf_counter(); stamp=datetime.now(timezone.utc).isoformat(); conn=get_connection(); result={}
 try:
  with conn.cursor() as cur: cur.execute("INSERT INTO telemetry_reading (device_id,timestamp,metric,value,unit) SELECT %s, now() + n * interval '1 millisecond','temperature',20+(n %% 20),'°C' FROM generate_series(1,%s) n",(tag,ROWS))
  conn.commit()
  for _ in range(SAMPLES):
   t=time.perf_counter_ns()
   try:
    with conn.cursor() as cur: cur.execute("SELECT id,device_id,timestamp,metric,value,unit FROM telemetry_reading WHERE device_id=%s ORDER BY timestamp DESC,id DESC LIMIT %s",(tag,PAGE)); cur.fetchall()
    timings.append((time.perf_counter_ns()-t)/1e6); successes+=1
   except Exception: failures+=1; conn.rollback()
  elapsed=time.perf_counter()-start
  result={"schema_version":"1.0","test":"synthetic_postgres_read_load","run_at_utc":stamp,"status":"completed" if failures==0 else "completed_with_errors","parameters":{"synthetic_rows_inserted":ROWS,"sampled_read_operations":SAMPLES,"page_size":PAGE,"device_id_tag":tag,"database_host":os.getenv("POSTGRES_HOST","localhost"),"database_name":os.getenv("POSTGRES_DB","cdrl"),"platform":platform.platform(),"python":platform.python_version()},"metrics":{"operations_attempted":SAMPLES,"operations_successful":successes,"operations_failed":failures,"error_rate_percent":round(failures/SAMPLES*100,4) if SAMPLES else 0,"throughput_successful_ops_per_second":round(successes/elapsed,4) if elapsed else None,"latency":summary(timings) if timings else None,"elapsed_seconds":round(elapsed,4)},"limitations":["Local PostgreSQL with synthetic data; not cloud/production capacity evidence.","Latency includes query round trip and result fetch, excludes connection creation and initial inserts.","Cleanup outcome is recorded separately."]}
 finally:
  try:
   with conn.cursor() as cur: cur.execute("DELETE FROM telemetry_reading WHERE device_id=%s",(tag,))
   conn.commit(); result["cleanup"]={"synthetic_records_removed":True}
  except Exception as e: conn.rollback(); result["cleanup"]={"synthetic_records_removed":False,"error_type":type(e).__name__}
  conn.close()
 out=ROOT/"artifacts"/"operational-results.json"; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8"); print(json.dumps(result,indent=2,ensure_ascii=False)); print(f"Saved: {out}")
if __name__=="__main__": main()
