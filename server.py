import os
import json
import sqlite3
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import contextmanager

from main import build_app

app = FastAPI(title="Meesho Sparkle Backend")

# Allow CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.getenv("CATALOG_DB", "catalog.sqlite")
OUT_DIR = os.getenv("OUT_DIR", "./out")
os.makedirs(OUT_DIR, exist_ok=True)

# Mount the output directory for static images
app.mount("/api/out", StaticFiles(directory=OUT_DIR), name="out")

@contextmanager
def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
    finally:
        con.close()

class AnalysisMeta(BaseModel):
    allow_wear: bool

class AnalysisImage(BaseModel):
    b64: str

class AnalysisPayload(BaseModel):
    product_id: str
    category: str
    images: List[AnalysisImage]
    meta: AnalysisMeta

@app.post("/api/run")
async def run_analysis(payload: AnalysisPayload):
    try:
        payload_dict = payload.model_dump()
        
        init_state = {
            "product_id": payload_dict["product_id"],
            "category": payload_dict.get("category", "unknown"),
            "inputs": payload_dict.get("images", []),
            "messages": [],
        }
        
        workflow = build_app()
        final_state = workflow.invoke(
            init_state, 
            config={"configurable": {"thread_id": payload_dict.get("product_id", "thread")}}
        )
        
        return {
            "run_id": final_state.get("run_id"),
            "product_id": final_state.get("product_id"),
            "route": final_state.get("decision", {}).get("route"),
            "best": final_state.get("best", {}),
            "iterations": final_state.get("iter_count", 0),
            "candidates": [{"path": c.get("path"), "mode": c.get("mode"), "iter": c.get("iter")} for c in final_state.get("candidates", [])],
            "feedback": final_state.get("decision", {}).get("feedback", {}),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
async def get_history():
    with get_db() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='runs'")
        if not cur.fetchone():
            return []
            
        cur.execute("""
            SELECT run_id, product_id, route, final_scores_json, created_at, best_path
            FROM runs
            ORDER BY created_at DESC
        """)
        rows = cur.fetchall()
        result = []
        for row in rows:
            try:
                final_scores = json.loads(row["final_scores_json"] or "{}")
                score = final_scores.get("final", 0)
            except:
                score = 0
            
            result.append({
                "run_id": row["run_id"],
                "product_id": row["product_id"],
                "route": row["route"],
                "final_score": score,
                "created_at": row["created_at"],
                "status": "completed",
                "iterations": 1
            })
        return result

@app.get("/api/history/{run_id}")
async def get_history_detail(run_id: str):
    with get_db() as con:
        cur = con.cursor()
        cur.execute("SELECT graph_state_json FROM runs WHERE run_id = ?", (run_id,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Run not found")
        
        try:
            state = json.loads(row["graph_state_json"])
            return {
                "run_id": state.get("run_id"),
                "product_id": state.get("product_id"),
                "route": state.get("decision", {}).get("route"),
                "best": state.get("best", {}),
                "iterations": state.get("iter_count", 0),
                "candidates": [{"path": c.get("path"), "mode": c.get("mode"), "iter": c.get("iter")} for c in state.get("candidates", [])],
                "feedback": state.get("decision", {}).get("feedback", {}),
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error parsing graph state: {str(e)}")

@app.get("/api/stats")
async def get_stats():
    with get_db() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='runs'")
        if not cur.fetchone():
            return {
                "totalImages": 0, "processedToday": 0, "successRate": 0,
                "avgProcessingTime": 0, "totalRuns": 0, "thisWeek": 0, "lastWeek": 0,
                "topCategory": "-", "routeDistribution": {"A": 0, "B": 0, "C": 0}
            }
        
        cur.execute("SELECT COUNT(*) as count FROM runs")
        total_runs = cur.fetchone()["count"]
        
        cur.execute("SELECT route, COUNT(*) as count FROM runs GROUP BY route")
        routes = cur.fetchall()
        route_dist = {"A": 0, "B": 0, "C": 0}
        
        for r in routes:
            rt = r["route"]
            if rt in route_dist:
                route_dist[rt] = r["count"]
                
        if total_runs > 0:
            for k in route_dist:
                route_dist[k] = round((route_dist[k] / total_runs) * 100)
                
        return {
            "totalImages": total_runs,
            "processedToday": total_runs,
            "successRate": 100 if total_runs > 0 else 0,
            "avgProcessingTime": 2.3, 
            "totalRuns": total_runs,
            "thisWeek": total_runs,
            "lastWeek": 0,
            "topCategory": "apparel_top",
            "routeDistribution": route_dist
        }

@app.get("/api/catalog")
async def get_catalog():
    with get_db() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='runs'")
        if not cur.fetchone():
            return []
            
        cur.execute("""
            SELECT product_id, category, best_path, final_scores_json, MAX(created_at) as last_updated
            FROM runs
            GROUP BY product_id
            ORDER BY last_updated DESC
        """)
        rows = cur.fetchall()
        result = []
        for row in rows:
            try:
                final_scores = json.loads(row["final_scores_json"] or "{}")
                score = final_scores.get("final", 0)
            except:
                score = 0
            
            result.append({
                "product_id": row["product_id"],
                "category": row["category"],
                "image": row["best_path"],
                "score": score,
                "last_updated": row["last_updated"]
            })
        return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
