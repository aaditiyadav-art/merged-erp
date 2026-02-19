import socket
import ssl

HOST = 'ac-oksht72-shard-00-00.pkv8fvh.mongodb.net'
PORT = 27017

def try_ctx(ctx, name):
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    print('\nTrying context:', name)
    try:
        with socket.create_connection((HOST, PORT), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=HOST) as ssock:
                print('SSL established. Protocol:', ssock.version())
                print('Cipher:', ssock.cipher())
                cert = ssock.getpeercert()
                print('Peer cert subject:', cert.get('subject'))
                return True
    except Exception as e:
        print('SSL handshake failed for', name, repr(e))
        return False

print('Connecting to', HOST)

# 1) Default
ctx_default = ssl.create_default_context()
try_ctx(ctx_default, 'default')

# 2) Force TLSv1.2
try:
    ctx_v12 = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
    try_ctx(ctx_v12, 'TLSv1.2')
except Exception as e:
    print('Could not create TLSv1.2 context:', e)

# 3) Force TLS (lets negotiate)
try:
    ctx_client = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try_ctx(ctx_client, 'PROTOCOL_TLS_CLIENT')
except Exception as e:
    print('Could not create PROTOCOL_TLS_CLIENT context:', e)
