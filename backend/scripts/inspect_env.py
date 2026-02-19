import pkgutil
import importlib
import ssl
import sys

def show(pkg_name):
    try:
        m = importlib.import_module(pkg_name)
        ver = getattr(m, "__version__", None)
        print(f"{pkg_name} version:", ver)
    except Exception as e:
        print(f"{pkg_name} not installed or failed to import: {e}")

print("Python:", sys.version.splitlines()[0])
print("OpenSSL:", ssl.OPENSSL_VERSION)
show("pymongo")
show("dnspython")
show("dns")
show("certifi")
