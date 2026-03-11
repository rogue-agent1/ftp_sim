#!/usr/bin/env python3
"""FTP protocol simulator — zero deps."""

class FTPServer:
    def __init__(self):
        self.fs = {'/': {}}; self.users = {'anonymous': ''}
    def add_user(self, user, passwd): self.users[user] = passwd
    def _get_dir(self, path):
        parts = [p for p in path.split('/') if p]; d = self.fs['/']
        for p in parts:
            if p not in d or not isinstance(d[p], dict): return None
            d = d[p]
        return d
    def mkdir(self, path):
        parts = [p for p in path.split('/') if p]; d = self.fs['/']
        for p in parts: d = d.setdefault(p, {})
    def store(self, path, data):
        parts = [p for p in path.split('/') if p]
        d = self.fs['/']
        for p in parts[:-1]: d = d.setdefault(p, {})
        d[parts[-1]] = data
    def retrieve(self, path):
        parts = [p for p in path.split('/') if p]; d = self.fs['/']
        for p in parts[:-1]:
            if p not in d: return None
            d = d[p]
        return d.get(parts[-1])
    def list_dir(self, path='/'):
        d = self._get_dir(path)
        return list(d.keys()) if d else []

class FTPClient:
    def __init__(self, server): self.server=server; self.cwd='/'; self.authed=False
    def login(self, user, passwd):
        if user in self.server.users and self.server.users[user]==passwd:
            self.authed=True; return "230 Login OK"
        return "530 Login failed"
    def put(self, path, data):
        if not self.authed: return "530 Not logged in"
        self.server.store(path, data); return "226 Transfer complete"
    def get(self, path):
        if not self.authed: return None
        return self.server.retrieve(path)
    def ls(self, path='/'):
        if not self.authed: return []
        return self.server.list_dir(path)

def test():
    srv = FTPServer(); srv.add_user("admin", "pass123")
    cli = FTPClient(srv)
    assert "530" in cli.login("admin", "wrong")
    assert "230" in cli.login("admin", "pass123")
    assert "226" in cli.put("/docs/readme.txt", "Hello FTP!")
    assert cli.get("/docs/readme.txt") == "Hello FTP!"
    assert "readme.txt" in cli.ls("/docs")
    print("FTP simulation passed!")

if __name__ == "__main__": test()
