import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar

from web.simulation import create

ROOT = Path(__file__).resolve().parents[1]


class Galaxy3dTest(unittest.TestCase):
    directory: ClassVar[str]
    presets: ClassVar[dict[str, Any]]

    @classmethod
    def setUpClass(cls) -> None:
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.directory = directory.name
        subprocess.run(
            [
                "javac",
                "--release",
                "25",
                "-d",
                cls.directory,
                *sorted((ROOT / "astro/galaxy").glob("*.java")),
                *sorted((ROOT / "myutil").glob("*.java")),
                ROOT / "scripts/OrbitReference.java",
            ],
            check=True,
            timeout=60,
        )
        cls.presets = {preset["name"]: preset for preset in cls.java("catalog")}

    @classmethod
    def java(cls, *args: str) -> list[Any]:
        output = subprocess.check_output(
            [
                "java",
                "--add-opens",
                "java.base/java.lang=ALL-UNNAMED",
                "-Djava.awt.headless=true",
                "-cp",
                cls.directory,
                "astro.galaxy.OrbitReference",
                *args,
            ],
            text=True,
            timeout=45,
        )
        result = json.loads(output.splitlines()[-1])
        assert isinstance(result, list)
        return result

    def test_all_thirteen_presets_follow_java_exactly(self) -> None:
        self.assertEqual(len(self.presets), 13)
        deployed = json.loads((ROOT / "build/site/presets.json").read_text())
        self.assertEqual(deployed, list(self.presets.values()))
        for name, preset in self.presets.items():
            with self.subTest(preset=name):
                model = create(json.dumps({"dt": preset["dt"]}), json.dumps(preset))
                before = 0
                for step, _, _, bodies, derivatives in self.java(
                    "trace", name, "LeapFrog", "", "0", "0", "1", "32", "128"
                ):
                    if step > before:
                        model.advance(step - before)
                    self.assertEqual(model.positions, [row[3:6] for row in bodies])
                    self.assertEqual(model.velocities, [row[6:9] for row in bodies])
                    self.assertEqual(model.acceleration, derivatives)
                    before = step

    def test_desktop_integrator_labels_all_run_the_same_update(self) -> None:
        args = ("", "0", "0", "1", "64")
        original = self.java("trace", "Sitnikov", "LeapFrog", *args)
        for label in ("TrapNewt", "Animate Only"):
            self.assertEqual(original, self.java("trace", "Sitnikov", label, *args))

    def test_dt_and_batch_validation(self) -> None:
        preset = json.dumps(self.presets["Sitnikov"])
        for params in ('{"dt":0}', '{"dt":true}', '{"dt":1}', '{"dt":"0.1"}'):
            with (
                self.subTest(params=params),
                self.assertRaisesRegex(ValueError, "time step"),
            ):
                create(params, preset)
        model = create('{"dt":0.0005}', preset)
        with self.assertRaisesRegex(ValueError, "steps"):
            model.advance(501)
        self.assertEqual(model.steps, 0)
