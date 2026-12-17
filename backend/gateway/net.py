"""HTTP client that can reach only public addresses.

Server addresses come from admins and from other servers' sign-in data, so every
connection is checked. The check runs on the resolved IP that we then connect to;
checking first and connecting by name later would allow DNS tricks.
"""

import ipaddress
import ssl
from urllib.parse import urlsplit

import anyio
import httpcore2
import httpx2
from django.conf import settings

from .errors import GatewayError

ALLOWED_PORTS = {443, 8443}
MAX_RESPONSE_BYTES = 5_000_000


def timeout_seconds() -> int:
    """One limit for every MCP request (3.5). Default 60 s."""
    return max(1, int(getattr(settings, "MCP_TIMEOUT_SECONDS", 60)))

_NAT64 = ipaddress.ip_network("64:ff9b::/96")


class UnsafeAddress(GatewayError):
    code = "unsafe_address"


def is_public_ip(value: str) -> bool:
    try:
        ip = ipaddress.ip_address(value.split("%")[0])
    except ValueError:
        return False
    if isinstance(ip, ipaddress.IPv6Address):
        # IPv6 forms that carry an IPv4 address inside.
        if ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        elif ip in _NAT64:
            # DNS64 networks (some hotspots) answer with 64:ff9b::<IPv4>. The
            # translator connects to that IPv4, so that is the one to check.
            ip = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
        elif ip.sixtofour or ip.teredo:
            return False
    return ip.is_global and not ip.is_multicast


def _is_dev_host(host: str) -> bool:
    return settings.DEBUG_MCP_HOSTS and host in settings.DEBUG_MCP_HOSTS


def check_url(url: str) -> str:
    """Return the URL if its shape is safe. IPs are checked again when connecting."""
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        raise UnsafeAddress("This address is not valid.")
    host = (parts.hostname or "").lower()
    if not host or parts.username or parts.password or parts.fragment:
        raise UnsafeAddress("This address is not valid.")
    if any(c.isspace() or ord(c) < 32 for c in url) or "\\" in url:
        raise UnsafeAddress("This address is not valid.")
    if _is_dev_host(host):
        return url
    if parts.scheme != "https":
        raise UnsafeAddress("The address must start with https://")
    if (port or 443) not in ALLOWED_PORTS:
        raise UnsafeAddress("The address must use port 443 or 8443.")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return url
    if not is_public_ip(host):
        raise UnsafeAddress("Private network addresses are not allowed.")
    return url


class _GuardedBackend(httpcore2.AsyncNetworkBackend):
    def __init__(self):
        self._inner = httpcore2.AnyIOBackend()

    async def connect_tcp(
        self, host, port, timeout=None, local_address=None, socket_options=None
    ):
        if _is_dev_host(host):
            return await self._inner.connect_tcp(
                host, port, timeout, local_address, socket_options
            )
        try:
            with anyio.fail_after(timeout):
                infos = await anyio.getaddrinfo(host, port, type=1)  # SOCK_STREAM
        except (OSError, TimeoutError, UnicodeError) as exc:
            raise httpcore2.ConnectError("Could not find this address.") from exc
        addresses = list(dict.fromkeys(info[4][0] for info in infos))
        if not addresses or not all(is_public_ip(a) for a in addresses):
            raise httpcore2.ConnectError("Private network addresses are not allowed.")
        error = None
        for address in addresses[:4]:
            try:
                return await self._inner.connect_tcp(
                    address, port, timeout, local_address, socket_options
                )
            except (httpcore2.ConnectError, httpcore2.ConnectTimeout) as exc:
                error = exc
        raise error

    async def connect_unix_socket(self, path, timeout=None, socket_options=None):
        raise httpcore2.ConnectError("Unix sockets are not allowed.")

    async def sleep(self, seconds):
        await self._inner.sleep(seconds)


class _LimitedStream(httpx2.AsyncByteStream):
    def __init__(self, stream, transport):
        self._stream = stream
        self._transport = transport

    async def __aiter__(self):
        async for chunk in self._stream:
            self._transport.received += len(chunk)
            if self._transport.received > MAX_RESPONSE_BYTES:
                raise httpx2.ReadError("The reply is too large.")
            yield chunk

    async def aclose(self):
        await self._stream.aclose()


class GuardedTransport(httpx2.AsyncHTTPTransport):
    """One per request group: the size limit covers everything it receives."""

    def __init__(self):
        super().__init__(trust_env=False)
        self._pool = httpcore2.AsyncConnectionPool(
            ssl_context=ssl.create_default_context(),
            max_connections=10,
            network_backend=_GuardedBackend(),
        )
        self.received = 0
        self.last_auth_error = None

    async def handle_async_request(self, request):
        check_url(str(request.url))
        # Compressed replies could expand past the size limit.
        request.headers["Accept-Encoding"] = "identity"
        response = await super().handle_async_request(request)
        if response.headers.get("content-encoding", "identity").lower() != "identity":
            await response.aclose()
            raise httpx2.ReadError("Compressed replies are not accepted.")
        if response.status_code in (401, 403):
            self.last_auth_error = response.status_code
        response.stream = _LimitedStream(response.stream, self)
        return response


def make_client(transport=None, headers=None) -> httpx2.AsyncClient:
    return httpx2.AsyncClient(
        transport=transport or GuardedTransport(),
        headers={"User-Agent": "RunWISE", **(headers or {})},
        timeout=httpx2.Timeout(timeout_seconds(), connect=8),
        follow_redirects=False,
        trust_env=False,
    )
