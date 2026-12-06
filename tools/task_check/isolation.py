"""Host-enforced local Blender workers and the restricted solver CLI configuration."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile


def permission_args(work, readable=()):
    entries = {":minimal": "read", str(Path(work).resolve()): "write"}
    for path in readable:
        entries[str(Path(path).resolve())] = "read"
    table = ", ".join(json.dumps(key) + "=" + json.dumps(value) for key, value in entries.items())
    return ["-c", "permissions.film_job={filesystem={" + table + "}, network={enabled=false}}"]


@contextmanager
def open_regular(source):
    """Open a hand-in without following links, blocking on a pipe or opening a device."""
    before = source.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise ValueError("The hand-in must be a regular file with a single link.")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(source, flags), "rb") as stream:
        after = os.fstat(stream.fileno())
        if not os.path.samestat(before, after) or not stat.S_ISREG(after.st_mode) or after.st_nlink != 1:
            raise ValueError("The hand-in changed during collection.")
        yield stream


def copy_regular(source, destination):
    with open_regular(source) as stream, destination.open("wb") as target:
        shutil.copyfileobj(stream, target)


def blender_bundle(exe):
    path = Path(exe).resolve(strict=True)
    return next((p for p in path.parents if p.suffix == ".app"), path.parent)


def native_command(exe, args, work, readable, grader_graphics=False):
    exe = Path(exe).resolve(strict=True)
    work = Path(work).resolve(strict=True)
    readable = [Path(p).resolve() for p in readable]
    if sys.platform == "darwin":
        literal = lambda p: "(literal " + json.dumps(str(p)) + ")"
        subtree = lambda p: "(subpath " + json.dumps(str(p)) + ")"
        policy = ["(version 1)", "(deny default)", '(import "system.sb")', "(system-graphics)",
                  "(allow process-exec " + literal(exe) + ")",
                  "(allow signal (target self))", "(allow process-info* (target self))",
                  '(allow mach-lookup (global-name "com.apple.CoreServices.coreservicesd") '
                  '(global-name "com.apple.DiskArbitration.diskarbitrationd"))',
                  "(allow file-read* file-map-executable " + subtree(blender_bundle(exe)) + ")",
                  "(allow file-read* file-write* " + subtree(work) + ")",
                  '(allow file-read* file-write* (literal "/dev/null"))',
                  '(allow file-read* (literal "/dev/urandom"))']
        if grader_graphics:
            policy.append('(allow mach-lookup (global-name "com.apple.windowserver.active") '
                          '(global-name "com.apple.coreservices.launchservicesd"))')
        for p in readable:
            policy.append("(allow file-read* " + (subtree(p) if p.is_dir() else literal(p)) + ")")
        ancestors = {parent for p in [work, exe, *readable] for parent in p.parents}
        policy.append("(allow file-read-metadata " + " ".join(literal(p) for p in sorted(ancestors)) + ")")
        return ["/usr/bin/sandbox-exec", "-p", "\n".join(policy), str(exe), *args]
    codex = shutil.which("codex")
    if not codex:
        raise RuntimeError("This platform requires a Codex CLI with permission-profile sandbox support.")
    return [codex, "sandbox", "-C", str(work), "-P", "film_job",
            *permission_args(work, [blender_bundle(exe), *readable]), "--", str(exe), *args]


def run_blender(exe, args, work, readable=(), timeout=600, grader_graphics=False):
    work = Path(work).resolve(strict=True)
    cmd = native_command(exe, ["-b", "--disable-autoexec", *args], work, readable, grader_graphics)
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "LANG", "LC_ALL") if k in os.environ}
    env.update(PATH=os.defpath, PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    # A new private runtime avoids preferences, add-ons and writable configuration from previous runs.
    with tempfile.TemporaryDirectory(prefix=".runtime-", dir=work) as runtime:
        for key in ("HOME", "USERPROFILE", "TMPDIR", "TEMP", "TMP", "BLENDER_USER_CONFIG",
                    "BLENDER_USER_SCRIPTS", "BLENDER_USER_EXTENSIONS", "XDG_CACHE_HOME"):
            env[key] = runtime
        with tempfile.TemporaryFile() as log:
            proc = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                  stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
            length = log.seek(0, os.SEEK_END)
            log.seek(max(0, length - 48 * 1024))
            output = log.read().decode("utf-8", "replace")
    return subprocess.CompletedProcess(cmd, proc.returncode, output, "")


def renderer_server(work, exe):
    return {"command": sys.executable,
            "args": ["-I", str(Path(__file__).with_name("solver_blender.py")), str(work), str(exe)],
            "cwd": str(work)}


def solver_command(agent, prompt, work, model, exe):
    server = renderer_server(work, exe)
    if agent == "codex":
        spec = "{command=" + json.dumps(server["command"]) + ",args=" + json.dumps(server["args"])
        spec += ",cwd=" + json.dumps(server["cwd"]) + ',tool_timeout_sec=360,required=true,enabled_tools=["blender"],tools={blender={approval_mode="approve"}}}'
        cmd = ["codex", "-a", "never", "exec", "--skip-git-repo-check", "--json", "--ephemeral",
               "--ignore-user-config", "--ignore-rules", "-C", str(work), *permission_args(work),
               "-c", 'default_permissions="film_job"', "-c", "mcp_servers.factory_blender=" + spec,
               "-c", 'web_search="disabled"', "-c", 'shell_environment_policy.inherit="none"',
               "-c", "project_doc_max_bytes=0"]
        for feature in ("apps", "plugins", "hooks", "browser_use", "computer_use", "multi_agent",
                        "unified_exec", "shell_tool"):
            cmd.extend(["--disable", feature])
        return cmd + (["-m", model] if model else []) + ["--", prompt]
    if agent == "claude":
        cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--permission-mode",
               "dontAsk", "--tools", "", "--allowedTools", "mcp__factory_blender__blender",
               "--mcp-config", json.dumps({"mcpServers": {"factory_blender": server}}),
               "--strict-mcp-config", "--no-chrome", "--no-session-persistence", "--setting-sources",
               "project", "--disable-slash-commands"]
        return cmd + (["--model", model] if model else []) + ["--", prompt]
    raise ValueError("Unknown solver CLI: " + str(agent))
