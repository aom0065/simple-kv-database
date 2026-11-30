"""Automated regression tests for the key-value database."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

    def run_commands(self, commands):
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "main.py")],
            input="\n".join(commands) + "\n",
            capture_output=True,
            text=True,
            cwd=self.temp_dir.name,
            timeout=15,
            check=True,
        )
        return result.stdout.splitlines()

    def test_set_get_overwrite(self):
        output = self.run_commands([
            "SET name Andres",
            "GET name",
            "SET name Alex",
            "GET name",
            "EXIT",
        ])
        self.assertEqual(output, ["OK", "Andres", "OK", "Alex"])

    def test_delete_and_exists(self):
        output = self.run_commands([
            "SET test hello",
            "EXISTS test",
            "DEL test",
            "EXISTS test",
            "EXIT",
        ])
        self.assertEqual(output, ["OK", "1", "1", "0"])

    def test_multiple_keys(self):
        output = self.run_commands([
            "MSET a 1 b 2",
            "MGET a b",
            "EXIT",
        ])
        self.assertEqual(output, ["OK", "1", "2"])

    def test_persistence(self):
        self.run_commands(["SET saved yes", "EXIT"])
        output = self.run_commands(["GET saved", "EXIT"])
        self.assertEqual(output, ["yes"])

    def test_transaction_abort(self):
        output = self.run_commands([
            "SET name original",
            "BEGIN",
            "SET name changed",
            "ABORT",
            "GET name",
            "EXIT",
        ])
        self.assertEqual(output[-1], "original")

    def test_transaction_commit(self):
        self.run_commands([
            "BEGIN",
            "SET saved committed",
            "COMMIT",
            "EXIT",
        ])
        output = self.run_commands(["GET saved", "EXIT"])
        self.assertEqual(output, ["committed"])

    def test_range(self):
        output = self.run_commands([
            "MSET a 1 b 2 c 3 d 4",
            "RANGE b d",
            "EXIT",
        ])
        self.assertEqual(output[-4:], ["b", "c", "d", "END"])

    def test_hash(self):
        output = self.run_commands([
            "HSET student name Andres",
            "HGET student name",
            "EXIT",
        ])
        self.assertEqual(output[-1], "Andres")

    def test_list_push_and_range(self):
        output = self.run_commands([
            "RPUSH tasks item1",
            "RPUSH tasks item2",
            "LPUSH tasks item3",
            "LRANGE tasks 0 -1",
            "EXIT",
        ])
        self.assertEqual(output[-3:], ["item3", "item1", "item2"])

    def test_list_pop(self):
        output = self.run_commands([
            "RPUSH tasks item1",
            "RPUSH tasks item2",
            "LPUSH tasks item3",
            "LPOP tasks",
            "LRANGE tasks 0 -1",
            "EXIT",
        ])
        self.assertEqual(output[-3:], ["item3", "item1", "item2"])

    def test_list_pop_persistence(self):
        self.run_commands([
            "RPUSH tasks first",
            "RPUSH tasks second",
            "LPOP tasks",
            "EXIT",
        ])
        output = self.run_commands([
            "LRANGE tasks 0 -1",
            "EXIT",
        ])
        self.assertEqual(output, ["second"])

    def test_counters(self):
        output = self.run_commands([
            "SET score 10",
            "INCR score",
            "DECR score",
            "GET score",
            "EXIT",
        ])
        self.assertEqual(output[-3:], ["11", "10", "10"])

    def test_flushdb(self):
        output = self.run_commands([
            "SET name Andres",
            "FLUSHDB",
            "EXISTS name",
            "EXIT",
        ])
        self.assertEqual(output[-1], "0")

    def test_ttl(self):
        output = self.run_commands([
            "SET temporary hello",
            "EXPIRE temporary 60",
            "TTL temporary",
            "EXIT",
        ])
        self.assertEqual(output[1], "1")
        self.assertGreaterEqual(int(output[2]), 0)
        self.assertLessEqual(int(output[2]), 60)


if __name__ == "__main__":
    unittest.main()