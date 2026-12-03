#!/opt/jupyter/bin/python3
import json
import os
import re
import subprocess
import tempfile
from ipykernel.kernelbase import Kernel


PHP_KEYWORDS = [
    "abstract", "and", "array", "as", "break", "callable", "case", "catch",
    "class", "clone", "const", "continue", "declare", "default", "do", "echo",
    "else", "elseif", "empty", "enddeclare", "endfor", "endforeach", "endif",
    "endswitch", "endwhile", "enum", "eval", "exit", "extends", "false",
    "final", "finally", "fn", "for", "foreach", "function", "global", "goto",
    "if", "implements", "include", "include_once", "instanceof", "interface",
    "isset", "list", "match", "namespace", "new", "null", "or", "print",
    "print_r", "private", "protected", "public", "readonly", "require",
    "require_once", "return", "static", "switch", "throw", "trait", "true",
    "try", "unset", "use", "var", "var_dump", "while", "xor", "yield",
]


class PHPKernel(Kernel):
    implementation = "php_kernel"
    implementation_version = "1.0"
    language = "php"
    language_version = "8.5"
    language_info = {
        "name": "php",
        "mimetype": "text/x-php",
        "file_extension": ".php",
    }
    banner = "PHP 8.5 Jupyter Kernel (custom)"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._internal_funcs = self._load_internal_functions()
        self._seen_vars = set()
        self._seen_funcs = set()

    def _load_internal_functions(self):
        try:
            out = subprocess.check_output(
                ["php", "-r", 'echo json_encode(get_defined_functions()["internal"]);'],
                text=True,
                timeout=5,
            )
            return sorted(set(json.loads(out)))
        except Exception:
            return []

    def _index_symbols(self, code):
        for var in re.findall(r"\$[a-zA-Z_\x80-\xff][a-zA-Z0-9_\x80-\xff]*", code):
            self._seen_vars.add(var)
        for fn in re.findall(r"function\s+&?\s*([a-zA-Z_\x80-\xff][a-zA-Z0-9_\x80-\xff]*)", code):
            self._seen_funcs.add(fn)

    def do_execute(self, code, silent, store_history=True, user_expressions=None, allow_stdin=False):
        self._index_symbols(code)
        stripped = code.lstrip()
        php_code = code if stripped.startswith("<?") else "<?php\n" + code + "\n"

        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".php", delete=False, encoding="utf-8") as f:
                f.write(php_code)
                tmp_path = f.name

            proc = subprocess.run(
                ["php", "-d", "display_errors=1", "-d", "error_reporting=E_ALL", tmp_path],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if not silent:
                if proc.stdout:
                    self.send_response(
                        self.iopub_socket,
                        "stream",
                        {"name": "stdout", "text": proc.stdout},
                    )
                if proc.stderr:
                    stderr_clean = proc.stderr.replace(tmp_path, "cell.php")
                    self.send_response(
                        self.iopub_socket,
                        "stream",
                        {"name": "stderr", "text": stderr_clean},
                    )

            if proc.returncode != 0:
                return {
                    "status": "error",
                    "execution_count": self.execution_count,
                    "ename": "PHPError",
                    "evalue": f"Exit code {proc.returncode}",
                    "traceback": [],
                }

            return {
                "status": "ok",
                "execution_count": self.execution_count,
                "payload": [],
                "user_expressions": {},
            }
        except subprocess.TimeoutExpired:
            if not silent:
                self.send_response(
                    self.iopub_socket,
                    "stream",
                    {"name": "stderr", "text": "Timeout (30s) dépassé — boucle infinie ?\n"},
                )
            return {
                "status": "error",
                "execution_count": self.execution_count,
                "ename": "TimeoutError",
                "evalue": "Execution timed out after 30s",
                "traceback": [],
            }
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def do_complete(self, code, cursor_pos):
        self._index_symbols(code)
        prefix_region = code[:cursor_pos]
        m = re.search(r"(\$?[a-zA-Z_\x80-\xff][a-zA-Z0-9_\x80-\xff]*)$", prefix_region)
        if not m:
            return {
                "matches": [],
                "cursor_start": cursor_pos,
                "cursor_end": cursor_pos,
                "metadata": {},
                "status": "ok",
            }

        token = m.group(1)
        start = cursor_pos - len(token)

        if token.startswith("$"):
            candidates = sorted(v for v in self._seen_vars if v.startswith(token))
        else:
            pool = sorted(set(PHP_KEYWORDS) | self._seen_funcs | set(self._internal_funcs))
            candidates = [c for c in pool if c.startswith(token)]

        return {
            "matches": candidates[:50],
            "cursor_start": start,
            "cursor_end": cursor_pos,
            "metadata": {},
            "status": "ok",
        }


if __name__ == "__main__":
    from ipykernel.kernelapp import IPKernelApp
    IPKernelApp.launch_instance(kernel_class=PHPKernel)
