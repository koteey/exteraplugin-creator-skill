17. PYTHON PACKAGES AND PIP
===========================

Python 3.11. Preinstalled packages: beautifulsoup4, debugpy, lxml, packaging, pillow, requests, PyYAML.
Distribution names may differ from import names: beautifulsoup4 -> bs4, pillow -> PIL, PyYAML -> yaml.
Regular __requirements__ is a list of PEP 508 strings. The PIP controller uses PyPI metadata and pure-Python *-none-any.whl wheels, with shared libraries; shared version conflicts are possible.
Unused shared dependencies are cleaned up when plugins are removed. Network installation requires internet access. Complex markers/extras may have limited support.
Do not promise installation of numpy/pandas/scipy/cryptography/opencv or desktop manylinux/macOS/Windows wheels through this controller.
Preinstalled lxml/Pillow does not imply that arbitrary native packages can be installed from PyPI.
Errors: No pure-Python wheel found, Dependency conflict, Package not found. Do not try to solve native ABI incompatibility with random pip installs.
Elyx bundled wheels use a separate mechanism, but native artifacts still must match Python 3.11, Android, and the ABI. Prefer verified pure-Python wheels by default.
Pin/constrain important dependencies, respect licenses/notices, and do not bundle secrets.



22. ELYX: DEPENDENCIES
======================

Three mechanisms: PIP requirements string, bundled wheels, required-plugin mapping. Choose the smallest necessary mechanism.
PIP dependencies are installed before importing the entry module; paths are added to sys.path.
refmap wheels points to a directory containing direct .whl children. The engine extracts them into plugin-specific local storage, skips the same filename stem, removes stale extracted directories, and adds paths.
When wheel content changes, change its version/filename. Do not overwrite the same name and expect a refresh.
A small source library may be vendored as a package inside the project without a wheel; it is namespaced and participates in reload.
requires checks availability; it does NOT create a stable Python inter-plugin API. Do not import another plugin's private ElyxPlugins namespace; communication needs a separate contract.
Removing a plugin asks the host to uninstall PIP dependencies while considering shared use; changing the ID changes the scope.
Treat dependencies as executable code: verify wheels, preserve licenses, pin/constrain versions, and test clean installation/update/removal. Path-traversal rejection does not make an untrusted wheel safe.
