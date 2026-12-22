# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

# BEGIN DARK ELF RELEASE FEATURE DEFAULTS
import os as _darkelf_release_os
_darkelf_release_os.environ.setdefault('DARKELF_COMPATIBILITY_PREVIEW', '1')
_darkelf_release_os.environ.setdefault('DARKELF_ADVANCED_PRECEDENCE', '1')
_darkelf_release_os.environ.setdefault('DARKELF_REMOVEPARAM', '1')
_darkelf_release_os.environ.setdefault('DARKELF_REDIRECT', '1')
_darkelf_release_os.environ.setdefault('DARKELF_PROCEDURAL', '1')
_darkelf_release_os.environ.setdefault('DARKELF_DYNAMIC_PROCEDURAL', '0')
_darkelf_release_os.environ.setdefault('DARKELF_EXPANDED_SCRIPTLETS', '0')
del _darkelf_release_os
# END DARK ELF RELEASE FEATURE DEFAULTS
from shadow.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
