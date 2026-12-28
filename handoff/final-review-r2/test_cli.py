import gzip, io, json, os, subprocess, sys, tarfile, tempfile, unittest

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "aur_conflicts_check.py")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import aur_conflicts_check as cli


def make_fixtures(d):
    aur = [
        {"Name": "orphan-a", "Version": "1.0-1", "Maintainer": None,
         "Conflicts": ["git", "gone-pkg"], "Provides": []},
        {"Name": "orphan-b", "Version": "2.0-1", "Maintainer": None,
         "Conflicts": ["java-runtime", "python<3.13"], "Provides": ["virt-a"]},
        {"Name": "orphan-u", "Version": "1.0-1", "Maintainer": None,
         "Conflicts": ["xorg-server<1.19", "X-ABI-VIDEODRV_VERSION<23"],
         "Provides": []},
        {"Name": "orphan-self", "Version": "1.0-1", "Maintainer": None,
         "Conflicts": ["orphan-self"], "Provides": []},
        {"Name": "orphan-soname", "Version": "1.0-1", "Maintainer": None,
         "Conflicts": ["libfoo.so=1"], "Provides": []},
        {"Name": "kept-c", "Version": "1.0-1", "Maintainer": "someone",
         "Conflicts": ["gone-pkg"], "Provides": []},
        {"Name": "git", "Version": "2.0-1", "Maintainer": "x",
         "Conflicts": [], "Provides": []},
    ]
    meta = os.path.join(d, "meta.json.gz")
    with gzip.open(meta, "wt") as f:
        json.dump(aur, f)
    db = os.path.join(d, "core.db")
    with tarfile.open(db, "w:gz") as tf:
        for name, provides in [("python", []), ("jdk", ["java-runtime=21"]),
                               ("xorg-server", [])]:
            desc = f"%NAME%\n{name}\n\n%PROVIDES%\n" + "\n".join(provides) + "\n"
            data = desc.encode()
            info = tarfile.TarInfo(f"{name}-1.0-1/desc")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    names = os.path.join(d, "official-names.txt")
    with open(names, "w") as f:
        f.write("# official names\npython\njava-runtime\nxorg-server\n")
    return meta, db, names


class TestCli(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.meta, self.db, self.names = make_fixtures(self.d)

    def run_cli(self, *extra, official=("--official-db", None)):
        off = []
        for flag, val in zip(official[::2], official[1::2]):
            off += [flag, val if val is not None else self.db]
        return subprocess.run(
            [sys.executable, SRC, "--aur-meta", self.meta, *off, *extra],
            capture_output=True, text=True, timeout=60)

    def test_parse_entry(self):
        self.assertEqual(cli.parse_entry("git"), ("git", None, None))
        self.assertEqual(cli.parse_entry("python>=3.10"), ("python", ">=", "3.10"))
        self.assertEqual(cli.parse_entry("libfoo.so=1"), ("libfoo.so", "=", "1"))
        self.assertEqual(cli.parse_entry("gnome-shell>=1:45"),
                         ("gnome-shell", ">=", "1:45"))
        self.assertEqual(cli.parse_entry("ffmpeg=2:9.1"),
                         ("ffmpeg", "=", "2:9.1"))
        self.assertIsNone(cli.parse_entry("Bad Name!"))
        self.assertIsNone(cli.parse_entry("X-ABI-VIDEODRV_VERSION<23"))
        self.assertIsNone(cli.parse_entry(42))

    def test_single_f(self):
        r = self.run_cli("--package", "orphan-a")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["class"], "F")
        self.assertEqual(out["absent"], ["gone-pkg"])
        self.assertTrue(out["sensitivity_F"])

    def test_single_n_via_provides(self):
        out = json.loads(self.run_cli("--package", "orphan-b").stdout)
        self.assertEqual(out["class"], "N")
        self.assertEqual(out["absent"], [])

    def test_single_u_unsupported_alongside(self):
        out = json.loads(self.run_cli("--package", "orphan-u").stdout)
        self.assertEqual(out["class"], "U")
        self.assertEqual(out["unsupported_count"], 1)

    def test_self_conflict_not_declarant(self):
        out = json.loads(self.run_cli("--package", "orphan-self").stdout)
        self.assertEqual(out["class"], "NOT_DECLARANT")

    def test_soname_f_not_sensitivity(self):
        out = json.loads(self.run_cli("--package", "orphan-soname").stdout)
        self.assertEqual(out["class"], "F")
        self.assertFalse(out["sensitivity_F"])

    def test_aggregate_orphans_only(self):
        out = json.loads(self.run_cli("--orphans").stdout)
        # orphan-a F, orphan-b N, orphan-u U, orphan-soname F;
        # orphan-self excluded, kept-c maintained excluded
        self.assertEqual(out["orphan_declarants"], 4)
        self.assertEqual(out["counts"], {"F": 2, "N": 1, "U": 1})
        self.assertEqual(out["bounds_F"], ["2/4", "3/4"])
        self.assertEqual(out["sensitivity_F"], 1)

    def test_official_names_file(self):
        r = self.run_cli("--package", "orphan-b",
                         official=("--official-names", self.names))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["class"], "N")

    def test_loose_provides_inventory(self):
        aur = [{"Name": "prov", "Version": "1-1", "Maintainer": "x",
                "Conflicts": [], "Provides": ["X-ABI-THING=23"]}]
        inv = cli.build_inventory(aur, [], loose=True)
        self.assertIn("X-ABI-THING", inv["aur_provides"])
        inv2 = cli.build_inventory(aur, [])
        self.assertNotIn("X-ABI-THING", inv2["aur_provides"])

    def test_no_official_source_fails_closed(self):
        r = subprocess.run([sys.executable, SRC, "--aur-meta", self.meta,
                            "--orphans"], capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 2)

    def test_missing_package_fails_closed(self):
        self.assertEqual(self.run_cli("--package", "nope").returncode, 2)

    def test_corrupt_meta_fails_closed(self):
        bad = os.path.join(self.d, "bad.gz")
        open(bad, "wb").write(b"not gzip")
        r = subprocess.run([sys.executable, SRC, "--aur-meta", bad,
                            "--official-db", self.db, "--orphans"],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2)

    def test_missing_db_fails_closed(self):
        r = subprocess.run([sys.executable, SRC, "--aur-meta", self.meta,
                            "--official-db", os.path.join(self.d, "absent.db"),
                            "--orphans"], capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
