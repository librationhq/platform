"""One owned loopback listener; no connect, accept, provider or target import."""
import errno
import json
import signal
import socket
import sys

assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode

def deadline(signum, frame):
    raise TimeoutError('The ten-second listener diagnostic expired.')

signal.signal(signal.SIGALRM, deadline)
signal.alarm(10)
record = {'platform': sys.platform, 'constants': {
    'SOL_SOCKET': socket.SOL_SOCKET, 'SO_ACCEPTCONN': socket.SO_ACCEPTCONN,
    'SO_TYPE': socket.SO_TYPE, 'SOCK_STREAM': socket.SOCK_STREAM}, 'stages': []}
try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as owned:
        owned.settimeout(1)
        for stage in ('new', 'bound', 'listening'):
            if stage == 'bound': owned.bind(('127.0.0.1', 0))
            if stage == 'listening': owned.listen(1)
            item = {'stage': stage, 'address': owned.getsockname(),
                    'type': owned.getsockopt(socket.SOL_SOCKET, socket.SO_TYPE)}
            try:
                item['acceptconn'] = owned.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
            except OSError as exc:
                item['acceptconn_error'] = {'errno': exc.errno, 'code': errno.errorcode.get(exc.errno)}
            record['stages'].append(item)
    record['socket_closed'] = owned.fileno() == -1
finally:
    signal.alarm(0)
print(json.dumps(record, indent=2))
