import os
import sys
import unittest

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src import system


class TestSystemPaths(unittest.TestCase):

    def test_source_mode_paths(self):
        project_root = system.get_project_root()
        data_dir = system.get_data_dir()
        includes_dir = system.get_includes_dir()

        self.assertEqual(data_dir, os.path.join(project_root, 'data'))
        self.assertEqual(includes_dir, os.path.join(project_root, 'includes'))
        self.assertEqual(
            system.get_data_path('wrestlers.json'),
            os.path.join(project_root, 'data', 'wrestlers.json')
        )
        self.assertEqual(
            system.get_includes_path('tmp', 'test.txt'),
            os.path.join(project_root, 'includes', 'tmp', 'test.txt')
        )

    def test_frozen_mode_paths_with_meipass(self):
        old_frozen = getattr(sys, 'frozen', None)
        old_exec = getattr(sys, 'executable', None)
        old_meipass = getattr(sys, '_MEIPASS', None)

        try:
            sys.frozen = True
            fake_exec = os.path.abspath(os.path.join('C:', 'app', 'SlamSim.exe')) if os.name == 'nt' else '/app/SlamSim'
            fake_meipass = os.path.abspath(os.path.join('C:', 'tmp', '_MEI1234')) if os.name == 'nt' else '/tmp/_MEI1234'

            sys.executable = fake_exec
            sys._MEIPASS = fake_meipass

            exec_dir = os.path.dirname(fake_exec)

            self.assertEqual(system.get_data_dir(), os.path.join(exec_dir, 'data'))
            self.assertEqual(system.get_includes_dir(), os.path.join(fake_meipass, 'includes'))
            self.assertEqual(
                system.get_data_path('events', 'e1.json'),
                os.path.join(exec_dir, 'data', 'events', 'e1.json')
            )
            self.assertEqual(
                system.get_includes_path('league_logo.png'),
                os.path.join(fake_meipass, 'includes', 'league_logo.png')
            )
        finally:
            if old_frozen is None:
                del sys.frozen
            else:
                sys.frozen = old_frozen

            if old_exec is None:
                del sys.executable
            else:
                sys.executable = old_exec

            if old_meipass is None:
                if hasattr(sys, '_MEIPASS'):
                    del sys._MEIPASS
            else:
                sys._MEIPASS = old_meipass

    def test_frozen_mode_paths_without_meipass(self):
        old_frozen = getattr(sys, 'frozen', None)
        old_exec = getattr(sys, 'executable', None)
        old_meipass = getattr(sys, '_MEIPASS', None)

        try:
            sys.frozen = True
            fake_exec = os.path.abspath(os.path.join('C:', 'app', 'SlamSim.exe')) if os.name == 'nt' else '/app/SlamSim'
            sys.executable = fake_exec
            if hasattr(sys, '_MEIPASS'):
                del sys._MEIPASS

            exec_dir = os.path.dirname(fake_exec)

            self.assertEqual(system.get_data_dir(), os.path.join(exec_dir, 'data'))
            self.assertEqual(system.get_includes_dir(), os.path.join(exec_dir, 'includes'))
        finally:
            if old_frozen is None:
                del sys.frozen
            else:
                sys.frozen = old_frozen

            if old_exec is None:
                del sys.executable
            else:
                sys.executable = old_exec

            if old_meipass is not None:
                sys._MEIPASS = old_meipass


if __name__ == '__main__':
    unittest.main()
