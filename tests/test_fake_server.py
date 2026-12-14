import asyncio
import gzip
import unittest

from pyadde.client import AddeClient


class FakeAddeServer:
    """Answers every request with a canned payload and remembers the requests."""

    def __init__(self, payload, gzipped=False):
        self.payload = gzip.compress(payload) if gzipped else payload
        self.requests = []
        self.server = None

    async def _handle(self, reader, writer):
        self.requests.append(await reader.read(4096))
        writer.write(self.payload)
        await writer.drain()
        writer.close()

    async def __aenter__(self):
        self.server = await asyncio.start_server(self._handle, '127.0.0.1', 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, *exc):
        self.server.close()
        await self.server.wait_closed()


class QueryServerTest(unittest.IsolatedAsyncioTestCase):

    async def test_uncompressed_port_returns_bytes(self):
        async with FakeAddeServer(b'hello adde') as srv:
            client = AddeClient(host='127.0.0.1', port=srv.port, conn_timeout=2)
            data = await client._query_server_(req_type='adir', req_text='GRP DESC 1 0 ', timeout=2)
        self.assertEqual(data, b'hello adde')
        self.assertIn(b'GRP DESC 1 0', srv.requests[0])

    async def test_server_address_is_resolved_once_without_blocking(self):
        from unittest import mock
        from pyadde import util
        async with FakeAddeServer(b'x') as srv:
            client = AddeClient(host='127.0.0.1', port=srv.port, conn_timeout=2)
            with mock.patch.object(util, 'host2int', side_effect=AssertionError('blocking lookup')):
                await client._query_server_(req_type='adir', req_text='GRP DESC 1 0 ', timeout=2)
                await client._query_server_(req_type='adir', req_text='GRP DESC 1 0 ', timeout=2)
        self.assertEqual(client._server_ip_int, (127, 0, 0, 1))
        # the server address in the request is the resolved one
        self.assertEqual(srv.requests[0][4:8], bytes([127, 0, 0, 1]))


if __name__ == '__main__':
    unittest.main()
