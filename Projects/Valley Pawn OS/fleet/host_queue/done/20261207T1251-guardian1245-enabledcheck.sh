python3 -c "
import json
d = json.load(open('/Users/joshuadavis/Library/Application Support/Claude/local-agent-mode-sessions/scheduled-tasks.json'))
tasks = d['scheduledTasks']
en = [t for t in tasks if t.get('enabled')]
print('total', len(tasks), 'enabled', len(en))
for t in en:
    import os
    name = os.path.basename(os.path.dirname(t.get('filePath','')))
    print(name, '| lastRunAt=', t.get('lastRunAt'), '| cron=', t.get('cronExpression') or t.get('schedule'))
"
