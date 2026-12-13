"""Append the name of every StatsPAI or statsmodels call made from outside those packages to $USAGE_LOG."""
import os, sys
path = os.environ.get("USAGE_LOG")
if path:
    M, T = sys.monitoring, 3
    HERE = os.path.dirname(__file__)
    PKG = (HERE + "/statspai/", HERE + "/statsmodels/")
    busy = [False]

    def start(code, offset):
        f = code.co_filename
        if not f.startswith(PKG) or code.co_name.startswith("<") or f.endswith(("_frame_input.py", "_lineage.py")):
            return M.DISABLE
        if busy[0]:
            return
        caller = sys._getframe(1).f_back
        while caller is not None and "_bootstrap" in caller.f_code.co_filename:     # StatsPAI's input wrapper
            caller = caller.f_back
        if caller is None:
            return
        g = caller.f_code.co_filename
        if g.startswith(HERE) or g.startswith("<frozen") or "/lib/python3" in g:
            return
        busy[0] = True
        try:
            name, loc = code.co_qualname, sys._getframe(1).f_locals
            if "<locals>" in name:
                for k in ("func", "fn", "f"):
                    if callable(loc.get(k)):
                        name = getattr(loc[k], "__name__", name)
                        break
            owner = loc.get("self")
            if owner is not None and "." in name:
                name = type(owner).__name__ + "." + code.co_name
            with open(path, "a") as out:
                out.write(f"{os.getpid()}\t{f[len(HERE)+1:]}\t{name}\n")
        except Exception:
            pass
        finally:
            busy[0] = False

    M.use_tool_id(T, "usage")
    M.register_callback(T, M.events.PY_START, start)
    M.set_events(T, M.events.PY_START)
