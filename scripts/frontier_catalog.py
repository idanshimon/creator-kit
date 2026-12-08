"""Read available Copilot CLI model IDs via ACP. No inference prompt or default changes."""
import asyncio
import json
from pathlib import Path
import sys
import tempfile


async def catalog():
    with tempfile.TemporaryDirectory() as work:
        proc = await asyncio.create_subprocess_exec('copilot', '--acp', '--no-custom-instructions',
            '--disable-builtin-mcps', cwd=work, stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL, limit=4*1024*1024)
        assert proc.stdin is not None and proc.stdout is not None
        writer, reader = proc.stdin, proc.stdout
        async def rpc(i, method, params):
            writer.write((json.dumps(dict(jsonrpc='2.0', id=i, method=method, params=params))+'\n').encode())
            await writer.drain()
            while line := await reader.readline():
                reply = json.loads(line)
                if reply.get('id') == i and ('result' in reply or 'error' in reply):
                    if 'error' in reply:
                        raise ValueError(f'ACP rejected {method}; check CLI version and sign-in')
                    return reply['result']
            raise ValueError('ACP stopped before returning a model catalog')
        try:
            await rpc(1, 'initialize', {'protocolVersion':1, 'clientCapabilities':{}})
            result = await rpc(2, 'session/new', {'cwd':str(Path(work).resolve()), 'mcpServers':[]})
            models = result.get('models',{}).get('availableModels',[])
            records = [{k:m[k] for k in ('modelId','name','description') if k in m} for m in models if m.get('modelId')]
            if not records:
                raise ValueError('No model IDs advertised; do not infer availability')
            return records
        finally:
            if proc.returncode is None:
                proc.kill()
            await proc.wait()


if __name__ == '__main__':
    try:
        print(json.dumps(asyncio.run(asyncio.wait_for(catalog(), 45)), indent=2))
    except (OSError, ValueError, asyncio.TimeoutError) as e:
        sys.exit(f'Catalog unavailable: {e or "timed out"}')
