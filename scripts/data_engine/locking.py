"""Exclusive pipeline lock; stale locks require explicit operator investigation."""
import json
import os
import secrets
from .common import canonical

class LockBusy(RuntimeError): pass

class PipelineLock:
    def __init__(self,root):
        self.path=root/'pipeline.lock';self.token=secrets.token_hex(16);self.identity=None
    def __enter__(self):
        try:fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        except FileExistsError:raise LockBusy('Pipeline lock exists; inspect it before manual recovery') from None
        try:
            with os.fdopen(fd,'wb') as out:
                self.identity=os.fstat(out.fileno());out.write(canonical({'pid':os.getpid(),'token':self.token}));out.flush();os.fsync(out.fileno())
        except BaseException:
            try:
                current=self.path.stat()
                if self.identity and (current.st_dev,current.st_ino)==(self.identity.st_dev,self.identity.st_ino):self.path.unlink()
            except OSError:pass
            raise
        return self
    def __exit__(self,*args):
        try:
            current=self.path.stat();data=json.loads(self.path.read_bytes())
            if self.identity and (current.st_dev,current.st_ino)==(self.identity.st_dev,self.identity.st_ino) and data.get('token')==self.token:self.path.unlink()
        except (OSError,ValueError,TypeError):pass
