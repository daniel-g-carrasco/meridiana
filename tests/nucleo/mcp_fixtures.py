"""Private synthetic fixtures, never the application's default sample."""
import json
import os
import secrets
from pathlib import Path

from meridiana.core.model.model import Project, Building
from meridiana.data import project_archive


def make_private(path):
    if os.name == "nt":
        import win32api
        import win32con
        import win32security
        token = win32security.OpenProcessToken(win32api.GetCurrentProcess(), win32con.TOKEN_QUERY)
        try:
            user = win32security.GetTokenInformation(token, win32security.TokenUser)[0]
        finally:
            token.Close()
        acl = win32security.ACL()
        acl.AddAccessAllowedAce(win32security.ACL_REVISION, 0x1F01FF, user)
        win32security.SetNamedSecurityInfo(str(path), win32security.SE_FILE_OBJECT,
            win32security.OWNER_SECURITY_INFORMATION | win32security.DACL_SECURITY_INFORMATION |
            win32security.PROTECTED_DACL_SECURITY_INFORMATION, user, None, acl, None)
    else:
        path.chmod(0o600)


def fixture(root, *, reserved=False, policy="ask", archive=True, buildings=0):
    root = Path(root).absolute()
    root.mkdir(parents=True, exist_ok=True)
    profile = root / "profile"
    profile.mkdir(exist_ok=True)
    documents = root / "documents"
    documents.mkdir(exist_ok=True)
    path = documents / ("synthetic.mer" if archive else "synthetic.json")
    project = Project(name="MCP esempio", reserved=reserved)
    for n in range(buildings):
        project.buildings.append(Building(id=f"b{n}", name=f"MCP building {n} " + "synthetic " * 8,
            footprint=[[n * 12, 0], [n * 12 + 10, 0], [n * 12 + 10, 10], [n * 12, 10]]))
    if archive:
        project_archive.write(path, project.to_json(), keep_backup=False)
    else:
        path.write_text(json.dumps(project.to_json()), encoding="utf-8")
    handle = secrets.token_hex(16)
    allowlist = root / "allowlist.json"
    allowlist.write_text(json.dumps({"version": 1, "projects": [{"handle": handle, "path": str(path)}]}),
                         encoding="utf-8")
    make_private(allowlist)
    config_path = profile / "quick-profile" / "config" / "config.json"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps({"version": 41, "mcp_reserved_policy": policy}), encoding="utf-8")
    return path, profile, allowlist, handle
