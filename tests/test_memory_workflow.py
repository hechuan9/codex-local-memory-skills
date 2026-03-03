import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
CAPTURE = REPO_ROOT / "skills/memory-capture/scripts/capture.py"
RETRIEVE = REPO_ROOT / "skills/memory-retrieve/scripts/retrieve.py"
FORGET = REPO_ROOT / "skills/memory-forget/scripts/forget.py"
CONSOLIDATE = REPO_ROOT / "skills/memory-consolidate/scripts/consolidate.py"


class MemoryWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="codex-mem-test-")
        self.env = dict(os.environ)
        self.env["CODEX_HOME"] = self.tmp

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cmd(self, cmd: list[str]) -> str:
        proc = subprocess.run(
            cmd,
            cwd=REPO_ROOT,
            env=self.env,
            text=True,
            capture_output=True,
            check=True,
        )
        return proc.stdout.strip()

    def test_capture_and_dedup(self) -> None:
        out1 = self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://1",
            "--text", "决定：所有API必须向后兼容，禁止备用路径。",
        ])
        data1 = json.loads(out1)
        self.assertEqual(data1["status"], "created")

        out2 = self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://2",
            "--text", "决定：所有API必须向后兼容，禁止备用路径。",
        ])
        data2 = json.loads(out2)
        self.assertEqual(data2["status"], "deduplicated")
        self.assertEqual(data1["id"], data2["id"])

    def test_retrieve_repo_priority(self) -> None:
        self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://g",
            "--text", "全局长期偏好：必须保留完整错误traceback。",
        ])
        self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://r",
            "--text", "决定：本仓库错误处理必须向后兼容。",
        ])

        out = self.run_cmd([
            "python3", str(RETRIEVE), "--repo-slug", "demo-repo", "--query", "错误 兼容",
        ])
        data = json.loads(out)
        self.assertGreaterEqual(len(data["hits"]), 1)
        self.assertEqual(data["hits"][0]["scope"], "repo")

    def test_forget_tag(self) -> None:
        self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://1",
            "--text", "决定：API必须向后兼容。",
        ])
        out = self.run_cmd([
            "python3", str(FORGET), "--tag", "compatibility",
        ])
        self.assertEqual(json.loads(out)["status"], "ok")

        out2 = self.run_cmd([
            "python3", str(RETRIEVE), "--repo-slug", "demo-repo", "--query", "向后兼容",
        ])
        self.assertEqual(len(json.loads(out2)["hits"]), 0)

    def test_consolidate(self) -> None:
        self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://1",
            "--text", "决定：接口参数必须稳定兼容。",
        ])
        self.run_cmd([
            "python3", str(CAPTURE), "--repo-slug", "demo-repo", "--source", "chat://2",
            "--text", "规则：接口参数必须稳定兼容。",
        ])
        out = self.run_cmd([
            "python3", str(CONSOLIDATE), "--repo-slug", "demo-repo",
        ])
        data = json.loads(out)
        self.assertIn("merged", data)
        self.assertIn("archived", data)
        self.assertIn("kept", data)


if __name__ == "__main__":
    unittest.main()
