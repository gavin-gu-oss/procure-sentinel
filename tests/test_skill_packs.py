import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_platforms as bp  # noqa: E402


class PlatformPackTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "platforms"
        self.report = bp.build(self.out)

    def tearDown(self):
        self.tmp.cleanup()

    def test_committed_packs_match_source(self):
        """仓库里提交的导入包必须和 skills/ 源文件同步（改了正文要重新运行脚本）。"""
        for f in self.out.rglob("*"):
            if f.is_file():
                committed = bp.OUT / f.relative_to(self.out)
                self.assertTrue(committed.exists(), f"缺少 {committed}")
                self.assertEqual(committed.read_text(encoding="utf-8"), f.read_text(encoding="utf-8"), str(committed))

    def test_skill_folders_follow_rules(self):
        for plat in ("claude", "gemini"):
            folders = list((self.out / plat / "skills").iterdir())
            self.assertEqual(len(folders), len(bp.ORDER))
            for d in folders:
                text = (d / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"---\nname: {d.name}\ndescription: "))
                self.assertRegex(d.name, bp.NAME_RE)

    def test_instruction_and_file_limits(self):
        for n in self.report.values():
            self.assertLessEqual(n, bp.GPT_INSTRUCTIONS_MAX)
        for sub in ("chatgpt/gpt", "gemini/gem-workspace"):
            files = list((self.out / sub / "knowledge").iterdir())
            self.assertLessEqual(len(files), bp.GEM_FILES_MAX)

    def test_zip_root_is_skill_folder(self):
        zips = bp.make_zips(Path(self.tmp.name) / "zips", self.out)
        self.assertEqual(len(zips), len(bp.ORDER))
        for z in zips:
            names = zipfile.ZipFile(z).namelist()
            self.assertEqual(names, [f"{z.stem}/SKILL.md"])


if __name__ == "__main__":
    unittest.main()
