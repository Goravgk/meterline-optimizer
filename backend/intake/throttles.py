import hashlib
import ipaddress

from django.conf import settings
from rest_framework.request import Request
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView


class IntakeIPThrottle(SimpleRateThrottle):
    """
    Limit intake requests to 10 per hour per client IP.

    X-Forwarded-For is trusted only when REMOTE_ADDR
    belongs to a configured trusted proxy.

    Client IP addresses are hashed before being used
    as cache keys.
    """

    scope = "intake"

    def get_rate(self) -> str:
        return "10/hour"

    def get_ident(self, request: Request) -> str:
        remote_addr = request.META.get("REMOTE_ADDR", "")

        try:
            remote_ip = ipaddress.ip_address(remote_addr)
        except ValueError:
            return "unknown"

        trusted_proxies = getattr(
            settings,
            "TRUSTED_PROXY_IPS",
            [],
        )

        trusted_networks: list[
            ipaddress.IPv4Network | ipaddress.IPv6Network
        ] = []

        for proxy in trusted_proxies:
            try:
                trusted_networks.append(
                    ipaddress.ip_network(proxy, strict=False)
                )
            except ValueError:
                continue

        def is_trusted(
            ip: ipaddress.IPv4Address | ipaddress.IPv6Address,
        ) -> bool:
            return any(
                ip.version == network.version and ip in network
                for network in trusted_networks
            )

        if not is_trusted(remote_ip):
            return str(remote_ip)

        forwarded_for = request.META.get(
            "HTTP_X_FORWARDED_FOR",
            "",
        )

        if not forwarded_for:
            return str(remote_ip)

        try:
            chain = [
                ipaddress.ip_address(value.strip())
                for value in forwarded_for.split(",")
                if value.strip()
            ]
        except ValueError:
            return str(remote_ip)

        if not chain:
            return str(remote_ip)

        current_ip = remote_ip

        for candidate in reversed(chain):
            if not is_trusted(current_ip):
                break

            current_ip = candidate

        return str(current_ip)

    def get_cache_key(
        self,
        request: Request,
        view: APIView,
    ) -> str | None:
        ident = self.get_ident(request)

        if ident == "unknown":
            return None

        hashed_ip = hashlib.sha256(
            ident.encode("utf-8")
        ).hexdigest()

        return self.cache_format % {
            "scope": self.scope,
            "ident": hashed_ip,
        }
