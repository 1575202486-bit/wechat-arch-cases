# ASCII launcher - avoids CMD mangling Chinese filenames
import os
import runpy

os.chdir(os.path.dirname(os.path.abspath(__file__)))
target = os.path.join(os.path.dirname(__file__), "公众号助手.py")
if not os.path.isfile(target):
    raise SystemExit(f"Missing: {target}")
runpy.run_path(target, run_name="__main__")
