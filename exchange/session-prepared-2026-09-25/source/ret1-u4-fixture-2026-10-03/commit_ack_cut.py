"""Owned loopback PostgreSQL ACK-cut fixture. SOURCE ONLY / UNRUN.

Frames are relayed unchanged and never recorded. A cut is armed only after the
real target PREPARED result. Missing cuts close before forwarding COMMIT;
retained cuts close only after native CommandComplete COMMIT from the server.
No result row/exception is forged and no retained row is deleted. TLS is refused;
future owned DSN must explicitly select sslmode=disable and reviewed loopback.
"""
from __future__ import annotations
import socket
import selectors
from threading import Thread,Event

class CutReadiness(RuntimeError):pass

class CommitAckCut:
    def __init__(self,*,upstream_host,upstream_port,variant,timeout=15,max_frame=16777216):
        if upstream_host!='127.0.0.1' or type(upstream_port) is not int or not 1<=upstream_port<=65535:
            raise CutReadiness('RET1_CUT_UPSTREAM_NOT_OWNED_LOOPBACK')
        if variant not in ('retained','missing'):raise CutReadiness('RET1_CUT_VARIANT')
        self.target=(upstream_host,upstream_port);self.variant=variant;self.timeout=timeout;self.max_frame=max_frame
        self.armed=Event();self.done=Event();self.errors=[];self.receipt=[];self.sockets=[];self.thread=None
    def start(self):
        listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM);self.sockets.append(listener)
        listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,0)
        listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(self.timeout)
        self.port=listener.getsockname()[1]
        self.thread=Thread(target=self._run,args=(listener,),name='ret1-owned-ack-cut',daemon=False);self.thread.start()
        return self.port
    def arm(self):self.armed.set()
    def _exact(self,conn,count):
        out=bytearray()
        while len(out)<count:
            part=conn.recv(count-len(out))
            if not part:raise EOFError('RET1_CUT_PEER_EOF')
            out.extend(part)
        return bytes(out)
    def _frame(self,conn):
        tag=self._exact(conn,1);size=self._exact(conn,4);length=int.from_bytes(size,'big')
        if not 4<=length<=self.max_frame:raise CutReadiness('RET1_CUT_FRAME_LIMIT')
        body=self._exact(conn,length-4);return tag,body,tag+size+body
    def _run(self,listener):
        selector=None
        try:
            downstream,_=listener.accept();self.sockets.append(downstream);downstream.settimeout(self.timeout)
            upstream=socket.create_connection(self.target,timeout=self.timeout);self.sockets.append(upstream)
            # Startup is an untyped packet. Do not synthesize an SSL response.
            while True:
                size=self._exact(downstream,4);length=int.from_bytes(size,'big')
                if not 8<=length<=self.max_frame:raise CutReadiness('RET1_CUT_STARTUP_LIMIT')
                body=self._exact(downstream,length-4);upstream.sendall(size+body)
                if body[:4]==(80877103).to_bytes(4,'big'):
                    reply=self._exact(upstream,1);downstream.sendall(reply)
                    if reply!=b'N':raise CutReadiness('RET1_CUT_TLS_UNQUALIFIED')
                    continue
                if body[:4]!=(196608).to_bytes(4,'big'):raise CutReadiness('RET1_CUT_PROTOCOL_UNQUALIFIED')
                break
            statements={};portals={};commit_sent=False
            selector=selectors.DefaultSelector();selector.register(downstream,selectors.EVENT_READ,'frontend');selector.register(upstream,selectors.EVENT_READ,'backend')
            while True:
                events=selector.select(self.timeout)
                if not events:raise CutReadiness('RET1_CUT_IO_TIMEOUT')
                for key,_ in events:
                    tag,body,frame=self._frame(key.fileobj)
                    if key.data=='frontend':
                        is_commit=False
                        if tag==b'Q':is_commit=body.rstrip(b'\0').strip().upper() in (b'COMMIT',b'COMMIT;')
                        elif tag==b'P':
                            parts=body.split(b'\0',2)
                            if len(parts)<3:raise CutReadiness('RET1_CUT_PARSE_FRAME')
                            statements[parts[0]]=parts[1].strip().upper() in (b'COMMIT',b'COMMIT;')
                        elif tag==b'B':
                            parts=body.split(b'\0',2)
                            if len(parts)<3:raise CutReadiness('RET1_CUT_BIND_FRAME')
                            portals[parts[0]]=statements.get(parts[1],False)
                        elif tag==b'E':is_commit=portals.get(body.split(b'\0',1)[0],False)
                        if is_commit and self.armed.is_set():
                            if self.variant=='missing':
                                self.receipt.append('COMMIT_NOT_FORWARDED');return
                            commit_sent=True;self.receipt.append('COMMIT_FORWARDED')
                        upstream.sendall(frame)
                    else:
                        if commit_sent and tag==b'C' and body==b'COMMIT\0':
                            self.receipt.append('NATIVE_COMMIT_COMPLETE_WITHHELD');return
                        downstream.sendall(frame)
        except BaseException as error:self.errors.append(error)
        finally:
            if selector is not None:selector.close()
            for conn in reversed(self.sockets):
                try:conn.close()
                except BaseException as error:self.errors.append(error)
            self.done.set()
    def finish(self):
        if not self.done.wait(self.timeout):
            for conn in self.sockets:
                try:conn.shutdown(socket.SHUT_RDWR)
                except OSError:pass
            if self.thread:self.thread.join(self.timeout)
            raise CutReadiness('RET1_CUT_FINISH_TIMEOUT')
        if self.thread:self.thread.join(self.timeout)
        if self.thread and self.thread.is_alive():raise CutReadiness('RET1_CUT_THREAD_LEAK')
        if self.errors:raise BaseExceptionGroup('RET1_CUT_NATIVE_ERRORS',self.errors) from None
        expected=('COMMIT_NOT_FORWARDED',) if self.variant=='missing' else ('COMMIT_FORWARDED','NATIVE_COMMIT_COMPLETE_WITHHELD')
        if tuple(self.receipt)!=expected:raise CutReadiness('RET1_CUT_NOT_ACTUALLY_OBSERVED')
        return tuple(self.receipt)
