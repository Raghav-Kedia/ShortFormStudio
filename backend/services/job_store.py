"""
SQLite Job Storage & Persistence Service.
"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from shorts_engine.config import settings
from backend.models.api_models import JobResponse
from shorts_engine.models import JobStage


class JobStore:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    job_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    progress REAL NOT NULL,
                    message TEXT NOT NULL,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    output_files TEXT NOT NULL DEFAULT '[]',
                    metadata TEXT NOT NULL DEFAULT '{}'
                )
            """)
            conn.commit()

    def create_job(
        self,
        job_id: str,
        job_type: str,
        status: JobStage = JobStage.PENDING,
        progress: float = 0.0,
        message: str = "Job initialized",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> JobResponse:
        now = datetime.now().isoformat()
        meta_json = json.dumps(metadata or {})
        outputs_json = json.dumps([])

        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO jobs (job_id, job_type, status, progress, message, error, created_at, updated_at, output_files, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (job_id, job_type, status.value if isinstance(status, JobStage) else status, progress, message, None, now, now, outputs_json, meta_json),
            )
            conn.commit()

        return self.get_job(job_id)  # type: ignore

    def update_job(
        self,
        job_id: str,
        status: Optional[JobStage] = None,
        progress: Optional[float] = None,
        message: Optional[str] = None,
        error: Optional[str] = None,
        output_files: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[JobResponse]:
        now = datetime.now().isoformat()
        fields = ["updated_at = ?"]
        params = [now]

        if status is not None:
            fields.append("status = ?")
            params.append(status.value if isinstance(status, JobStage) else status)
        if progress is not None:
            fields.append("progress = ?")
            params.append(progress)
        if message is not None:
            fields.append("message = ?")
            params.append(message)
        if error is not None:
            fields.append("error = ?")
            params.append(error)
        if output_files is not None:
            fields.append("output_files = ?")
            params.append(json.dumps(output_files))
        if metadata is not None:
            fields.append("metadata = ?")
            params.append(json.dumps(metadata))

        params.append(job_id)
        query = f"UPDATE jobs SET {', '.join(fields)} WHERE job_id = ?"

        with self._get_connection() as conn:
            conn.execute(query, tuple(params))
            conn.commit()

        return self.get_job(job_id)

    def get_job(self, job_id: str) -> Optional[JobResponse]:
        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
            row = cur.fetchone()
            if not row:
                return None
            return JobResponse(
                job_id=row["job_id"],
                job_type=row["job_type"],
                status=JobStage(row["status"]),
                progress=row["progress"],
                message=row["message"],
                error=row["error"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
                output_files=json.loads(row["output_files"]),
                metadata=json.loads(row["metadata"]),
            )

    def list_jobs(self, limit: int = 50, offset: int = 0) -> List[JobResponse]:
        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM jobs ORDER BY datetime(created_at) DESC LIMIT ? OFFSET ?", (limit, offset))
            rows = cur.fetchall()
            return [
                JobResponse(
                    job_id=r["job_id"],
                    job_type=r["job_type"],
                    status=JobStage(r["status"]),
                    progress=r["progress"],
                    message=r["message"],
                    error=r["error"],
                    created_at=r["created_at"],
                    updated_at=r["updated_at"],
                    output_files=json.loads(r["output_files"]),
                    metadata=json.loads(r["metadata"]),
                )
                for r in rows
            ]

    def delete_job_files(self, job: JobResponse) -> None:
        """Clean up output files and work directory associated with a job."""
        import shutil

        # Clean work directory
        work_dir = settings.default_work_dir / job.job_id
        if work_dir.exists() and work_dir.is_dir():
            shutil.rmtree(work_dir, ignore_errors=True)

        # Clean clipped videos folder if clip job
        clipped_job_dir = settings.default_clipped_dir / job.job_id
        if clipped_job_dir.exists() and clipped_job_dir.is_dir():
            shutil.rmtree(clipped_job_dir, ignore_errors=True)

        # Delete output files
        for fname in job.output_files:
            possible_files = [
                settings.default_out_dir / fname,
                settings.default_clipped_dir / fname,
            ]
            for pf in possible_files:
                if pf.exists() and pf.is_file():
                    try:
                        pf.unlink()
                    except Exception:
                        pass

        # Clean uploaded source files associated with job metadata
        if job.metadata:
            for key in ["video_filename", "filename", "input_file"]:
                val = job.metadata.get(key)
                if val and isinstance(val, str):
                    up_file = settings.uploads_dir / val
                    if up_file.exists() and up_file.is_file():
                        try:
                            up_file.unlink()
                        except Exception:
                            pass

    def delete_job(self, job_id: str) -> bool:
        job = self.get_job(job_id)
        if job:
            self.delete_job_files(job)

        with self._get_connection() as conn:
            cur = conn.execute("DELETE FROM jobs WHERE job_id = ?", (job_id,))
            conn.commit()
            return cur.rowcount > 0


job_store = JobStore()
