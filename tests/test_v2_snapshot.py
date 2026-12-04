"""V2 사이트 종료 대응: 고정 스냅샷 모드(SNAPSHOT_ONLY)는 네트워크를 쓰지 않고 번들 시드를 우선한다."""
import json
import os

import jh_v2

SEED = os.path.join(os.path.dirname(__file__), "..", "assets", "seed", "v2")


class Boom:
    def get(self, *a, **k):
        raise AssertionError("snapshot mode must not touch the network")


def test_update_makes_no_request(tmp_path, monkeypatch):
    monkeypatch.setattr(jh_v2, "SNAPSHOT_ONLY", True)
    st = jh_v2.V2Store(str(tmp_path), session=Boom(), seed_dir=SEED)
    for manual in (False, True):
        r = st.update(manual=manual)
        assert r.status == "snapshot" and r.changed is False


def test_seed_wins_over_old_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(jh_v2, "SNAPSHOT_ONLY", True)
    v2dir = tmp_path / "v2"
    v2dir.mkdir()
    old = {"옛 제목": [{"id": 1, "name": {"ko-KR": "옛 제목"}, "choices": []}]}
    (v2dir / "journeys.json").write_text(json.dumps(old, ensure_ascii=False), encoding="utf-8")
    out = jh_v2.V2Store(str(tmp_path), seed_dir=SEED).load()
    assert "옛 제목" not in out["journeys"] and "첫 만남" in out["journeys"]


def test_cache_used_when_no_seed(tmp_path, monkeypatch):
    monkeypatch.setattr(jh_v2, "SNAPSHOT_ONLY", True)
    v2dir = tmp_path / "v2"
    v2dir.mkdir()
    for name, rel in jh_v2.V2_FILES.items():
        with open(os.path.join(SEED, rel), "rb") as f:
            (v2dir / rel).write_bytes(f.read())
    st = jh_v2.V2Store(str(tmp_path), seed_dir=None)
    out = st.load()
    assert out and "첫 만남" in out["journeys"] and st.seed_used is False
