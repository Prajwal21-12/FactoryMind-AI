# Omniverse integration

The prototype generates a standards-based USDA scene file. Open `data/factorymind.usda` in Omniverse USD Composer or an installed Kit application. `factorymind_live.py` demonstrates how an application-side bridge can update custom attributes and display colors.

This is not a running Nucleus connector: live collaboration requires an Omniverse installation, a configured Nucleus service and an authenticated Kit extension or event bridge. The browser 3D twin is a separate React Three Fiber visualization. The Python `usd-core` package can author USD files but does not install Omniverse or Isaac Sim.
