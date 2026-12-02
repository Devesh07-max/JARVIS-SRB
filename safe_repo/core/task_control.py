"""Per-user task registry used by /cancel for detached feature tasks."""
import asyncio
from collections import defaultdict

_USER_TASKS = defaultdict(set)

def register_user_task(user_id, task=None):
    task = task or asyncio.current_task()
    if task is None:
        return None
    uid = int(user_id)
    tasks = _USER_TASKS[uid]
    tasks.add(task)
    task.add_done_callback(lambda done, u=uid: _discard(u, done))
    return task

def _discard(user_id, task):
    tasks = _USER_TASKS.get(user_id)
    if tasks is not None:
        tasks.discard(task)
        if not tasks:
            _USER_TASKS.pop(user_id, None)

async def cancel_user_tasks(user_id):
    uid = int(user_id)
    current = asyncio.current_task()
    tasks = [t for t in list(_USER_TASKS.get(uid, ())) if t is not current and not t.done()]
    for task in tasks:
        task.cancel()
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)
    return len(tasks)
