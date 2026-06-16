import json
import threading
import time
import unittest
import urllib.request

from backend.app.main import run


BASE = "http://127.0.0.1:8876"


def request(path, payload=None, method=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method=method or ("GET" if payload is None else "POST"),
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


class ApiFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.thread = threading.Thread(target=lambda: run(port=8876), daemon=True)
        cls.thread.start()
        deadline = time.time() + 5
        while time.time() < deadline:
            try:
                request("/api/health")
                return
            except Exception:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    def test_create_pet_and_record_generates_report(self):
        pet_resp = request(
            "/api/pets",
            {
                "name": "糯米",
                "species": "cat",
                "age": "2 岁",
                "sex": "公猫",
                "neutered": "已绝育",
                "history": "曾有泌尿问题",
                "normal_litter_count": 3,
            },
        )
        pet = pet_resp["pet"]

        record_resp = request(
            "/api/records",
            {
                "pet_id": pet["id"],
                "record_date": "2026-06-15",
                "food": "normal",
                "water": "more",
                "litter_count": 6,
                "urine_size": "small",
                "energy": "low",
                "vomit": "none",
                "note": "今天频繁蹲猫砂盆",
            },
        )

        record = record_resp["record"]
        self.assertEqual(record["risk"]["risk_level"], "orange")
        self.assertIn("今日异常早筛日报", record["daily_report"])
        self.assertIn("问诊前报告", record["doctor_report"])

    def test_delete_pet_removes_pet_and_records(self):
        pet_resp = request(
            "/api/pets",
            {
                "name": "待删除",
                "species": "cat",
                "age": "1 岁",
                "sex": "母猫",
                "neutered": "已绝育",
                "history": "",
                "normal_litter_count": 3,
            },
        )
        pet_id = pet_resp["pet"]["id"]
        request(
            "/api/records",
            {
                "pet_id": pet_id,
                "record_date": "2026-06-15",
                "food": "normal",
                "water": "normal",
                "litter_count": 3,
                "urine_size": "normal",
                "energy": "normal",
                "vomit": "none",
                "note": "",
            },
        )

        delete_resp = request(f"/api/pets/{pet_id}", method="DELETE")
        pets_resp = request("/api/pets")
        records_resp = request(f"/api/records?pet_id={pet_id}")

        self.assertTrue(delete_resp["ok"])
        self.assertFalse(any(pet["id"] == pet_id for pet in pets_resp["pets"]))
        self.assertEqual(records_resp["records"], [])


if __name__ == "__main__":
    unittest.main()
