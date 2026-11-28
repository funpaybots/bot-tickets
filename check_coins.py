# -*- coding: utf-8 -*-
"""Проверка квитанции «лапки за тикет» в причине удаления канала (временная data)."""

import os
import re
import sys
import tempfile

TMP = tempfile.mkdtemp(prefix="coins_check_")
sys.path.insert(0, r"C:\Users\tomoe\Downloads\bot-tickets")

import storage
storage.DATA_DIR = os.path.join(TMP, "data")

from cogs import tickets as tc

fails = []


def check(name, cond, extra=""):
    print(("OK   " if cond else "FAIL ") + name + (f"  {extra}" if extra else ""))
    if not cond:
        fails.append(name)


class _Who:
    def __str__(self):
        return "Кекс#0001"


who = _Who()

# Обычный закрытый тикет с ответом: хелпер получает квитанцию
reason = tc._close_reason(who, {"user_id": 42, "answered_by_id": 777}, 100500)
check("reason keeps human text", reason.startswith("Тикет закрыт Кекс#0001"), reason)
check("reason has marker", tc.COIN_MARKER in reason, reason)
check("reason pays helper", reason.endswith("roet-coin:777:100500"), reason)

# Без ответа — платить некому
check(
    "no answer no marker",
    tc._close_reason(who, {"user_id": 42}, 100500) == "Тикет закрыт Кекс#0001",
    tc._close_reason(who, {"user_id": 42}, 100500),
)
check(
    "author answered self no marker",
    tc.COIN_MARKER not in tc._close_reason(who, {"user_id": 42, "answered_by_id": 42}, 100500),
)

# Мусор в данных не должен ломать закрытие
for bad in ("oops", None, 0, -5):
    out = tc._close_reason(who, {"user_id": 42, "answered_by_id": bad}, 100500)
    check(f"garbage {bad!r} no marker", tc.COIN_MARKER not in out, out)

# Формат, который читает verify-бот (staff_core.parse_coin_reason)
m = re.search(r"roet-coin:(\d+):(\d+)$", reason)
check("verify can parse", bool(m) and (int(m.group(1)), int(m.group(2))) == (777, 100500), str(m))

# Кириллица и сборка
t = open("cogs/tickets.py", encoding="utf-8").read()
cjk = len(re.findall(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]", t))
check("no CJK", cjk == 0, str(cjk))
check("build label", tc.BUILD == __import__("version").BUILD)

print(f"\nВсего провалов: {len(fails)}")
if fails:
    print("Провалились: " + ", ".join(fails))
sys.exit(1 if fails else 0)
