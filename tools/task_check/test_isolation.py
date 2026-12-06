"""Regression checks for the hand-in boundary, local worker and solver CLI configuration."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from isolation import copy_regular, run_blender, solver_command, stage_reviewed_inputs


class SolverIsolation(unittest.TestCase):
    def test_handoff_rejects_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            original = folder / "original"
            original.write_text("scene")
            link = folder / "link"
            link.symlink_to(original)
            with self.assertRaises(ValueError):
                copy_regular(link, folder / "collected")
            copy_regular(original, folder / "collected")
            self.assertEqual((folder / "collected").read_text(), "scene")

    def test_staged_inputs_are_private_and_scene_specific(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "probe"
            work.mkdir()
            scene = root / "input.blend"
            scene.write_bytes(b"one scene")
            key = hashlib.sha256(scene.read_bytes()).hexdigest()
            store = root / ".trusted_verifier" / "camera"
            entry = store / key
            entry.mkdir(parents=True)
            (store / "different-scene").mkdir()
            (entry / "manifest.json").write_text("{}")
            (entry / "frame").write_bytes(b"original")
            stage_reviewed_inputs(root, scene, work)
            self.assertEqual([p.name for p in (work / "camera").iterdir()], [key])
            (work / "camera" / key / "frame").write_bytes(b"scratch edit")
            self.assertEqual((entry / "frame").read_bytes(), b"original")

    def test_agent_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            for agent in ("claude", "codex"):
                cmd = solver_command(agent, "plain test", Path(tmp), None, "/fake/blender")
                self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", cmd)
                self.assertNotIn("bypassPermissions", cmd)
                self.assertIn("factory_blender", " ".join(cmd))
                self.assertEqual(cmd[-1], "plain test")

    @unittest.skipUnless(os.environ.get("TEST_BLENDER"), "set TEST_BLENDER for the native boundary check")
    def test_native_room(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            room = root / "work"
            room.mkdir()
            private = root / "private"
            private.write_text("outside")
            script = room / "test.py"
            script.write_text("from pathlib import Path\nimport socket,bpy\n"
                              "try: Path(" + repr(str(private)) + ").read_bytes()\n"
                              "except PermissionError: pass\nelse: raise RuntimeError('outside read succeeded')\n"
                              "try: socket.socket().bind(('127.0.0.1',0))\n"
                              "except PermissionError: pass\nelse: raise RuntimeError('network was enabled')\n"
                              "sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1\n"
                              "sc.render.resolution_percentage=10;sc.cycles.use_denoising=False\n"
                              "sc.render.filepath=str(Path.cwd()/'render.png');bpy.ops.render.render(write_still=True)\n")
            out = run_blender(os.environ["TEST_BLENDER"], ["--factory-startup", "--python-exit-code", "1",
                              "--python", str(script)], room, timeout=60)
            self.assertEqual(out.returncode, 0, out.stdout)
            self.assertTrue((room / "render.png").is_file())


if __name__ == "__main__":
    unittest.main()
