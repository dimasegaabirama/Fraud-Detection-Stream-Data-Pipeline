from typing import Literal

from pydantic import BaseModel, Field, PositiveInt, model_validator


class CheckpointConfig(BaseModel):
    interval_ms: int = Field(60_000, gt=0)
    timeout_ms: int = Field(600_000, gt=0)
    min_pause_ms: int = Field(30_000, ge=0)
    mode: Literal["EXACTLY_ONCE", "AT_LEAST_ONCE"] = "EXACTLY_ONCE"
    tolerable_failures: int = Field(3, ge=0)
    dir: str
    savepoint_dir: str | None = None

    @model_validator(mode="after")
    def _check(self):
        if self.min_pause_ms >= self.interval_ms:
            raise ValueError("min_pause_ms harus lebih kecil dari interval_ms")
        if self.timeout_ms <= self.interval_ms:
            raise ValueError("timeout_ms harus lebih besar dari interval_ms")
        return self


class StateConfig(BaseModel):
    backend: Literal["hashmap", "rocksdb"] = "rocksdb"

    max_lookback_ms: PositiveInt
    bucket_ms: PositiveInt
    dedup_ttl_ms: PositiveInt

    @model_validator(mode="after")
    def _check(self):
        if self.bucket_ms > self.max_lookback_ms:
            raise ValueError("bucket_ms must not greater than max_lookback_ms")
        if self.max_lookback_ms % self.bucket_ms:
            raise ValueError("max_lookback_ms must not 0")
        return self

    @property
    def max_buckets(self) -> int:
        return self.max_lookback_ms // self.bucket_ms


class JobSettings(BaseModel):
    job_name: str = "fraud-detection"
    parallelism: int = Field(1, gt=0)
    checkpoint: CheckpointConfig
    state: StateConfig

    def to_flink_config(self) -> dict[str, str]:
        c, s = self.checkpoint, self.state
        conf = {
            "pipeline.name": self.job_name,
            "parallelism.default": str(self.parallelism),
            "state.backend.type": s.backend,
            "execution.checkpointing.interval": f"{c.interval_ms} ms",
            "execution.checkpointing.timeout": f"{c.timeout_ms} ms",
            "execution.checkpointing.min-pause": f"{c.min_pause_ms} ms",
            "execution.checkpointing.mode": c.mode,
            "execution.checkpointing.tolerable-failed-checkpoints": str(c.tolerable_failures),
            "state.checkpoints.dir": c.dir,
        }
        if s.backend == "rocksdb":
            conf["state.backend.incremental"] = "true"
        if c.savepoint_dir:
            conf["state.savepoints.dir"] = c.savepoint_dir
        return conf
