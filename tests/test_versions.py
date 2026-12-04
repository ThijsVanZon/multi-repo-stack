import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from mrs import git, versions
from mrs.versions import Version, VersionError


@unittest.skipUnless(os.name == "nt", "batch launchers are a Windows-only resolution hazard")
class LauncherTests(unittest.TestCase):
    def test_batch_launcher_for_git_is_refused(self):
        """Portability: a .cmd shim resolved ahead of git.exe is refused rather than run through a shell."""
        with tempfile.TemporaryDirectory(prefix="mrs launcher ") as shim:
            (Path(shim) / "git.cmd").write_text("@echo off\r\necho shim\r\n", encoding="ascii")
            git.executable.cache_clear()
            self.addCleanup(git.executable.cache_clear)
            with mock.patch.dict(os.environ, {"PATH": shim + os.pathsep + os.environ["PATH"],
                                              "PATHEXT": ".CMD;.EXE"}):
                with self.assertRaises(git.GitError) as caught:
                    git.executable()
            self.assertIn("resolves to the batch launcher git.cmd", str(caught.exception))


class ResolutionTests(unittest.TestCase):
    def test_git_in_the_working_directory_or_a_relative_path_entry_is_never_run(self):
        """Portability: only absolute PATH entries name git; a git planted in the working directory (Windows
        searches it implicitly) or behind a relative entry such as `.`, or on Windows a rooted, driveless one, is
        never run."""
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory(prefix="mrs planted ") as planted:
            fake = Path(planted) / ("git.exe" if os.name == "nt" else "git")
            fake.write_bytes(b"")
            fake.chmod(0o755)
            os.chdir(planted)
            try:
                entries = [("working directory", os.environ["PATH"]),
                           ("relative entry", os.curdir + os.pathsep + os.environ["PATH"])]
                if os.name == "nt":  # `\tools` is relative to the current drive; os.path.isabs accepts it before 3.13
                    driveless = os.path.splitdrive(planted)[1]
                    entries.append(("driveless entry", driveless + os.pathsep + os.environ["PATH"]))
                for name, path in entries:
                    with self.subTest(name), mock.patch.dict(os.environ, {"PATH": path}):
                        git.executable.cache_clear()
                        self.assertFalse(os.path.samefile(os.path.dirname(git.executable()), planted))
            finally:
                os.chdir(cwd)
                git.executable.cache_clear()


class VersionTests(unittest.TestCase):
    def test_canonical_versions_parse_and_others_fail(self):
        """Unsupported: malformed versions fail clearly."""
        self.assertEqual(versions.parse("26.1.0"), Version(26, 1, 0))
        self.assertEqual(str(versions.parse("05.12.3")), "05.12.3")
        for text in ("26.01.0", "v26.1.0", "26.1", "26.0.0", "2026.1.0", "26.1.0-rc1", "26.1.00", " 26.1.0"):
            with self.subTest(text=text), self.assertRaises(VersionError):
                versions.parse(text)

    def test_version_file_requires_one_final_newline(self):
        """Unsupported: VERSION holds the canonical value and a single final newline, nothing else."""
        self.assertEqual(versions.parse_file(b"26.1.0\n"), Version(26, 1, 0))
        for data in (b"26.1.0", b"26.1.0\r\n", b"26.1.0\n\n", b"\xef\xbb\xbf26.1.0\n"):
            with self.subTest(data=data), self.assertRaises(VersionError):
                versions.parse_file(data)

    def test_next_line_calendar_rule(self):
        """Time: same year increments RELEASE; a later year opens YY.1.0; an open line keeps its name."""
        self.assertEqual(str(versions.next_line(Version(26, 1, 0), date(2026, 12, 31))), "26.2.0")
        self.assertEqual(str(versions.next_line(Version(26, 2, 0), date(2027, 1, 1))), "27.1.0")
        self.assertEqual(str(versions.next_line(Version(26, 9, 0), date(2026, 5, 1))), "26.10.0")
        with self.assertRaises(VersionError):
            versions.next_line(Version(27, 1, 0), date(2026, 12, 31))  # clock rollback needs explanation
        with self.assertRaises(VersionError):
            versions.next_line(Version(26, 1, 1), date(2026, 6, 1))  # patch releases are unsupported

    def test_numeric_not_lexicographic_ordering(self):
        """Conflicts: versions order numerically."""
        self.assertLess(versions.parse("26.9.0"), versions.parse("26.10.0"))
        self.assertLess(versions.parse("26.10.0"), versions.parse("27.1.0"))
