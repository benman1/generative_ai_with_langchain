"""L17: does your Python offer the hybrid post-quantum key exchange?

The check starts a TLS handshake against an in-memory buffer and reads the
ClientHello that your Python wrote. Group 0x11ec is X25519MLKEM768.
"""

# listing:start
import ssl
import sys

incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
context = ssl.create_default_context()
tls = context.wrap_bio(incoming, outgoing, server_hostname="example.com")
try:
    tls.do_handshake()
except ssl.SSLWantReadError:
    hello = outgoing.read()
print(sys.version.split()[0], ssl.OPENSSL_VERSION)
print("X25519MLKEM768 offered:", b"\x11\xec" in hello)
# listing:end
