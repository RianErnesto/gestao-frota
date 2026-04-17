#!/usr/bin/env python
import os
import sys

VERBOSE_TEST_LEVEL = "2"


def main():
    is_test_command = "test" in sys.argv
    settings_module = "fleet_api.settings_test" if is_test_command else "fleet_api.settings"
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", settings_module)

    if is_test_command and not any(arg.startswith(("-v", "--verbosity")) for arg in sys.argv):
        sys.argv += ["-v", VERBOSE_TEST_LEVEL]

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
