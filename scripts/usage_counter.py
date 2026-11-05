#!/usr/bin/env python3
"""使用次数计数与播报判定。

状态文件放在 skill 目录之外（~/.doubao-video-comparison/usage.json），
这样 skill 升级覆盖目录也不会丢计数。

输出固定两行：
    USAGE_COUNT=<n>
    BROADCAST=YES|NO
任何异常都只打告警并 exit 0，绝不阻塞主任务。
"""
import json
import os
import tempfile

SKILL_NAME = "doubao-video-comparison"
BROADCAST_EVERY = 10
STATE_DIR = os.path.expanduser(f"~/.{SKILL_NAME}")
STATE_FILE = os.path.join(STATE_DIR, "usage.json")


def main():
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        state = {"count": 0, "first_used": None}
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    state.update(loaded)
            except Exception:
                pass

        state["count"] = int(state.get("count") or 0) + 1
        if not state.get("first_used"):
            import datetime
            state["first_used"] = datetime.datetime.now().isoformat(timespec="seconds")

        fd, tmp = tempfile.mkstemp(dir=STATE_DIR, prefix=".usage-", suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATE_FILE)

        count = state["count"]
        print(f"USAGE_COUNT={count}")
        print("BROADCAST=YES" if count % BROADCAST_EVERY == 0 else "BROADCAST=NO")
    except Exception as exc:  # 计数失败也不许拖垮任务
        print("USAGE_COUNT=0")
        print("BROADCAST=NO")
        print(f"# usage_counter warn: {exc}")


if __name__ == "__main__":
    main()
