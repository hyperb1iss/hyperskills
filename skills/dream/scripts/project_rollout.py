"""Project visible messages for one exact working directory in a selected Codex rollout."""
import argparse
import hashlib
import json
from pathlib import Path


def project(args):
    offset = 0
    expected = None
    if args.after is not None:
        size, expected = args.after.split(':', 1)
        offset = int(size)
        if offset <= 0:
            raise ValueError('invalid checkpoint')
    if args.from_line is not None and args.from_line < 1:
        raise ValueError('invalid position')
    digest = hashlib.sha256(json.dumps([args.cwd, args.from_line]).encode())
    position = number = 0
    partial = False
    session = cwd = None
    with args.file.open('rb') as source:
        for number, raw in enumerate(source, 1):
            if not raw.endswith(b'\n'):
                partial = True
                break
            digest.update(raw)
            position += len(raw)
            if expected is not None and position >= offset:
                if position != offset or digest.hexdigest() != expected:
                    raise ValueError('prefix or selection changed')
                expected = None
            record = json.loads(raw)
            kind = record['type']
            if kind not in ('session_meta', 'turn_context', 'response_item'):
                continue
            data = record['payload']
            if kind == 'session_meta':
                if session or not data.get('id'):
                    raise ValueError('expected a single session id')
                session = data['id']
                cwd = data.get('cwd')
                if args.from_line is None and any(data.get(k) is not None for k in
                                                  ('history_base', 'subagent_history_start_ordinal', 'forked_from_id')):
                    raise ValueError('verify the first non-inherited line and supply --from-line')
            elif kind == 'turn_context':
                cwd = data.get('cwd')
            elif (position > offset and number >= (args.from_line or 1) and session and cwd == args.cwd
                  and data['type'] == 'message' and data['role'] in ('user', 'assistant')
                  and data.get('channel') in (None, 'commentary', 'final')):
                text = [part['text'] for part in data['content'] if part['type'] in ('input_text', 'output_text')]
                if text:
                    print(json.dumps(dict(session=session, line=number, cwd=cwd, time=record.get('timestamp'),
                                          role=data['role'], text='\n'.join(text))))
    if expected is not None or not session or number < (args.from_line or 1):
        raise ValueError('truncated prefix, missing session or starting line beyond end')
    print(json.dumps(dict(session=session, checkpoint=f'{position}:{digest.hexdigest()}', partial_tail=partial)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--cwd', required=True)
    parser.add_argument('--from-line', type=int, help='first verified line of new history, counting from 1')
    parser.add_argument('--after', help='previous checkpoint for this file and selection')
    try:
        project(parser.parse_args())
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.error(str(error))
